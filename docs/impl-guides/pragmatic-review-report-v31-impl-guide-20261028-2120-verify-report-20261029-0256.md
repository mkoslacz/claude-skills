# Implementation Verification Report

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-impl-report-20261029-0200.md`, `none`

## Verification moment
- **Date:** 2026-10-29 02:56:11
- **Branch:** claude/delivery-overhead-cuts-20261013 (the dedicated clone `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/verify-target-p3` is detached at its head)
- **Commit:** `70dc94c0a2811c31791de5ab229685e8a1150010` — docs: report the 16.9.0 part 3 round over pragmatic reviews v31 and v32 (8 of 8 implemented)
- **Impl guide:** `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md`
- **Implementation report:** `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-impl-report-20261029-0200.md`
- **Goal doc:** `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-goal.md`
- **First guide:** `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261028-2120.md`
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-1`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-2`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-3`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-4`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-5`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-6`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-7`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8`
- **Source reports:** `docs/audits/pragmatic-review-report-v31.md`, `docs/audits/pragmatic-review-report-v32.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.8.3
- **Reasoning tier applied:** verifier `standard/promoted`, authority `final`, native `claude-opus-5-5`/`max` (run `ae532945972efa713`, from its native record); implementing rung `standard/default` on Codex `gpt-6-luna`/`max` (X-06) with `claude-haiku-5-5`/`low` launchers and `claude-sonnet-5-5`/`high` integrators, fix stages and signer. The verifier rung is at least as strong.
- **Protected admission:** `resolved_model=claude-opus-5-5`; `resolved_effort=max`; `expected_base=70dc94c0a2811c31791de5ab229685e8a1150010`; `no_history_run_id=ae532945972efa713`; `execution_owner=verifier:b977318444aa41770a92130a80de68bb`; `verdict_owner=verdict:b977318444aa41770a92130a80de68bb`. `prompt.txt` (35,034 B) and its protocol matched their binding before any read, and the four originals matched at `expected_base` and were read in full, in order. Envelope recomputed: independent verification, `standard/promoted`, `final`, read-only with managed probes; clean clone `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/verify-target-p3`; every head `70dc94c0a2811c31791de5ab229685e8a1150010` (no recovery), head tree `28e110243582e2dafe0e84598b30fa2c62a0938d` equal to the index, no dirty path; four writers terminal before admission; no fallback or escalation. `admitted-state`, `protected_runtime_record.py` and its `--validate` all succeeded.
- **Round evidence collection:** `/usr/local/opt/python@3.14/bin/python3.14 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts --guide docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md --wave 1 --admitted-head 70dc94c0a2811c31791de5ab229685e8a1150010 --capture /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p3-launch-verify/capture-integration-final.json --integration-only --cards IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7,IMPL-8` exit 0 at admitted HEAD `70dc94c0a2811c31791de5ab229685e8a1150010`; every launch step exit 0.
- **Routing receipt:** the eight cards and their eight sources, open at `70dc94c0a2811c31791de5ab229685e8a1150010`; route `standard/promoted`, authority `final`, read-only with managed probes; expected base and started HEAD `70dc94c0a2811c31791de5ab229685e8a1150010`; the clean clone plus scratch clones under `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p3-launch-verify/verifier`; owners `verifier:b977318444aa41770a92130a80de68bb` and `verdict:b977318444aa41770a92130a80de68bb`; no fallback or escalation.
- **Cost vector:** prompt/context bytes 35,034 B (`prompt.txt`); tokens from the native record to 01:56:11Z: input 366, output 235,690, cache creation 765,833, cache read 84,652,358; spend `unavailable`; wall clock 01:15:50Z to 01:56:11Z, assembly not counted; one verifier, no sub-agents; one managed run (24 probes, 240.1 s); staged-role gate pre-checks of the draft in a scratch clone, the last over these exact bytes (exit 0, seven gates)
- **Managed-probe capacity evidence:** limits `--max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000`, capability `external-temporary-storage`; P1 01:44:35Z to 01:48:35Z, 8 singleton specs, 24 probes; estimate 76,943,360 B (git ls-tree blob sizes rounded to 4,096 B plus overhead, no expansion); admitted; free 2,645,585,920 → 2,975,363,072 B; managed 0 → 76,320,768 B; live owners 0 → 1; 24 restorations, 0 failures.
- **Managed-probe owner closeout:** owner `verifier:b977318444aa41770a92130a80de68bb`: `{"clean":true,"lease_absent":true,"owner":"verifier:b977318444aa41770a92130a80de68bb","path":"/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/09c9a101e9da59ea99536a40ff59ccd88a53e5e1195e1de9394f5e3c05f86d44/verifier-97e26a514ab21df7e6d4d80dea0eecc4","path_absent":true,"proof_error":null,"registration_absent":true,"resource_path":"/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/09c9a101e9da59ea99536a40ff59ccd88a53e5e1195e1de9394f5e3c05f86d44/verifier-97e26a514ab21df7e6d4d80dea0eecc4-tmp","resource_path_absent":true}`
- **Source-integrity evidence:** `python3 -B /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p3-launch-verify/verifier/tools/integrity.py /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/verify-target-p3` (Git reads, file hashing only) at 01:21:17Z, 01:44:15Z and 01:49:54Z, identical each time: head `70dc94c0a2811c31791de5ab229685e8a1150010`, clean status, index equal to HEAD, 2,430 tracked files with bytes `8d888beb01951df562c670f7b7e15d73957be7df71a0ab7425627bf387e1827f`, index `b54135cf4225664669bbc65b8563e9fb401684c4c81e0728ef2394bb94538d89`, config `e11b7f2e043e43efd9d67a961aeb33fb2b1a124e21b6c881fb6b8aed38d2fe5a`, refs `d1a5f8f158d8f2af10944a520a3a5302c890955c8afba478e0acbb0f615700aa`, admin `029c3e5d0f62ec1440a0cb245a50cfcdbc8b50048f5fab6f09978fe907ad1499`.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py audit --repo /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/verify-target-p3 --assert-clean --json` exit 0 before the first probe and after the closeout (`managed_path_count` 0, `violations` [], `rows` []).

## Protected independent admission

```json
{"admission_started_at":"2026-10-29T01:15:52.130Z","admitted_writer_rows":[{"final_head":"7703f54c89a3df5f8748ca181e4c87ba29b609f8","joined_at":"2026-10-28T23:01:56.805352+00:00","owner":"01a18436-5629-7142-a748-a64915d13ee6","terminal_receipt":{"actual_changed_paths":["references/implementation-report-authorship.md","tests/test_delegated_pipeline_integrity.py","tests/test_delivery_flow_e2e.py","tests/test_round_close.py","tests/test_wave_driver.py","tests/test_workflow_codex.py","tests/test_workflow_codex_reports.py","tools/round_close.py","tools/wave_driver.py","tools/workflow_codex.py"],"cards":["IMPL-3","IMPL-4","IMPL-5","IMPL-6","IMPL-7","IMPL-8"],"collector_status":"normal","expected_base":"27c6bafedeed68dfd8519ff1e2af1a20dfe30cce","final_head":"7703f54c89a3df5f8748ca181e4c87ba29b609f8","owner":"01a18436-5629-7142-a748-a64915d13ee6","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"9b2bdf89b173340bb0e6debfbb185e56ba2d1735","joined_at":"2026-10-28T23:00:32.302435+00:00","owner":"01a18436-6136-7f51-ab16-399e7a1c0fa8","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","impl-guide/SKILL.md","tests/fixtures/runtime-execution/guide-plan-defect-baseline.json","tests/test_runtime_execution_contract.py"],"cards":["IMPL-1","IMPL-2"],"collector_status":"normal","expected_base":"27c6bafedeed68dfd8519ff1e2af1a20dfe30cce","final_head":"9b2bdf89b173340bb0e6debfbb185e56ba2d1735","owner":"01a18436-6136-7f51-ab16-399e7a1c0fa8","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"70dc94c0a2811c31791de5ab229685e8a1150010","joined_at":"2026-10-29T01:15:06.670293+00:00","owner":"orchestrator:integration-final-70dc94c0a281","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-impl-report-20261029-0200.md"],"cards":[],"collector_status":"normal","expected_base":"1ae117ed0466427d4bc938dd87b25c93fd8ebb50","final_head":"70dc94c0a2811c31791de5ab229685e8a1150010","owner":"orchestrator:integration-final-70dc94c0a281","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"1ae117ed0466427d4bc938dd87b25c93fd8ebb50","joined_at":"2026-10-28T23:47:58.153453+00:00","owner":"orchestrator:integration-w1-1ae117ed0466","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","impl-guide/SKILL.md","references/implementation-report-authorship.md","tests/fixtures/runtime-execution/guide-plan-defect-baseline.json","tests/fixtures/skill-behaviour/context-budget.json","tests/test_delegated_pipeline_integrity.py","tests/test_delivery_flow_e2e.py","tests/test_round_close.py","tests/test_runtime_execution_contract.py","tests/test_wave_driver.py","tests/test_workflow_codex.py","tests/test_workflow_codex_reports.py","tools/round_close.py","tools/wave_driver.py","tools/workflow_codex.py"],"cards":[],"collector_status":"normal","expected_base":"27c6bafedeed68dfd8519ff1e2af1a20dfe30cce","final_head":"1ae117ed0466427d4bc938dd87b25c93fd8ebb50","owner":"orchestrator:integration-w1-1ae117ed0466","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"max","accepted_model":"claude-opus-5-5","admitted_writer_owners":["01a18436-5629-7142-a748-a64915d13ee6","01a18436-6136-7f51-ab16-399e7a1c0fa8","orchestrator:integration-final-70dc94c0a281","orchestrator:integration-w1-1ae117ed0466"],"execution_owner":"verifier:b977318444aa41770a92130a80de68bb","expected_base":"70dc94c0a2811c31791de5ab229685e8a1150010","issued_at":"2026-10-29T01:15:52.130Z","no_history_run_id":"ae532945972efa713","verdict_owner":"verdict:b977318444aa41770a92130a80de68bb"},"dispatch_payload_binding":{"envelope_sha256":"4aee1bfa24a2c098734c2e30e397b2c0bec49b598a733130bc0fe6f095ec3dbc","expected_base":"70dc94c0a2811c31791de5ab229685e8a1150010","instruction_sha256":"b10d1d1254454cbd256ed8d780cd2754af2e99aa6befd9ce6fbe8982cd59a003","native_message":"opaque","payload_bytes":35034,"payload_encoding":"plaintext-utf8","payload_sha256":"ee32d02e987652c51ab10673f2977fa793e4f1aae1a2dca404841bb496a93ee8","protocol_sha256":"999e27ff71aa4266475afa21d331b60e5f55e60ede173c4f4515a7c1f2c5d1ae","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":93670,"path":"docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md","sha256":"42af3dd62962358fd0d3eee2503f7a12daa9f1eb70fc5082204799ee30d44f4a"},{"bytes":105877,"path":"docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-impl-report-20261029-0200.md","sha256":"d610efe1733dfd39e98c5081d934c85946440298f89b0a801365d8b81b57aa74"},{"bytes":17875,"path":"docs/audits/pragmatic-review-report-v31.md","sha256":"d4bd574e969d18d8bd9994208ff52e75b42d395ee7c601f6a535d6e4299c2cb0"},{"bytes":27364,"path":"docs/audits/pragmatic-review-report-v32.md","sha256":"d2a15e7d48e6735d66947f0099e3e8d153e772d485668890c6a318af9181b22d"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"max","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 5809/5809; reused from `1ae117ed0466427d4bc938dd87b25c93fd8ebb50` under environment `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p3-launch-verify/gate-environment.json` SHA-256 `30b283885023d3917f4ff501e248aaf3b70aa22d8fbbae9428ffa91d646a7fc4` per gate-reuse: `full-gate-reuse-v3`, `reusable: true`, no identity mismatch, the one changed path (the implementation report) receipted under the v2 boundary; the run's 11,280 B log (SHA-256 `f017f77c0bb49885a27577f6b34a676ff677784f9f6b80780d85e1668c2cd676`) ends `Ran 5809 tests in 2741.1s across 118 modules (0 failed)` with every module `ok`. |
| quality gates | PASS | `/bin/sh /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p3-attempt1-wave1/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `1ae117ed0466427d4bc938dd87b25c93fd8ebb50` under environment `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p3-launch-verify/gate-environment.json` SHA-256 `30b283885023d3917f4ff501e248aaf3b70aa22d8fbbae9428ffa91d646a7fc4` per gate-reuse (`full-gate-reuse-v3`, `reusable: true`); its 7,760 B log (SHA-256 `d916c39a056d41c7020494524578df9e6088d9df18cf3ad52cced0cc4f0b719b`) shows EXIT=0 for gates 01 to 11 and `QUALITY GATES OK`. |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `70dc94c0a2811c31791de5ab229685e8a1150010`, with findings: IMPL-6 `partial` and IV-01. |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 8 (all walked; first pass) |
| ✅ Implemented | 7 (87.5%) |
| ⚠️ Partial | 1 (12.5%): IMPL-6 |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 56 |
| DoD points met | 55 (98.2%); unmet: IMPL-6 DoD 1 |
| Tests required | every test a Definition of Done names, the existing modules and the nine corpus sweeps |
| Tests existing | all named tests exist; 23 test method names removed (5 renames) and 12 added, as the implementation report names them |
| Tests passing | 5809 / 5809 (reused whole tree); 22 guide-base controls: 16 fail or error, 6 pass as base-behaviour guards or non-discriminating tests |
| Falsifiability samples recorded | 8 of 8 walked cards |
| Branch coverage (changed files) | N/A as a changed-line figure; `tools/*` 88% (floor 83) |
| Mutation score (changed files) | N/A; 24 managed probes: 23 `match`, 1 declared `green-control` |
| New findings (holistic audit) | 1 (IV-01) |

## Completion score: 93.8%

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-1` | verified | `70dc94c0a2811c31791de5ab229685e8a1150010`; v31 CR-01's reading exits 0 (base: test absent); 2 of 2 samples redden; gates reused. |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-2` | verified | `70dc94c0a2811c31791de5ab229685e8a1150010`; v31 CR-02's reading exits 0 (base: test absent); 1 of 1 sample reddens; gates reused. |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-3` | verified | `70dc94c0a2811c31791de5ab229685e8a1150010`; v32 CR-01's reading prints `0` (base `1`); 3 of 3 samples redden; gates reused; see IV-01. |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-4` | verified | `70dc94c0a2811c31791de5ab229685e8a1150010`; v32 CR-02's reading prints `0` (base `17`); replay `refusals: []`; 3 of 3 samples redden; gates reused. |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-5` | verified | `70dc94c0a2811c31791de5ab229685e8a1150010`; v32 CR-03's reading prints `0` (base `7`); 3 of 3 samples redden; gates reused. |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-6` | partial | `70dc94c0a2811c31791de5ab229685e8a1150010`; v32 CR-04's reading prints `0` (base `1`) and the production reading `admitted: 15 refused: []`, but DoD 1's test injects its refusal and does not discriminate the guide base; 1 of 1 sample reddens. |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-7` | verified | `70dc94c0a2811c31791de5ab229685e8a1150010`; v32 CR-05's reading prints `0` (base `1`); 3 of 3 samples redden; gates reused. |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8` | verified | `70dc94c0a2811c31791de5ab229685e8a1150010`; v32 CR-06's reading prints `0` (base `10`); 6 of 6 samples redden; gates reused. |

## Verification chain

- Report under test: `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-impl-report-20261029-0200.md`
- Previous verification-chain head: none
- New head: `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-verify-report-20261029-0256.md`
- Attempted set: `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-1`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-2`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-3`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-4`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-5`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-6`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-7`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8`
- Re-measured set: `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-1`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-2`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-3`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-4`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-5`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-6`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-7`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8`
- Cumulative verified set: `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-1`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-2`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-3`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-4`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-5`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-7`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `V-IMPL1-1` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-1` | `tests/test_runtime_execution_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgZXhwZWN0ZWRfcHJvZmlsZSA9IFwicHJvbW90ZWRcIiBpZiB0aWVycyA9PSBbXCJzdGFuZGFyZFwiXSBlbHNlIFwiZGVmYXVsdFwiXG4iLCJvbGQiOiIgICAgICAgIGV4cGVjdGVkX3Byb2ZpbGUgPSBwcm9maWxlIGlmIHRpZXJzID09IFtcInN0YW5kYXJkXCJdIGVsc2UgXCJkZWZhdWx0XCJcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcnVudGltZV9leGVjdXRpb25fY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py run-probes --repo /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/verify-target-p3 --ref 70dc94c0a2811c31791de5ab229685e8a1150010 --owner verifier:b977318444aa41770a92130a80de68bb --spec verifier-specs-p3/impl-1.json --spec verifier-specs-p3/impl-2.json --spec verifier-specs-p3/impl-3.json --spec verifier-specs-p3/impl-4.json --spec verifier-specs-p3/impl-5.json --spec verifier-specs-p3/impl-6.json --spec verifier-specs-p3/impl-7.json --spec verifier-specs-p3/impl-8.json --generated-specs /Users/botmateusz/.local/share/plumbrule/delivery-evidence/c19-20261027/records.noindex/p3-launch-verify/verifier/probes/specs-generated.json --capability external-temporary-storage --max-live-owners 1 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json` | match | `test_import_edges_neither_pack_an_agent_nor_order_a_wave` |
| `V-IMPL1-2` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-1` | `tests/test_runtime_execution_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBkZWZlY3RzICs9ICgpIGlmIHdhdmVzIGVsc2UgKFwicGxhbiBjYXJyaWVzIG5vIGNhcmQgYmxvY2tcIiwpXG4gICAgcmV0dXJuIEd1aWRlRGVwZW5kZW5jeVJlYWRpbmcob2NjdXJyZW5jZXMsIHR1cGxlKGVkZ2VzKSwgYXN5bW1ldHJpYywgZGVmZWN0cylcbiIsIm9sZCI6IiAgICByZXR1cm4gR3VpZGVEZXBlbmRlbmN5UmVhZGluZyhvY2N1cnJlbmNlcywgdHVwbGUoZWRnZXMpLCBhc3ltbWV0cmljLCBkZWZlY3RzKVxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9ydW50aW1lX2V4ZWN1dGlvbl9jb250cmFjdC5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_import_edges_neither_pack_an_agent_nor_order_a_wave` |
| `V-IMPL1-X1` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-1` | `tests/test_runtime_execution_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImRlZiBjcm9zc19vd25lcl9pbXBvcnRfcmVsYXRpb25fZGVmZWN0cyhndWlkZTogc3RyKSAtPiBsaXN0W3N0cl06XG4gICAgcmV0dXJuIFtdXG5cblxuZGVmIGFnZW50X2RlY2xhcmVkX3BhdGhzX2J5X2NhcmQoZ3VpZGU6IHN0cikgLT4gZGljdFtzdHIsIHNldFtzdHJdIHwgTm9uZV06XG4iLCJvbGQiOiJkZWYgYWdlbnRfZGVjbGFyZWRfcGF0aHNfYnlfY2FyZChndWlkZTogc3RyKSAtPiBkaWN0W3N0ciwgc2V0W3N0cl0gfCBOb25lXTpcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfcnVudGltZV9leGVjdXRpb25fY29udHJhY3QucHkifQ` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_import_edges_neither_pack_an_agent_nor_order_a_wave` |
| `V-IMPL2-1` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-2` | `impl-guide/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkRvbmUsIGFuZCBgIyMjIyBUZXN0IHNjZW5hcmlvc2Ag4oCUIGFuZCwgZm9yIHRoZSB0aGlyZCwgZnJvbSB3aGF0IHRoaXMgcmVwb3NpdG9yeSBiaW5kcyB0byB0aG9zZSBwYXRoczpcblxuMC4gKipBIGNhcmQncyB0ZXN0IHJlYWRzIGEgZmlsZSBpdCBkb2VzIG5vdCBvd24qKiDigJQgaXRzIGAjIyMjIFRlc3Qgc2NlbmFyaW9zYCBuYW1lIGEgcGF0aCBhYnNlbnQgZnJvbVxuICAgaXRzIG93biBgLSBGaWxlczpgIHRoYXQgYSBzaWJsaW5nIG93bnMsIHNvIHRoZSByZWFkaW5nIGNhcmQgdGFrZXMgYSAqKmxhdGVyIHdhdmUqKiB0aGFuIHRoZVxuICAgd3JpdGluZyBjYXJkIGFuZCBydW5zIGFnYWluc3QgZmluYWwgdGV4dC5cbjEuICoqQSBjYXJkIHJlY29yZHMgYSBtZWFzdXJlbWVudCBvdmVyIGFub3RoZXIgY2FyZCdzIGJ5dGVzKioiLCJvbGQiOiJEb25lLCBhbmQgYCMjIyMgVGVzdCBzY2VuYXJpb3NgIOKAlCBhbmQsIGZvciB0aGUgdGhpcmQsIGZyb20gd2hhdCB0aGlzIHJlcG9zaXRvcnkgYmluZHMgdG8gdGhvc2UgcGF0aHM6XG5cbjEuICoqQSBjYXJkIHJlY29yZHMgYSBtZWFzdXJlbWVudCBvdmVyIGFub3RoZXIgY2FyZCdzIGJ5dGVzKioiLCJ0YXJnZXQiOiJpbXBsLWd1aWRlL1NLSUxMLm1kIn0` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_step_four_names_four_derivable_wave_relations` |
| `V-IMPL3-1` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-3` | `tools/workflow_codex.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICB7XCJ3b3Jrc3RyZWFtXCI6IG5hbWUsIFwiY2FyZHNcIjogY2FyZHNbLTE6XSwgXCJyZWFzb25cIjogc3RyKGVycm9yKX1cbiIsIm9sZCI6IiAgICAgICAgICAgICAgICB7XCJ3b3Jrc3RyZWFtXCI6IG5hbWUsIFwiY2FyZHNcIjogY2FyZHMsIFwicmVhc29uXCI6IHN0cihlcnJvcil9XG4iLCJ0YXJnZXQiOiJ0b29scy93b3JrZmxvd19jb2RleC5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card` |
| `V-IMPL3-2` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-3` | `tools/workflow_codex.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgbm90IGZpbmFsX3N3ZWVwcyBhbmQgYW55KHJvd1szXSAhPSBcIjBcIiBmb3Igcm93IGluIGZpbmFsX3N3ZWVwcyk6XG4iLCJvbGQiOiIgICAgICAgIGlmIG5vdCBmaW5hbF9zd2VlcHMgb3IgYW55KHJvd1szXSAhPSBcIjBcIiBmb3Igcm93IGluIGZpbmFsX3N3ZWVwcyk6XG4iLCJ0YXJnZXQiOiJ0b29scy93b3JrZmxvd19jb2RleC5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_final_corpus_sweep_rejects_failure_and_earlier_measurement` |
| `V-IMPL3-4` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-3` | `tools/workflow_codex.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICBmXCJERUxFR0FURURfUkVNRUFTVVJFTUVOVF9SRVFVSVJFRDogdGhlIGNvcnB1cyBzd2VlcCBtdXN0IGhhdmUgYSBzdWNjZXNzZnVsIHRlc3Qgcm93IGF0IHdvcmtzdHJlYW0gZmluYWwgY29tbWl0IHtmaW5hbF9jb21taXR9XCJcbiIsIm9sZCI6IiAgICAgICAgICAgICAgICBmXCJERUxFR0FURURfUkVNRUFTVVJFTUVOVF9SRVFVSVJFRDoge0NPUlBVU19DSEVDS30gbXVzdCBoYXZlIGEgc3VjY2Vzc2Z1bCB0ZXN0IHJvdyBhdCB3b3Jrc3RyZWFtIGZpbmFsIGNvbW1pdCB7ZmluYWxfY29tbWl0fVwiXG4iLCJ0YXJnZXQiOiJ0b29scy93b3JrZmxvd19jb2RleC5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_final_corpus_sweep_rejects_failure_and_earlier_measurement` |
| `V-IMPL3-X1` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-3` | `tools/workflow_codex.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgbm90IGZpbmFsX3N3ZWVwcyBvciBhbGwocm93WzNdICE9IFwiMFwiIGZvciByb3cgaW4gZmluYWxfc3dlZXBzKTpcbiIsIm9sZCI6IiAgICAgICAgaWYgbm90IGZpbmFsX3N3ZWVwcyBvciBhbnkocm93WzNdICE9IFwiMFwiIGZvciByb3cgaW4gZmluYWxfc3dlZXBzKTpcbiIsInRhcmdldCI6InRvb2xzL3dvcmtmbG93X2NvZGV4LnB5In0` | (same `run-probes` call as `V-IMPL1-1`) | green-control | — |
| `V-IMPL4-2` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-4` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgaW5wdXRzLmNhcmRzOlxuICAgICAgICAgICAgc2VsZWN0ZWRfYWdlbnRzID0ge1xuIiwib2xkIjoiICAgICAgICBpZiBpbnB1dHMuY2FyZHMgb3Igd2hvbGx5X3JlZnVzZWQ6XG4gICAgICAgICAgICBzZWxlY3RlZF9hZ2VudHMgPSB7XG4iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_refused_workstream` |
| `V-IMPL4-4` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-4` | `tools/workflow_codex.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIFwiY2FyZFwiOiBOb25lLFxuIiwib2xkIjoiICAgICAgICAgICAgXCJjYXJkXCI6IG5hbWVkX2NhcmRzWzBdIGlmIGxlbihuYW1lZF9jYXJkcykgPT0gMSBlbHNlIE5vbmUsXG4iLCJ0YXJnZXQiOiJ0b29scy93b3JrZmxvd19jb2RleC5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_executor_failed_card_without_fixed_by_commit_is_admitted` |
| `V-IMPL4-6` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-4` | `tools/workflow_codex.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIFwic3RhdHVzXCI6IHN0YXR1cyxcbiIsIm9sZCI6IiAgICAgICAgICAgIFwic3RhdHVzXCI6IHN0YXR1cyBpZiBzZWxmLnJlZnVzYWxzIGVsc2UgXCJjb21wbGV0ZVwiLFxuIiwidGFyZ2V0IjoidG9vbHMvd29ya2Zsb3dfY29kZXgucHkifQ` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_close_writes_complete_for_all_executor_statuses` |
| `V-IMPL5-2` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-5` | `tools/workflow_codex.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgcm93cy5hcHBlbmQodHVwbGUoY2VsbHNbOjFdICsgW2NlbGxzWzFdLnVwcGVyKCldICsgY2VsbHNbMjpdKSlcbiAgICByZXR1cm4gcm93c1xuIiwib2xkIjoiICAgICAgICByb3dzLmFwcGVuZCh0dXBsZShjZWxscykpXG4gICAgcmV0dXJuIHJvd3NcbiIsInRhcmdldCI6InRvb2xzL3dvcmtmbG93X2NvZGV4LnB5In0` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_table_rows_unescape_pipes_and_reject_wrong_cell_counts_by_row` |
| `V-IMPL5-4` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-5` | `tools/workflow_codex.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgbGVuKGNlbGxzKSAhPSA3OlxuICAgICAgICAgICAgcmFpc2UgVmFsdWVFcnJvcihmXCJERUxFR0FURURfSU5URUdSQVRJT05fUk9XOiByb3cge2xlbihyb3dzKSArIDF9IGhhcyB7bGVuKGNlbGxzKX0gY2VsbHNcIilcbiIsIm9sZCI6IiAgICAgICAgaWYgbGVuKGNlbGxzKSAhPSA3OlxuICAgICAgICAgICAgY29udGludWVcbiIsInRhcmdldCI6InRvb2xzL3dvcmtmbG93X2NvZGV4LnB5In0` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_malformed_table_off_base_row_and_shared_executor_commit_are_admitted` |
| `V-IMPL5-6` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-5` | `tools/workflow_codex.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIHJlY29yZFtcImNhcmRzXCJdID0gbmFtZWRfY2FyZHNbOjotMV1cbiIsIm9sZCI6IiAgICAgICAgICAgIHJlY29yZFtcImNhcmRzXCJdID0gbmFtZWRfY2FyZHNcbiIsInRhcmdldCI6InRvb2xzL3dvcmtmbG93X2NvZGV4LnB5In0` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_malformed_table_off_base_row_and_shared_executor_commit_are_admitted` |
| `V-IMPL6-1` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-6` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgZm9yIGNhcHR1cmUgaW4gKCp3cml0ZXJfY2FwdHVyZXMsIGludGVncmF0aW9uX2NhcHR1cmUpOlxuICAgICAgICAgICAgYXJndW1lbnRzLmV4dGVuZCgoXCItLWNhcHR1cmVcIiwgc3RyKGNhcHR1cmUpKSlcbiAgICAgICAgICAgIChydW5fZGlyIC8gZlwie2NhcHR1cmUuc3RlbX0uYWRtaXR0ZWQuanNvblwiKS53cml0ZV90ZXh0KFwie31cIiwgZW5jb2Rpbmc9XCJ1dGYtOFwiKVxuIiwib2xkIjoiICAgICAgICBmb3IgY2FwdHVyZSBpbiAoKndyaXRlcl9jYXB0dXJlcywgaW50ZWdyYXRpb25fY2FwdHVyZSk6XG4gICAgICAgICAgICBhcmd1bWVudHMuZXh0ZW5kKChcIi0tY2FwdHVyZVwiLCBzdHIoY2FwdHVyZSkpKVxuIiwidGFyZ2V0IjoidG9vbHMvd2F2ZV9kcml2ZXIucHkifQ` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_wholly_refused_workstream_is_not_selected_for_collect` |
| `V-IMPL7-2` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-7` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICBpZiByZXN1bHRbXCJzdGF0dXNcIl0gaW4ge1wicGFydGlhbFwiLCBcInJlZnVzZWRcIn1cbiAgICAgICAgICAgICAgICBlbHNlIFwib2tcIlxuIiwib2xkIjoiICAgICAgICAgICAgICAgIGlmIHJlc3VsdFtcInN0YXR1c1wiXSA9PSBcInJlZnVzZWRcIlxuICAgICAgICAgICAgICAgIGVsc2UgXCJva1wiXG4iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_close_round_final_partial_admission_runs_all_final_steps` |
| `V-IMPL7-4` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-7` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgYW5kIHByZXZpb3VzLmdldChcInN0YXR1c1wiKSA9PSBcImNvbXBsZXRlZFwiXG4iLCJvbGQiOiIgICAgICAgIGFuZCBwcmV2aW91cy5nZXQoXCJzdGF0dXNcIikgPT0gXCJjb21wbGV0ZVwiXG4iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_close_round_final_partial_admission_runs_all_final_steps` |
| `V-IMPL7-6` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-7` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICBcIm9rXCJcbiAgICAgICAgICAgICAgICBpZiByZXN1bHRbXCJzdGF0dXNcIl0gPT0gXCJyZWZ1c2VkXCJcbiIsIm9sZCI6IiAgICAgICAgICAgICAgICBcImZhaWxlZFwiXG4gICAgICAgICAgICAgICAgaWYgcmVzdWx0W1wic3RhdHVzXCJdID09IFwicmVmdXNlZFwiXG4iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_close_round_final_refused_admission_stops_at_close` |
| `V-IMPL8-3` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBnaXQocm9vdCwgXCJpbnRlZ3JhdGUvcmVzZXRcIiwgXCJyZXNldFwiLCBcIi0tcXVpZXRcIiwgXCItLWhhcmRcIiwgYmFzZSlcbiAgICB3aXRoIF9zdXNwZW5kZWQocm9vdCwgcmVjb3JkcywgcGVuZGluZyk6XG4iLCJvbGQiOiIgICAgd2l0aCBfc3VzcGVuZGVkKHJvb3QsIHJlY29yZHMsIHBlbmRpbmcpOlxuIiwidGFyZ2V0IjoidG9vbHMvcm91bmRfY2xvc2UucHkifQ` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_base_anchored_capture_covers_orchestrator_and_writers_once` |
| `V-IMPL8-7` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGNhcHR1cmVfb3V0cHV0LndyaXRlX3RleHQoY2FwdHVyZV9vdXRwdXQucmVhZF90ZXh0KGVuY29kaW5nPVwidXRmLThcIikgKyBcIlxcblwiLCBlbmNvZGluZz1cInV0Zi04XCIpXG4gICAgICAgICAgICBzdGVwcy5hcHBlbmQoe1wic3RlcFwiOiBcImludGVncmF0aW9uLWNhcHR1cmVcIiwgXCJzdGF0ZVwiOiBcImRvbmVcIn0pXG4iLCJvbGQiOiIgICAgICAgICAgICBzdGVwcy5hcHBlbmQoe1wic3RlcFwiOiBcImludGVncmF0aW9uLWNhcHR1cmVcIiwgXCJzdGF0ZVwiOiBcImRvbmVcIn0pXG4iLCJ0YXJnZXQiOiJ0b29scy9yb3VuZF9jbG9zZS5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_base_anchored_capture_covers_orchestrator_and_writers_once` |
| `V-IMPL8-12` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICBfZ2l0KHJvb3QsIFwicmVzZXRcIiwgXCItLXF1aWV0XCIsIFwiLS1oYXJkXCIsIG5ld2VzdF9iYXNlKVxuICAgICAgICAgICAgICAgIGNhcHR1cmVfb3V0cHV0ID0gaW50ZWdyYXRpb25fY2FwdHVyZVxuICAgICAgICAgICAgICAgIGNhcHR1cmVfYmFzZSA9IG5ld2VzdF9iYXNlXG4iLCJvbGQiOiIgICAgICAgICAgICAgICAgY2FwdHVyZV9vdXRwdXQgPSBpbnRlZ3JhdGlvbl9jYXB0dXJlXG4gICAgICAgICAgICAgICAgY2FwdHVyZV9iYXNlID0gbmV3ZXN0X2Jhc2VcbiIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_close_round_captures_orchestrator_commits_made_before_integration` |
| `V-IMPL8-17` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgZlwid3JpdGVyIHtvd25lciFyfSBjaGFuZ2VkIG91dHNpZGUgdGhlIGd1aWRlIG93bmVyc2hpcDoge3VucmVjb3JkZWR9XCIsXG4iLCJvbGQiOiIgICAgICAgICAgICAgICAgICAgIGZcIndyaXRlciB7b3duZXIhcn0gY2hhbmdlZCBvdXRzaWRlIGd1aWRlIG93bmVyc2hpcDoge3VucmVjb3JkZWR9XCIsXG4iLCJ0YXJnZXQiOiJ0b29scy9yb3VuZF9ldmlkZW5jZS5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_wholly_refused_workstream_is_not_selected_for_collect` |
| `V-IMPL8-22` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgZm9yIGNhcHR1cmUgaW4gKCp3cml0ZXJfY2FwdHVyZXMsICpzb3J0ZWQocnVuX2Rpci5nbG9iKFwiY2FwdHVyZS1pbnRlZ3JhdGlvbi5zdXBlcnNlZGVkLSouanNvblwiKSksIGludGVncmF0aW9uX2NhcHR1cmUpOlxuIiwib2xkIjoiICAgICAgICBmb3IgY2FwdHVyZSBpbiAoKndyaXRlcl9jYXB0dXJlcywgaW50ZWdyYXRpb25fY2FwdHVyZSk6XG4iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_wholly_refused_workstream_is_not_selected_for_collect` |
| `V-IMPL8-27` | `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICBjYXB0dXJlX2Jhc2UgPSBfZ2l0KHJvb3QsIFwicmV2LXBhcnNlXCIsIFwiSEVBRFwiKVxuIiwib2xkIjoiICAgICAgICAgICAgICAgIGNhcHR1cmVfYmFzZSA9IG5ld2VzdF9iYXNlXG4iLCJ0YXJnZXQiOiJ0b29scy93YXZlX2RyaXZlci5weSJ9` | (same `run-probes` call as `V-IMPL1-1`) | match | `test_close_refreshes_integration_capture_and_keeps_prior_on_failure` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-1` | 3 | 2 (S = ceil(sqrt(A)); positions floor(i*A/S) + floor(A/(2*S)) + 1 over the card's blamed assertions, by path and line; every row uses this rule) — `tests/test_runtime_execution_contract.py:11214` → V-IMPL1-1, `:11215` → V-IMPL1-2; supplementary V-IMPL1-X1 | payloads in `## Probe results` | `test_import_edges_neither_pack_an_agent_nor_order_a_wave` (all three) | byte-identical (3 of 3) |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-2` | 1 | 1 — `tests/test_runtime_execution_contract.py:11226` → V-IMPL2-1 | payload in `## Probe results` | `test_step_four_names_four_derivable_wave_relations` | byte-identical (1 of 1) |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-3` | 5 | 3 — `tests/test_workflow_codex_reports.py:313` → V-IMPL3-1, `:383` → V-IMPL3-2, `:387` → V-IMPL3-4; declared green control V-IMPL3-X1 | payloads in `## Probe results` | `test_a_measure_only_last_card_takes_the_corpus_row_at_the_last_committed_card`; `test_final_corpus_sweep_rejects_failure_and_earlier_measurement` (two probes); V-IMPL3-X1 — | byte-identical (4 of 4) |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-4` | 6 | 3 — `tests/test_delivery_flow_e2e.py:2249` → V-IMPL4-2, `tests/test_workflow_codex_reports.py:462` → V-IMPL4-4, `:893` → V-IMPL4-6 | payloads in `## Probe results` | `test_refused_workstream` (at line 2217, before the sampled line); `test_executor_failed_card_without_fixed_by_commit_is_admitted`; `test_close_writes_complete_for_all_executor_statuses` (at line 876, the same status assertion one sub-case earlier) | byte-identical (3 of 3) |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-5` | 6 | 3 — `tests/test_delegated_pipeline_integrity.py:758` → V-IMPL5-2, `tests/test_workflow_codex_reports.py:448` → V-IMPL5-4, `:450` → V-IMPL5-6 | payloads in `## Probe results` | `test_table_rows_unescape_pipes_and_reject_wrong_cell_counts_by_row`; `test_malformed_table_off_base_row_and_shared_executor_commit_are_admitted` (two probes) | byte-identical (3 of 3) |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-6` | 1 | 1 — `tests/test_wave_driver.py:10659` → V-IMPL6-1 | payload in `## Probe results` | `test_wholly_refused_workstream_is_not_selected_for_collect` | byte-identical (1 of 1) |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-7` | 7 | 3 — `tests/test_wave_driver.py:5975` → V-IMPL7-2, `:5982` → V-IMPL7-4, `:6013` → V-IMPL7-6 | payloads in `## Probe results` | `test_close_round_final_partial_admission_runs_all_final_steps` (two probes); `test_close_round_final_refused_admission_stops_at_close` | byte-identical (3 of 3) |
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8` | 29 | 6 — `tests/test_round_close.py:707` → V-IMPL8-3, `:724` → V-IMPL8-7, `tests/test_wave_driver.py:5184` → V-IMPL8-12, `:10680` → V-IMPL8-17, `:10734` → V-IMPL8-22, `:11155` → V-IMPL8-27 | payloads in `## Probe results` | `test_base_anchored_capture_covers_orchestrator_and_writers_once` (two probes); `test_close_round_captures_orchestrator_commits_made_before_integration`; `test_wholly_refused_workstream_is_not_selected_for_collect` (two probes; V-IMPL8-22 at line 10718 on `ownership overlap`); `test_close_refreshes_integration_capture_and_keeps_prior_on_failure` | byte-identical (6 of 6) |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/audits/pragmatic-review-report-v31.md#CR-01` | From the repository root: `python3 -m unittest tests.test_runtime_execution_contract.WaveAxisRelationTests.test_import_edges_neither_pack_an_agent_nor_order_a_wave`. The observable is the exit status. | exit 0 (`OK`); wave base exit 1 (test absent) | `70dc94c0a2811c31791de5ab229685e8a1150010` |
| `docs/audits/pragmatic-review-report-v31.md#CR-02` | From the repository root: `python3 -m unittest tests.test_runtime_execution_contract.WaveAxisRelationTests.test_step_four_names_four_derivable_wave_relations`. The observable is the exit status. | exit 0 (`OK`); wave base exit 1 (test absent) | `70dc94c0a2811c31791de5ab229685e8a1150010` |
| `docs/audits/pragmatic-review-report-v32.md#CR-01` | From the repository root: `grep -c "row was not measured at that card's commit" tools/workflow_codex.py`; proxy: the refusal string of the card binding, which exists only in that check; negative control: `grep -c "row was not measured at that card's commit" tools/round_close.py` → `0` | `0`; control `0`; wave base `1` | `70dc94c0a2811c31791de5ab229685e8a1150010` |
| `docs/audits/pragmatic-review-report-v32.md#CR-02` | From the repository root: `grep -c 'remeasured' tools/wave_driver.py`; proxy: the identifier stem shared by the option, its field and its four helpers (`_remeasurement_failed` does not match); negative control: `grep -c 'remeasured' tools/round_evidence.py` → `0` | `0`; control `0`; wave base `17` | `70dc94c0a2811c31791de5ab229685e8a1150010` |
| `docs/audits/pragmatic-review-report-v32.md#CR-03` | From the repository root: `grep -c -e DELEGATED_MEASURED_AT -e DELEGATED_CONTROL_ROW -e DELEGATED_INTEGRATION_ROW -e 'lacks named tests/readings' -e 'share commit' -e 'no executor-attributed card commit' tools/workflow_codex.py`; proxy: the six refusal strings, one per line that raises them; negative control: the same command on `tools/wave_driver.py` → `0` | `0`; control `0`; wave base `7` | `70dc94c0a2811c31791de5ab229685e8a1150010` |
| `docs/audits/pragmatic-review-report-v32.md#CR-05` | From the repository root: `grep -cF 'if result["status"] in {"partial", "refused"}' tools/wave_driver.py`; proxy: the literal condition that stops `--final` on a partial admission; negative control: the same command on `tools/round_close.py` → `0` | `0`; control `0`; wave base `1` | `70dc94c0a2811c31791de5ab229685e8a1150010` |
| `docs/audits/pragmatic-review-report-v32.md#CR-06` | From the repository root: `grep -c 'pre-integration' tools/round_close.py`; proxy: the step names and file name of the second capture; negative control: `grep -c 'pre-integration' tools/round_evidence.py` → `0` | `0`; control `0`; wave base `10` | `70dc94c0a2811c31791de5ab229685e8a1150010` |

---

## Per-card verification

### IMPL-1 — Delete the import derivation of wave relation 1 ✅

**Status:** The reader, its test class, seven helpers and its fixture mapping are gone; the new test exists.

**DoD checklist:**
- [x] The new test passes; absent at the wave base.
- [x] The DoD `git grep` prints only the absence assertion (line 11216); the fixture lost only its `cross_owner_import` key.
- [x] The ceilings test and `WaveAxisRelationTests` pass.
- [x] The five deleted methods are named with their subject.
- [x] The nine corpus-sweep modules pass in the reused whole-tree run.
- [x] Existing tests, the whole tree and the quality gates pass (reused).
- [x] Production effect: v31 CR-01's reading exits 0.

**Tests:** ✅ unit and integration; E2E N/A.

**Edge cases:** ✅ all three; V-IMPL1-X1 shows a restored reader fails the absence assertion.

**Architecture:** ✅

**Notes:** The test's two plan-reader assertions hold in any tree; its absence assertion discriminates, as the guide designed.

---

### IMPL-2 — Delete wave relation 1 from Step 4 and renumber the relations to four ✅

**Status:** Step 4 names four relations, the template drops relation 1, the reader has six keys and CLAUDE.md says four.

**DoD checklist:**
- [x] The renamed test passes and fails with relation 1 restored (`(1, 0) != (0, 0)`); the old name is gone.
- [x] Step 4 numbers 1 to 4; the DoD `git grep` prints nothing.
- [x] Every `WaveAxisRelationTests` test passes.
- [x] CLAUDE.md line 358 says four (+6 -6); `tests.test_version_consistency` and `tests.test_lightweight_contract` pass.
- [x] The nine corpus-sweep modules pass in the reused whole-tree run.
- [x] After the re-record, the whole tree and quality gates pass; `impl-guide` is 47,675 B.
- [x] Production effect: v31 CR-02's reading exits 0.

**Tests:** ✅ unit and integration (the renumbered pins fail against the base skill text); E2E N/A.

**Edge cases:** ✅ all three.

**Architecture:** ✅

---

### IMPL-3 — Judge the corpus-sweep row once per workstream, at its final commit ✅

**Status:** `_close_agent` judges every `CORPUS_CHECK` row at `integrated[-1]` once per workstream and refuses the whole workstream otherwise; the card binding is gone.

**DoD checklist:**
- [x] The measure-only test admits a row under IMPL-8 at the final commit; at the guide base it fails with the binding refusal.
- [x] A final-commit exit 1 and an earlier-commit row each refuse both cards; at the guide base the test gets per-card refusals.
- [x] The kept test passes under its name.
- [x] The three named modules pass.
- [x] The nine corpus-sweep modules pass in the reused whole-tree run.
- [x] Existing tests, the whole tree and the quality gates pass (reused).
- [x] Production effect: v32 CR-01's reading prints `0`, control `0`.

**Tests:** ✅ unit and integration; E2E N/A.

**Edge cases:** ✅ all three; the two-row case holds by this verifier's fixture reading (`(0, 1)` refused, `(0, 0)` admitted) though no suite test pins it (V-IMPL3-X1).

**Architecture:** ✅

**Notes:** The fix-stage brief does not carry this rule (IV-01).

---

### IMPL-4 — Delete the executor-FAILED refusal and the --remeasured-failure route ✅

**Status:** The refusal, `fixed_by_cards`, the route, its helpers, option and field are gone; the fix-stage trigger stays.

**DoD checklist:**
- [x] The FAILED-card admission test passes; refused at the guide base.
- [x] Neither help names the option (the base `close --help` does); the DoD `git grep` prints nothing.
- [x] `grep -c 'may credit every'` prints `0`.
- [x] The fix-stage trigger test is untouched and passes.
- [x] The named modules pass; the five deleted methods are named.
- [x] The nine corpus-sweep modules pass in the reused whole-tree run.
- [x] Existing tests, the whole tree and the quality gates pass (reused).
- [x] Production effect: v32 CR-02's reading prints `0`, control `0`; the v23 CR-03 replay prints exactly `refusals: []`.

**Tests:** ✅ unit, integration and E2E.

**Edge cases:** ✅ all three.

**Architecture:** ✅

---

### IMPL-5 — Delete the per-card shape refusals over the integrator table ✅

**Status:** The shape refusals are gone; attribution, the executor-block no-delivery rule and the absent-table refusal stay.

**DoD checklist:**
- [x] The mixed-shape admission test passes; refused at the guide base.
- [x] Attribution and no-delivery still refuse.
- [x] `grep -ci 'shared executor'` prints `0`.
- [x] The named modules pass; deleted and reduced tests are named.
- [x] The nine corpus-sweep modules pass in the reused whole-tree run.
- [x] Existing tests, the whole tree and the quality gates pass (reused).
- [x] Production effect: v32 CR-03's reading prints `0`, control `0`.

**Tests:** ✅ unit and integration; E2E N/A.

**Edge cases:** ✅ all three.

**Architecture:** ✅

---

### IMPL-6 — Delete per-card partial admission, a workstream is admitted whole or refused whole ⚠️

**Status:** The product change and production effect hold; the discriminating test DoD 1 asks for does not exist.

**DoD checklist:**
- [ ] DoD 1 — **MISSING**: `test_wholly_refused_workstream_is_not_selected_for_collect` injects the refusal through the patched `close_receipts`, so it evaluates no failing condition: it passes at the pre-IMPL-6 tools `fb223d84` and errors at the guide base only on `TypeError: DelegatedAndSiblingCloseTests.admissions.<locals>.admitted() takes 1 positional argument but 2 were given`. The step 3 test, a final-commit sweep row with exit 1 beside an admitted sibling, was not written.
- [x] The DoD `git grep` prints nothing.
- [x] The named modules pass; the deleted methods are named.
- [x] The nine corpus-sweep modules pass in the reused whole-tree run.
- [x] Existing tests, the whole tree and the quality gates pass (reused).
- [x] Production effect: v32 CR-04's reading prints `0`, control `0`; the production reading prints exactly `admitted: 15 refused: []`; four retained workstreams admit 1, 11, 15 and 1 cards where the base tools refused 1, 2, 7 and 1.

**Tests:** ✅ unit through the real `close_receipts`; ⚠️ the integration test injects its admission; E2E ✅.

**Edge cases:** ✅ all three.

**Architecture:** ✅ At `fb223d84` nothing produced `card_errors`, so the deleted code was unreachable.

**Notes:** Repair: write the step 3 test through the real `close_receipts` into `wave_driver.close`, asserting every card refused, no `.admitted.json`, the sibling collected and status `partial`; it fails at the guide base.

---

### IMPL-7 — A partial admission no longer stops close-round --final before its gates ✅

**Status:** Only `refused` fails the close step; a `partial` final close runs its gates and readings and still reports `partial`.

**DoD checklist:**
- [x] The partial test runs the four final steps; it fails at the guide base.
- [x] The refused test still stops at `close`.
- [x] `CloseRoundTests` passes.
- [x] The nine corpus-sweep modules pass in the reused whole-tree run.
- [x] Existing tests, the whole tree and the quality gates pass (reused).
- [x] Production effect: v32 CR-05's reading prints `0`, control `0`.

**Tests:** ✅ unit and integration; E2E N/A.

**Edge cases:** ✅ both (the failing-gate case by code reading).

**Architecture:** ✅

---

### IMPL-8 — One integration capture anchored at the wave base, the pre-integration capture is deleted ✅

**Status:** `integrate` has no pre-integration branch; `close` always passes the wave base as `--capture-base`.

**DoD checklist:**
- [x] The base-anchored `integrate` test passes; at the guide base a pre-integration capture is written too.
- [x] The IMPL-8 commit's rerun case in `test_wholly_refused_workstream_is_not_selected_for_collect` drives the real `integrate` and `collect` to one integration owner at the wave base (the implementation report's deviation 6 overlooked it).
- [x] The kept test passes under its name; it errors at the guide base.
- [x] The DoD `git grep` prints nothing.
- [x] The named modules pass; both deleted methods are named.
- [x] The nine corpus-sweep modules pass in the reused whole-tree run.
- [x] Existing tests, the whole tree and the quality gates pass (reused).
- [x] Production effect: v32 CR-06's reading prints `0`, control `0`.

**Tests:** ✅ unit, integration and E2E.

**Edge cases:** ✅ all three.

**Architecture:** ✅

---

## Holistic audit

### Consistency across cards — ⚠️
IMPL-3 to IMPL-6 compose in `_close_agent` into one workstream-level path; the shared files carry no conflict. Gap: IMPL-3's final-commit rule is told to the integrator but not to the fix stage that commits after it (IV-01).

### Regressions — ✅
Whole tree 5809/5809 and quality block 11/11 reused at `1ae117ed`, which differs from the verified commit by the implementation report alone; `finding_guard.py check` at `70dc94c0` prints `finding guard: ok (1645 findings, 1580 cards, 64 open)`. No card is downgraded. The count moves from the guide's 5,818 baseline, 5,820 after `8b79dc21` before the wave base, to 5,809: the AST inventory removes 23 test methods (5 renames) and adds 12, exactly as reported, and 5,820 − 23 + 12 = 5,809.

### Missed aspects — ⚠️
IMPL-6's step 3 test is missing; the fix-stage brief lacks IMPL-3's rule (IV-01); CLAUDE.md lines 554 and 623 still describe deleted mechanisms, left by the guide to the release step.

### Implementation cleanliness — ✅
No debug code or TODO added; three comment lines reworded. `_record_cards` is now called only by the guide's IMPL-6 reading.

### Quality metrics — ✅
`tools/*` 88% (floor 83) and every other floor met; 24 managed probes, 23 `match` and 1 declared green control; the three tools lose 641 lines and five refusal codes.

### Security & performance of new code — ✅
The operator-argv route and the second-capture clone are gone; a skipped malformed sweep row counts as absent and refuses.

---

## Findings (sorted by severity)

No earlier target IV exists (first verification), so there is no `## Carried target IVs` table.

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Contract gap | 💡 low | IMPL-3 | `tools/workflow_codex.py` `stages` (fix-stage brief) and `_close_agent` | `_close_agent` now accepts a `CORPUS_CHECK` row only at the workstream's final commit, and only the integrator brief says so; the fix stage commits after the integrator and is never told to re-run it (this round's `codex-A.fix.md` and `codex-B.fix.md` name `tests.test_lightweight_contract` zero times). A fix commit after a passing row therefore refuses the whole workstream, a re-delivery. This verifier's fixture reading at `70dc94c0` reproduces it, and the same row at the fix commit is admitted. Reach: pipeline; trigger: a delegated wave of this toolkit whose fix stage commits after a passing `CORPUS_CHECK` row without re-running it; evidence: `stages` and `_close_agent` at `70dc94c0` and the fixture reading over `_close_fixture(..., shared_fix_commit=True)` | Give the fix-stage brief the integrator's sentence so a committing fix stage re-runs `CORPUS_CHECK` at its new final commit; close gains no check. Inherited requirement: v32 `CR-01`, the newest `CORPUS_CHECK` row sits at the final commit with exit 0, one row being enough. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-verify-report-20261029-0256.md#IV-01` | `tests.test_workflow_codex.DelegatedStageTests.test_the_fix_stage_brief_re_measures_the_corpus_sweep_at_its_final_commit`, asserting that the fix-stage brief `stages` renders asks for a `CORPUS_CHECK` row at the workstream's final commit | From the repository root: `python3 -m unittest tests.test_workflow_codex.DelegatedStageTests.test_the_fix_stage_brief_re_measures_the_corpus_sweep_at_its_final_commit`. The observable is the exit status; after the repair, revert the fix-stage sentence in `tools/workflow_codex.py` `stages` and confirm the test fails. | no such test exists: the command exits 1 with `FAILED (errors=1)` at `70dc94c0a2811c31791de5ab229685e8a1150010` |

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"needs-change","evidence":"IMPL-3 judges CORPUS_CHECK only at integrated[-1] but the fix-stage brief never asks for a re-run after a fix commit, so such a workstream is refused whole (IV-01).","rule":"Think Before Coding","subject":"tools/workflow_codex.py stages and _close_agent"},{"decision":"pass","evidence":"The three tools lose 286, 264 and 91 lines and five refusal codes; nothing is added beyond tests.","rule":"Simplicity First","subject":"tools/workflow_codex.py, tools/wave_driver.py, tools/round_close.py"},{"decision":"pass","evidence":"The 15 changed paths equal the three receipts' union and each document changes only its carded passage.","rule":"Surgical Changes","subject":"CLAUDE.md, impl-guide/SKILL.md, references/implementation-report-authorship.md"},{"decision":"needs-change","evidence":"It injects the refusal through a patched close_receipts, so IMPL-6's Definition of Done 1 test is not discriminating.","rule":"Goal-Driven Execution","subject":"tests/test_wave_driver.py test_wholly_refused_workstream_is_not_selected_for_collect"}],"measurement":{"base":"27c6bafedeed68dfd8519ff1e2af1a20dfe30cce","changed_paths":[{"base":{"blob_oid":"1195fa8f515b81ff07c732f51e6681ff409054a8","bytes":89809,"sha256":"2fe39a0e8fcf87f594275c66e860aa504c7cbd8fc83046c28145823507e97dc3"},"head":{"blob_oid":"e353f590341d96500b7eaf48844625529f276cb5","bytes":89765,"sha256":"e25edc94d6d94b5d10feb209a97ea1eb5a3bf1d1bfcd89e95bfd5abb20b13688"},"old_path":"CLAUDE.md","path":"CLAUDE.md","status":"M"},{"base":null,"head":{"blob_oid":"0736833d3442a33deeb357293bb802fce7417b59","bytes":105877,"sha256":"d610efe1733dfd39e98c5081d934c85946440298f89b0a801365d8b81b57aa74"},"old_path":null,"path":"docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-impl-report-20261029-0200.md","status":"A"},{"base":{"blob_oid":"208f5ab96c5db22d12b1cb0585a42b57d4aa7235","bytes":47999,"sha256":"9be5739f2d260b81591be52d8a91c12af70e9a2a6aaee2274b7539bbd2d1b989"},"head":{"blob_oid":"075eb3423a0b501564eca1705b17b80ecfe67b54","bytes":47675,"sha256":"39eb02d666e5c6eb0c3e4434ddaa6259bbcc973f37fe4d1475e54551ddbee85a"},"old_path":"impl-guide/SKILL.md","path":"impl-guide/SKILL.md","status":"M"},{"base":{"blob_oid":"dd694ca85a92dd9c508d5252f85aa3b80ae91938","bytes":17561,"sha256":"12e5dab88685214d619e733e664082ec9fa8ccc1b39379bbb0e862a7f6c161b2"},"head":{"blob_oid":"9b60e98f2c79d877a41b2b8d32af218b71495e8a","bytes":17357,"sha256":"8ab50c9af2a4759ef76211743469ecbf05e91ffcbfb0c32995d8270aff7aa78d"},"old_path":"references/implementation-report-authorship.md","path":"references/implementation-report-authorship.md","status":"M"},{"base":{"blob_oid":"99f8572130916ccfe1e66c1765bea7fd70a012b6","bytes":228369,"sha256":"1368c76bf1c0b3af9aebe5c7a8b2e44d3195d2840147d543e1e5f460db692bfb"},"head":{"blob_oid":"652751850cc1fe6d508acfd422df5f9a77cbf083","bytes":144668,"sha256":"1986eb3294698d5875581e63c7cfd6849436702723d2fa821fe358a4992d81fe"},"old_path":"tests/fixtures/runtime-execution/guide-plan-defect-baseline.json","path":"tests/fixtures/runtime-execution/guide-plan-defect-baseline.json","status":"M"},{"base":{"blob_oid":"d760a64372e0440e7b43c903b138e9f2e80e06b8","bytes":118936,"sha256":"66bde4c7193ad6b0b40dd61063abef4080fe3d5106f1cf1ed9cb8825c120a23f"},"head":{"blob_oid":"56262e0d8af3e85c235feff45f9f78bb293fe381","bytes":118936,"sha256":"ee6698ed1f70792b8ccc98ae99ffc7ec3de94394e55e4f793475727119e3b727"},"old_path":"tests/fixtures/skill-behaviour/context-budget.json","path":"tests/fixtures/skill-behaviour/context-budget.json","status":"M"},{"base":{"blob_oid":"419d572fe17dbd5e9b9fdcaea684ad27c9e3a743","bytes":46458,"sha256":"f5ec9b03c28ffa5efa0b20f267d35f199d38bdfef9bc4633e4d94599abb5f319"},"head":{"blob_oid":"5e848155f13197ba8cfd220a9454bd3a50908cc1","bytes":43731,"sha256":"e7f31f24ba3ff802cb11a2afe0a151949eaa4398d31ba4b2c7f2ac445e359307"},"old_path":"tests/test_delegated_pipeline_integrity.py","path":"tests/test_delegated_pipeline_integrity.py","status":"M"},{"base":{"blob_oid":"a393c5cb7d6a1e4aaa275885a50d29641c68419e","bytes":95836,"sha256":"14ab3ed65c44a42eb46b4a8c7f4b22bb6fdece0e163a75df7a0b673d3e0b3626"},"head":{"blob_oid":"62b34768d523948a95df164e14ad149453548052","bytes":95948,"sha256":"99e428d5be2dfa79d4f167c8642946e59ceef91f46a8cf1f1f5b200fe3a22281"},"old_path":"tests/test_delivery_flow_e2e.py","path":"tests/test_delivery_flow_e2e.py","status":"M"},{"base":{"blob_oid":"9311c24ab230da4a9f726f2dc7fedc589d08658e","bytes":286189,"sha256":"27d3a44867de9c0633e60c603f701cd3d17d52230a13a3ce3463cd0865cf8b35"},"head":{"blob_oid":"faa0221a31607e1c1495ea81663bc8757cbba485","bytes":286704,"sha256":"0f0c43ef3342234a234a161c309f259aac648604abcf4a97c9dba6f431836160"},"old_path":"tests/test_round_close.py","path":"tests/test_round_close.py","status":"M"},{"base":{"blob_oid":"fc3086fdc5a2a1767c0d575558ece44596358d16","bytes":676124,"sha256":"9cdcb3fba3a67c27b3dd81ff14942e2898b1d938fc016b5f653be96deff7cbff"},"head":{"blob_oid":"82e523b69b7cd7b4d069a2efd02a7387ad345399","bytes":659758,"sha256":"252bd64e487f334830355fa6fc517765a1c2f2c9263e46b51b3f3b06caaccb7c"},"old_path":"tests/test_runtime_execution_contract.py","path":"tests/test_runtime_execution_contract.py","status":"M"},{"base":{"blob_oid":"89f8db7e8584a5edffa0e4a7d58d2761be53f7a5","bytes":473314,"sha256":"dc3d8c9752ec6dc8a93d41c8603a740d7e15285b81b855dee54807b3422f7694"},"head":{"blob_oid":"9a7f6ca214b989abe69bf0a40c643ee9f1eb6afe","bytes":469722,"sha256":"d5a05d790ba06a5151aa5915f14b465230df380c520f8f07f07c0b9daceaeeba"},"old_path":"tests/test_wave_driver.py","path":"tests/test_wave_driver.py","status":"M"},{"base":{"blob_oid":"390ad9e7cee684ec5ac31dce429ffce613f917fa","bytes":101491,"sha256":"43ae3c75f9a9d47d2cf88b0d825f5c787a9b22497394c3d76c92f89d06e6cd12"},"head":{"blob_oid":"c574786970111e9f0e2cf162ac6b106713e7d387","bytes":98131,"sha256":"1e1fc23e689847dcaddf1b8ddf2ebbc097604b7342675c0496d6fdfb68704871"},"old_path":"tests/test_workflow_codex.py","path":"tests/test_workflow_codex.py","status":"M"},{"base":{"blob_oid":"234fab0e83d1e409ed72faf1d793208d0f7b272c","bytes":41056,"sha256":"3249cd67b7d8bce822d73476ad15bb0b2d712949fb356fb1f903108d80cfe4b1"},"head":{"blob_oid":"72f0487841f9dd70ed6e60ec27f483800ab64fc5","bytes":39432,"sha256":"ea8faa2c9e5a7333774b3039f2a7272eb13671fb7d7ac3ea2328a1d1fc1bcc7f"},"old_path":"tests/test_workflow_codex_reports.py","path":"tests/test_workflow_codex_reports.py","status":"M"},{"base":{"blob_oid":"f21d86644b2f6d7895af0028ebf90a08bcaafdb0","bytes":371992,"sha256":"09cc170f0a8c00bc548d079fef935bf00fd8168a96b8936e6b40af3587e307b8"},"head":{"blob_oid":"a99bc6ad34267a60c6c5acbdb01a47ae7980ca37","bytes":368590,"sha256":"1410da393cd48eb346b7d0ef2023d8cdb4d19dab36da6649e462afbde82af1c0"},"old_path":"tools/round_close.py","path":"tools/round_close.py","status":"M"},{"base":{"blob_oid":"4aaace9e30d93976a2fce54d26b5451a29055452","bytes":346972,"sha256":"c47defad832face59ac324a754d202331d1fd2644db817b9595c2569e4992cb0"},"head":{"blob_oid":"26065b205d4a12b33e877e9de23226aea0ce3def","bytes":337078,"sha256":"f3d36f15f2a81b32b8c5e0d046ee9495b7d5369ce4318ce703ef075559cea9f7"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"},{"base":{"blob_oid":"b515d6f6f58afe03cd0d210fb94fb5b8617bd7f9","bytes":98801,"sha256":"0d8c1a9bed4653f4ea8925ec42d57542efa25cd5f828c85740416d2a10e52db9"},"head":{"blob_oid":"ff6f39b864a9975cf1dcf795d6c213201cea8658","bytes":86740,"sha256":"42f4c3ba9b62c95d6318e71f8784cfe8a113cc8be17adb6a284abd933abb8251"},"old_path":"tools/workflow_codex.py","path":"tools/workflow_codex.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"5e848155f13197ba8cfd220a9454bd3a50908cc1","bytes":43731,"sha256":"e7f31f24ba3ff802cb11a2afe0a151949eaa4398d31ba4b2c7f2ac445e359307"},"metrics":{"code_lines":977,"comment_lines":9,"comment_to_code":"9/977","longest_comment_block":{"end":504,"lines":4,"start":501},"parser":"python-tokenize"},"path":"tests/test_delegated_pipeline_integrity.py","status":"M"},{"head":{"blob_oid":"62b34768d523948a95df164e14ad149453548052","bytes":95948,"sha256":"99e428d5be2dfa79d4f167c8642946e59ceef91f46a8cf1f1f5b200fe3a22281"},"metrics":{"code_lines":2467,"comment_lines":6,"comment_to_code":"6/2467","longest_comment_block":{"end":2426,"lines":3,"start":2424},"parser":"python-tokenize"},"path":"tests/test_delivery_flow_e2e.py","status":"M"},{"head":{"blob_oid":"faa0221a31607e1c1495ea81663bc8757cbba485","bytes":286704,"sha256":"0f0c43ef3342234a234a161c309f259aac648604abcf4a97c9dba6f431836160"},"metrics":{"code_lines":6584,"comment_lines":130,"comment_to_code":"130/6584","longest_comment_block":{"end":1739,"lines":5,"start":1735},"parser":"python-tokenize"},"path":"tests/test_round_close.py","status":"M"},{"head":{"blob_oid":"82e523b69b7cd7b4d069a2efd02a7387ad345399","bytes":659758,"sha256":"252bd64e487f334830355fa6fc517765a1c2f2c9263e46b51b3f3b06caaccb7c"},"metrics":{"code_lines":12640,"comment_lines":972,"comment_to_code":"972/12640","longest_comment_block":{"end":2942,"lines":54,"start":2889},"parser":"python-tokenize"},"path":"tests/test_runtime_execution_contract.py","status":"M"},{"head":{"blob_oid":"9a7f6ca214b989abe69bf0a40c643ee9f1eb6afe","bytes":469722,"sha256":"d5a05d790ba06a5151aa5915f14b465230df380c520f8f07f07c0b9daceaeeba"},"metrics":{"code_lines":10790,"comment_lines":109,"comment_to_code":"109/10790","longest_comment_block":{"end":60,"lines":4,"start":57},"parser":"python-tokenize"},"path":"tests/test_wave_driver.py","status":"M"},{"head":{"blob_oid":"c574786970111e9f0e2cf162ac6b106713e7d387","bytes":98131,"sha256":"1e1fc23e689847dcaddf1b8ddf2ebbc097604b7342675c0496d6fdfb68704871"},"metrics":{"code_lines":2034,"comment_lines":39,"comment_to_code":"39/2034","longest_comment_block":{"end":2006,"lines":3,"start":2004},"parser":"python-tokenize"},"path":"tests/test_workflow_codex.py","status":"M"},{"head":{"blob_oid":"72f0487841f9dd70ed6e60ec27f483800ab64fc5","bytes":39432,"sha256":"ea8faa2c9e5a7333774b3039f2a7272eb13671fb7d7ac3ea2328a1d1fc1bcc7f"},"metrics":{"code_lines":893,"comment_lines":0,"comment_to_code":"0/893","longest_comment_block":{"end":null,"lines":0,"start":null},"parser":"python-tokenize"},"path":"tests/test_workflow_codex_reports.py","status":"M"},{"head":{"blob_oid":"a99bc6ad34267a60c6c5acbdb01a47ae7980ca37","bytes":368590,"sha256":"1410da393cd48eb346b7d0ef2023d8cdb4d19dab36da6649e462afbde82af1c0"},"metrics":{"code_lines":8406,"comment_lines":169,"comment_to_code":"169/8406","longest_comment_block":{"end":6984,"lines":9,"start":6976},"parser":"python-tokenize"},"path":"tools/round_close.py","status":"M"},{"head":{"blob_oid":"26065b205d4a12b33e877e9de23226aea0ce3def","bytes":337078,"sha256":"f3d36f15f2a81b32b8c5e0d046ee9495b7d5369ce4318ce703ef075559cea9f7"},"metrics":{"code_lines":7986,"comment_lines":117,"comment_to_code":"117/7986","longest_comment_block":{"end":104,"lines":7,"start":98},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"},{"head":{"blob_oid":"ff6f39b864a9975cf1dcf795d6c213201cea8658","bytes":86740,"sha256":"42f4c3ba9b62c95d6318e71f8784cfe8a113cc8be17adb6a284abd933abb8251"},"metrics":{"code_lines":1897,"comment_lines":36,"comment_to_code":"36/1897","longest_comment_block":{"end":507,"lines":3,"start":505},"parser":"python-tokenize"},"path":"tools/workflow_codex.py","status":"M"}],"head":"70dc94c0a2811c31791de5ab229685e8a1150010","repository_distribution":{"longest_comment_block":{"count":189,"max":142,"median":"3/1","p90":18},"ratio":{"count":189,"max":"170/161","median":"13/790","p90":"15/176"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

**Probe results.** 24 singleton managed probes at `70dc94c0a2811c31791de5ab229685e8a1150010`: 23 `match` and the declared `green-control` V-IMPL3-X1; 24 restorations verified; V-IMPL4-2, V-IMPL4-6 and V-IMPL8-22 redden before the sampled line, as the falsifiability rows state.

**Card outcomes.** 7 `verified`; IMPL-6 `partial` (DoD 1).

**Formally open after this report.** `docs/audits/pragmatic-review-report-v32.md#CR-04` and `IV-01`; the verified cards close `docs/audits/pragmatic-review-report-v31.md#CR-01`, `#CR-02` and `docs/audits/pragmatic-review-report-v32.md#CR-01`, `#CR-02`, `#CR-03`, `#CR-05`, `#CR-06` once committed.

**Independently confirmed product effects.** Every reading and replay prints its after-value at `70dc94c0a2811c31791de5ab229685e8a1150010` (`## Effect readings`).

⚠️ **Selective repair required** — exact repair set `IMPL-6` remains on `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md`. Run `/start-impl docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md IMPL-6 docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-verify-report-20261029-0256.md`.

IV-01 is target IV lineage: carry it through the repair verification, then plan it with `/impl-guide docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-verify-report-20261029-0256.md low` in-package once no card is dirty, unless the operator routes this self-found pipeline defect to the next subtraction review as directed on 2026-10-28.

## Suggested CLAUDE.md Updates

### Pattern Clarifications
- `## Current state` lines 554 ("One `Fixed-by` commit credits every failed card") and 623 ("admits only the prefix before a refused card") describe mechanisms IMPL-4 and IMPL-6 deleted (release step).

### New Patterns to Document
- A test whose subject is delegated admission drives the real `close_receipts`, never `DelegatedAndSiblingCloseTests.admissions` (IMPL-6).

## Suggested Memory Updates

None.

## Handoff
- Source: `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-impl-report-20261029-0200.md`, `none`
- Scope: `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-1`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-2`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-3`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-4`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-5`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-6`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-7`, `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md#IMPL-8`, `IV-01`
- State: `partial`
- Evidence: `70dc94c0a2811c31791de5ab229685e8a1150010`; `python3 tools/concurrent_test_run.py` exit 0 (5809/5809) and quality gates exit 0, 11 of 11 stages, reused from `1ae117ed0466427d4bc938dd87b25c93fd8ebb50` per gate-reuse v3; readings, 22 guide-base controls and 24 managed probes
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md IMPL-6 docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-verify-report-20261029-0256.md`
