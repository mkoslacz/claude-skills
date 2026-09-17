# Implementation Verification Report

**Delivery round:** 2 of 5  
**Source:** `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md`, `docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md`, `none`  
**Report path:** `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`

The six cards’ scoped-outcome behavior passes independent verification and mutation sampling. All six remain **partial** because their global-regression criterion is unmet: the fresh whole-repository suite timed out in `tests.test_falsifiable_card_contract`. Complete fresh coverage floors are consequently unestablished. One new medium-severity finding, IV-01, identifies the reproduced reader-performance defect.

## Verification moment

- **Date:** 2026-09-17 15:56:05 Europe/Warsaw.
- **Branch:** `codex/scoped-outcome`
- **Commit:** `20972faa0d56e6078924b366cad120db5b27d221` — Record scoped outcome repair and completed implementation proofs.
- **Impl guide:** `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md`
- **Implementation report:** `docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md`
- **Goal doc:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137-goal.md`
- **First guide:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20260917-1137.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** `none`
- **Previous verification context:** For this repair guide, the earlier `scoped-outcome-verify-report-20260917-1313.md` is source evidence.
- **Attempted cards:** `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06`
- **Source reports:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md`, `docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md`
- **Reviewer:** Codex, fresh protected independent verifier using the installed `impl-verify` skill.
- **Toolkit version:** 15.0.0
- **Reasoning tier applied:** verifier high/default, resolved `gpt-6-astra/ultra`; final implementation worker high/default, explicitly resolved `gpt-6-astra/ultra`. The retained tier report records agreement and no mismatch or refusal.
- **Protected admission:** `resolved_model=gpt-6-astra`; `resolved_effort=ultra`; `expected_base=20972faa0d56e6078924b366cad120db5b27d221`; `no_history_run_id=01a0af89-cd22-7c70-ad32-ceee1d47d4f9`; `execution_owner=01a0af89-cd22-7c70-ad32-ceee1d47d4f9`; `verdict_owner=01a0af89-cd22-7c70-ad32-ceee1d47d4f9`
- **Admission bootstrap:** the required `admit_live.py` invocation completed with exit 0 before semantic source reading. The canonical protocol was read in full and its independently recomputed SHA-256 matched `2143a031af8e08c8de9b9432e453e74baaee0db028a668dd58f659f2bc97279a`.
- **Checkout envelope:** task_class `independent verification`; route `protected-direct`; authority `final`; capability `implementation-verification`; reasoning_tier and required_reasoning_tier `high`; workspace_mode `isolated`; started_head, recovered_head and head all equal the expected base; recovery_action `none`.
- **Physical checkout:** canonical_cwd `/Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome`; worktree_git_dir `/Users/botmateusz/workspaces/claude/claude-skills/.git/worktrees/plumbrule-scoped-outcome`.
- **Tree/index binding:** head_tree and index_tree `763b88ed3e283bb9d72319d71f2853b2007bb764`. Equality was established by comparing all 1,751 stage-zero index entries with HEAD’s recursive tree entries, without `git write-tree`. Index SHA-256: `60d190b00af02cfb253d4b16a4c5195d2ce7fb956681bc7a4d4f93f9294351ff`.
- **Dirty sets:** staged_paths `[]`; tracked_worktree_diff `[]`; untracked_paths `[]`. Final read-only Git checks still report the admitted HEAD and an empty status.
- **Semantic inputs:** the exact invocation and seven original Markdown paths in the protected source tuple, read in order after admission, plus `references/untrusted-content.md`. Sizes, hashes and committed bytes were independently checked. The implementation report was read structurally in full; its large canonical production payload was decoded and checked against its exact Git blobs. No implementation-session reasoning was inherited.
- **Mechanical launch envelope:** binding SHA-256 `34b9d39a5c2063baaa3c1cad3ce1e1853c66084b7ecc837dde5d966a7d1734d8`. All four admitted writer rows were terminal before admission.
- **Routing receipt:** all six current cards and their exact IV/OP source refs were inspected. The verifier alone owns the verdict. The host performed mechanical gate/probe execution. Two read-only advisory agents inspected provenance composition and D-01; both joined without writing files or commits. No fallback or missing capability occurred.
- **Round evidence collection:** the collection at `/tmp/scoped-outcome-continuation/pre-verify-collection.json` was produced successfully at the admitted HEAD by the command below. Its four receipts and writer rows were admitted by the fresh native admission.
- **Cost vector:** native token/spend totals unavailable; prompt/context bytes: 36556 B; ordered original artifacts 1,000,316 B; two advisory read-only joins; six exact source readers; one fresh full block; one serial managed batch containing 24 mutations, 16 measured baselines, eight inherited baselines and 40 command actions. Managed batch wall time 155.194 s. The full block ran from 13:24:12.280404 to 13:54:56.421285 UTC.
- **Persistence boundary:** this verifier wrote no files, changed no source/index/ref/config, committed nothing, and performed no outcome measurement or finding-decision update. The parent must persist this report and run its staged-role/lossless checks on the resulting report bytes.

The exact collection command was:

```text
python3 /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --guide docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md --wave 1 --admitted-head 20972faa0d56e6078924b366cad120db5b27d221 --capture /tmp/scoped-outcome-continuation/worker/capture-2.json --capture /tmp/scoped-outcome-continuation/cleanup-capture-2.json --capture /tmp/scoped-outcome-continuation/filename-policy-capture.json --capture /tmp/scoped-outcome-continuation/report-capture.json --integration-path references/review-cycle-phase-contract.py --integration-repair 'references/review-cycle-phase-contract.py=remove unconsumed post-terminal private-state clearing after actual worker commit' --integration-path tests/test_review_cycle_phase_contract.py --integration-repair 'tests/test_review_cycle_phase_contract.py=remove two private-field assertions while retaining public behavioral coverage' --integration-path tests/test_lightweight_contract.py --integration-repair 'tests/test_lightweight_contract.py=operator-approved exact historical filename identity exception and negative controls, D-01' --integration-path references/review-lifecycle.md --integration-repair 'references/review-lifecycle.md=canonical scope of the operator-approved historical exception, D-01' --integration-path CLAUDE.md --integration-repair 'CLAUDE.md=record approved filename policy and unchanged forward limit in project intelligence'
```

### Managed-probe capacity and closeout

- **Managed-probe capacity evidence:** Limits were `max_live_owners=1`, `max_managed_bytes=2147483648`, `min_free_bytes=1073741824`. Admission estimated 46,448,640 allocated bytes and 42,062,344 logical bytes from committed blob sizes rounded to 4,096-byte allocation units, directory/Git overhead and declared spec bytes. No checkout filters, LFS expansion or submodules enlarged the estimate.

Managed bytes changed from zero to 45,903,872 allocated / 42,128,022 logical during allocation. Free bytes changed from 32,436,912,128 to 32,389,722,112. The sole live owner was the fresh verifier. Admission succeeded without refusal.

- **Managed-probe owner closeout:** `{"clean":true,"lease_absent":true,"owner":"verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9","path":"/private/var/folders/w8/wcgmrhfn2pbcm7rn88qv8vh40000gn/T/codex-managed-probe-worktrees-v1/e2d9a06f25cd6ba28978a35828b3d8a0e469ed232380806da90cc257c13d4c8e/verifier-1f0555abd9c0ab842a784842abc0fc8a","path_absent":true,"proof_error":null,"registration_absent":true}`

- **Source-integrity evidence:** Source-integrity fingerprints before and after the batch are byte-identical, SHA-256 `19046b141b2173bfcd0f212acae7f91955776af7df5fba6ac9d29c79161f6ddf`. They cover all 1,751 tracked path contents/modes, the empty untracked set, index entries, local/shared Git administration and configuration, refs, object inventory and worktree registrations.

- **Final post-join global audit:** The final post-join audit was:

```text
python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --assert-clean --json
```

It exited 0 with `allocated_bytes=0`, `logical_bytes=0`, `managed_path_count=0`, `managed_registered_count=0`, `rows=[]`, `violations=[]`, and no duplicate owners or registry/path divergence. Its retained stdout SHA-256 is `6c44ef6f4b2d4f9b5aeb144c63c441bef67a5cab2a280081caccb6575e0a111d`.

The producer’s canonical `direct-protected-admission-v2` bytes are retained unchanged; they are not relabeled to the older schema name in the report template.

## Protected independent admission

```json
{"admission_started_at":"2026-09-17T13:24:01.398Z","admitted_writer_rows":[{"final_head":"7cf0add00591935e5ec530686d42a22f907c6077","joined_at":"2026-09-17T12:48:28.157265+00:00","owner":"01a0af59-a71a-7243-842a-b636dd5cd958","terminal_receipt":{"actual_changed_paths":["references/review-cycle-phase-contract.py","tests/test_review_cycle_phase_contract.py"],"cards":["IMPL-1","IMPL-2","IMPL-3","IMPL-4","IMPL-5","IMPL-6"],"collector_status":"normal","expected_base":"7ddcdc7d5c0552c11ffed3c50dcffba2012e817a","final_head":"7cf0add00591935e5ec530686d42a22f907c6077","owner":"01a0af59-a71a-7243-842a-b636dd5cd958","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"20972faa0d56e6078924b366cad120db5b27d221","joined_at":"2026-09-17T13:22:32.436483+00:00","owner":"orchestrator:report","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md"],"cards":[],"collector_status":"normal","expected_base":"020006be8465c9f3475fbe97debdbbe9ca8b2a98","final_head":"20972faa0d56e6078924b366cad120db5b27d221","owner":"orchestrator:report","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"d274aec9f3997e59f523203319466341457b5756","joined_at":"2026-09-17T12:49:48.484840+00:00","owner":"orchestrator:scoped-outcome-cleanup","terminal_receipt":{"actual_changed_paths":["references/review-cycle-phase-contract.py","tests/test_review_cycle_phase_contract.py"],"cards":[],"collector_status":"normal","expected_base":"7cf0add00591935e5ec530686d42a22f907c6077","final_head":"d274aec9f3997e59f523203319466341457b5756","owner":"orchestrator:scoped-outcome-cleanup","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"020006be8465c9f3475fbe97debdbbe9ca8b2a98","joined_at":"2026-09-17T13:01:26.794034+00:00","owner":"orchestrator:scoped-outcome-policy","terminal_receipt":{"actual_changed_paths":["CLAUDE.md","docs/cycle-state/review-cycle-direct-change-20260917-1137-decisions-20260917-1419.md","references/review-lifecycle.md","tests/test_lightweight_contract.py"],"cards":[],"collector_status":"normal","expected_base":"d274aec9f3997e59f523203319466341457b5756","final_head":"020006be8465c9f3475fbe97debdbbe9ca8b2a98","owner":"orchestrator:scoped-outcome-policy","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"ultra","accepted_model":"gpt-6-astra","admitted_writer_owners":["01a0af59-a71a-7243-842a-b636dd5cd958","orchestrator:report","orchestrator:scoped-outcome-cleanup","orchestrator:scoped-outcome-policy"],"execution_owner":"01a0af89-cd22-7c70-ad32-ceee1d47d4f9","expected_base":"20972faa0d56e6078924b366cad120db5b27d221","issued_at":"2026-09-17T13:24:01.398Z","no_history_run_id":"01a0af89-cd22-7c70-ad32-ceee1d47d4f9","verdict_owner":"01a0af89-cd22-7c70-ad32-ceee1d47d4f9"},"dispatch_payload_binding":{"envelope_sha256":"34b9d39a5c2063baaa3c1cad3ce1e1853c66084b7ecc837dde5d966a7d1734d8","expected_base":"20972faa0d56e6078924b366cad120db5b27d221","instruction_sha256":"6fd79860c62a07010b688d4acbe41ce2c2bc6816748c1b384ee499c33a6eb05c","native_message":"opaque","payload_bytes":36556,"payload_encoding":"plaintext-utf8","payload_sha256":"7f4b45757aa8b14bcdf3e9e47268dfbc20a3a3e3425ce8fd30673d04d9bd2e55","protocol_sha256":"2143a031af8e08c8de9b9432e453e74baaee0db028a668dd58f659f2bc97279a","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":37235,"path":"docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md","sha256":"14e9071c5455b8061c7011e9ad4d4b80d4870a925c21208dddf11fee02c5a98c"},{"bytes":829021,"path":"docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md","sha256":"d872a772e19a7de3771e495778fe4c6df6358c6317b266ea760039c6cf1a1c1f"},{"bytes":14575,"path":"docs/audits/operator-findings-20260917-1137-scoped-outcome.md","sha256":"e5e86cb8a834c0a44963b981f1c31907a86eccf4ec0e699fdd07405494ff3035"},{"bytes":54148,"path":"docs/impl-guides/scoped-outcome-verify-report-20260917-1313.md","sha256":"76b94e394e983375152c3c5856186f0460fa7ccb731fb6ee1e6eb5da3d07259f"},{"bytes":29488,"path":"docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md","sha256":"7132aac147aa59241ea9a6402eff3d1497d769f044d035bc428b28738b65b8db"},{"bytes":9756,"path":"docs/impl-guides/scoped-outcome-impl-guide-20260917-1137-goal.md","sha256":"ea62674bf8cfeba098955a9d3d1162d42f4b836547d0ba6157481592cf25d757"},{"bytes":26093,"path":"docs/impl-guides/review-cycle-direct-change-20260917-1137.md","sha256":"0f4ff7ebc4a2757e1a3bf3d539d7bbb369b795e66fbf813c44da4371d46258bc"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"ultra","verifier_resolved_model":"gpt-6-astra"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 6 |
| ✅ Implemented | 0 fully verified |
| ⚠️ Partial | 6 (100%) |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 24 |
| DoD points met | 18 (75%) |
| Tests required | 18 methods in the per-card verification inventory |
| Tests existing | 18 (100%) |
| Tests passing | 18/18 per-card methods; whole suite completed 3,433 tests, with one 188-test module timing out |
| Falsifiability samples recorded | 6 of 6 walked cards |
| Branch coverage (changed files) | Fresh complete floors unestablished |
| Mutation score (changed files) | Not measured; 24/24 selected product mutations matched |
| New findings (holistic audit) | 1 medium |

## Completion score: 50%

`(0 implemented + 6 partial × 0.5) / 6 × 100 = 50%`.

The partial outcomes identify one shared unmet global criterion. They do not negate the independently observed scoped-outcome behavior.

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01` | partial | At `20972faa0d56e6078924b366cad120db5b27d221`, carried provenance, exact source reader and V01–V03 pass. DoD 4 remains unmet because the full suite times out and complete coverage is unavailable. |
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02` | partial | At `20972faa0d56e6078924b366cad120db5b27d221`, exact current verified-subset behavior, OP-01 reader and its seven sampled assertions pass. Shared DoD 4 remains unmet. |
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03` | partial | At `20972faa0d56e6078924b366cad120db5b27d221`, named dirty-card refusals, OP-02 reader and its five sampled assertions pass. Shared DoD 4 remains unmet. |
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04` | partial | At `20972faa0d56e6078924b366cad120db5b27d221`, concurrent repair, ordinary EFF accounting, frozen admission and OP-03 reader pass. Seven sampled assertions discriminate mutations. Shared DoD 4 remains unmet. |
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05` | partial | At `20972faa0d56e6078924b366cad120db5b27d221`, committed Git changes drive ownership selection and reuse; OP-04 reader and V16–V20 pass. Shared DoD 4 remains unmet. |
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06` | partial | At `20972faa0d56e6078924b366cad120db5b27d221`, cumulative-clean entry, pending joins, complete roots and OP-05 reader pass. Seven sampled assertions discriminate mutations. Shared DoD 4 remains unmet. |

## Verification chain

- Report under test: `docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`
- Attempted set: `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06`
- Re-measured set: `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06`
- Cumulative verified set: none
- Repair set: all six attempted cards, sharing the failed global-regression criterion; IV-01 records the newly identified cause.

## Fresh full-block evidence

The host executed the entire published block once after this verifier’s dispatch at the admitted HEAD. I inspected every log, status, completion marker and recorded log digest. `/tmp/scoped-outcome-continuation/verification-gates/result.json` has SHA-256 `4a7cd326a19a63f0a12b9893099c249516a76f01d99d7d240bb69740fc547473`, overall status 1 and empty `status_after`.

Python was 3.14.5 at `/usr/local/opt/python@3.14/bin/python3.14`; `VIRTUAL_ENV` and `COVERAGE_FILE` were absent. The supplied runtime `PYTHONPATH` was retained. Independently read installed versions match the committed development pins: coverage 7.15.4, ruff 0.16.2 and mypy 2.3.0; markdown-it-py is 4.2.0.

| Command | Exit | Independent reading |
|---|---:|---|
| `python3 tools/concurrent_test_run.py` | 1 | Default depth is `full`. 57 modules completed successfully; `tests.test_falsifiable_card_contract` was killed after 1,800 s. The runner reports 3,433 completed tests across 58 modules and one failed module. |
| `python3 -m coverage report --include=references/finding_guard.py --fail-under=91` | 0 | Printed 93%; not admitted as a fresh complete floor. |
| `python3 -m coverage report --include=tools/* --fail-under=83` | 0 | Printed 86%; not admitted as a fresh complete floor. |
| `python3 -m coverage report --include=references/scratch_workspace.py --fail-under=83` | 0 | Printed 88%; not admitted as a fresh complete floor. |
| `python3 -m coverage report --include=references/review-cycle-phase-contract.py --fail-under=85` | 0 | Printed 87%; not admitted as a fresh complete floor. |
| `python3 -m coverage report --include=references/learning_report_guard.py --fail-under=95` | 0 | Printed 98%; not admitted as a fresh complete floor. |
| `python3 references/finding_guard.py check --root . --base HEAD` | 0 | 1,219 findings, 1,273 cards, 51 open; 1,035 artifacts in scope. This checks the committed source state, not this unpersisted report. |
| `python3 tools/skill_payload_budget.py` | 0 | Largest skill 47,228 B; target 48,000 B; hard cap 50,000 B. |
| `python3 -m ruff format --check .` | 0 | 215 files already formatted. |
| `python3 -m ruff check .` | 0 | All checks passed. |
| `python3 -m mypy` | 0 | No issues in 26 source files. |
| `shellcheck --severity=error` over all eight Git-listed shell paths | 0 | The exact argument list equals `git ls-files -z -- '*.sh'`; stdout is empty. |

`01.log` explicitly reports missing coverage data from the timed-out module and refuses a complete combined dataset. Therefore the five later zero statuses and printed percentages do **not** prove fresh complete coverage floors. The subsequent coverage output’s “Combined 44 files, skipped 13” does not repair the missing module.

The phase-contract module passed 205 tests; goal-loop passed 35; lightweight-contract passed 128. The timeout module reports zero completed tests against its classified 188 methods. Dots printed before termination are not counted as completed tests.

The failing-record block contains no individual test record because this is a module timeout. No unchanged gate was rerun. The implementation report’s historical wave ownership/terminal status is not treated as a completed full-suite status.

## Probe results

All rows below belong to the single fresh verifier batch. The host persisted the independently authored JSON unchanged at `.ruff_cache/scoped-outcome-verifier/fresh-samples.json`, SHA-256 `5443f21d93c1d982fef8cc21cede9e8d2f03d78f529c9d2a9242ce1f6254964a`.

The canonical result is `/tmp/scoped-outcome-continuation/verify/fresh-samples.stdout`, SHA-256 `db71a0872ddfdc40d99e142484042064ea348638210292913d39520065d0a553`; process status 0, empty stderr, completion present. Every baseline failing set was empty. Every mutant collected the expected number of tests, and every observed difference equaled its independently authored prediction. No result was neutral, refused, skipped or restored unsuccessfully.

The Card column gives primary attribution; shared assertions used by other cards are explicitly mapped in Falsifiability samples.

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| V01 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InJldHVybiByZXBsYWNlKGFkbWlzc2lvbiwgY2FyZF9zb3VyY2VzPXR1cGxlKChjYXJkLCByZWZzICYgc2VsZi50YXJnZXRfZmluZGluZ3MpIGZvciBjYXJkLCByZWZzIGluIGFkbWlzc2lvbi5jYXJkX3NvdXJjZXMpKSIsIm9sZCI6InJldHVybiBfbm9ybWFsaXNlX3Njb3BlZF9hZG1pc3Npb24oYWRtaXNzaW9uKSIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_preserves_carried_iv_provenance` |
| V02 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOiIsIm9sZCI6ImlmIHR1cGxlKHNvcnRlZChzb3VyY2VzLml0ZW1zKCkpKSAhPSBzZWxmLl9hZG1pdHRlZF9jYXJkX3NvdXJjZXM6IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_carried_provenance_refusals_are_atomic`, `test_scoped_mapping_authority_precedes_first_measurement` |
| V03 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOiIsIm9sZCI6ImlmIG5vdCBhZG1pc3Npb24uZmluZGluZ19yZWZzIDw9IHNlbGYudGFyZ2V0X2ZpbmRpbmdzOiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_carried_provenance_refusals_are_atomic` |
| V04 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImZcIi0tc2NvcGVkIHsnLCcuam9pbihzb3J0ZWQoc2VsZi5maW5kaW5nX3JlZnMpWzE6XSl9XCIiLCJvbGQiOiJmXCItLXNjb3BlZCB7JywnLmpvaW4oc29ydGVkKHNlbGYuZmluZGluZ19yZWZzKSl9XCIiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_verified_subset_is_exact` |
| V05 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6Ilwib3V0Y29tZV9tb2RlOiBjbG9zaW5nXCIsIiwib2xkIjoiXCJvdXRjb21lX21vZGU6IHNjb3BlZFwiLCIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_verified_subset_is_exact` |
| V06 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgc2VsZi5fYWNjZXB0ZWRfdmVyaWZpY2F0aW9uX3JlcG9ydCBpcyBOb25lOiIsIm9sZCI6IiAgICAgICAgaWYgKFxuICAgICAgICAgICAgc2VsZi5fYWNjZXB0ZWRfdmVyaWZpY2F0aW9uX3JlcG9ydCBpcyBOb25lXG4gICAgICAgICAgICBvciB2ZXJpZmljYXRpb25fcmVwb3J0ICE9IHNlbGYuX2FjY2VwdGVkX3ZlcmlmaWNhdGlvbl9yZXBvcnRcbiAgICAgICAgICAgIG9yIHZlcmlmaWNhdGlvbl9yZXBvcnQgIT0gc2VsZi5wb2ludGVycy52ZXJpZmljYXRpb25fY2hhaW5faGVhZFxuICAgICAgICApOiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_absent_stale_foreign_empty_and_incomplete_mapping_are_atomic` |
| V07 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOiIsIm9sZCI6ImlmIHZhbHVlcyAmIHJlZnMgYW5kIG91dGNvbWVzW2NhcmRdIGlzIG5vdCBDYXJkT3V0Y29tZS5WRVJJRklFRDoiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_new_scoped_begin_cannot_use_historical_union_or_stale_report`, `test_scoped_carried_provenance_refusals_are_atomic`, `test_scoped_dirty_cards_are_refused_with_outcome` |
| V08 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOiIsIm9sZCI6ImlmIHNlbGYubWVhc3VyZWRfcmVmcyAhPSBhZG1pc3Npb24uZmluZGluZ19yZWZzOiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_finish_rejects_forgery_partial_measurement_and_bad_eff_atomically` |
| V09 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgRmFsc2U6Iiwib2xkIjoiICAgICAgICBpZiBhbnkoXG4gICAgICAgICAgICB0eXBlKG91dGNvbWUpIGlzIG5vdCBDYXJkT3V0Y29tZSBmb3IgXywgb3V0Y29tZSBpbiBzZWxmLnZlcmlmaWNhdGlvbl9yb3dzXG4gICAgICAgICk6IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_public_values_are_copied_and_revalidated` |
| V10 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InBhc3MiLCJvbGQiOiJzZWxmLm91dGNvbWVzLmVmZmVjdF9wZW5kaW5nLmFwcGVuZChiYXRjaCkiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_outcome_and_repair_coexist` |
| V11 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InBhc3MiLCJvbGQiOiJzZWxmLl9jeWNsZV90YXJnZXRfbGluZWFnZSB8PSBuZXdfcmVmcyIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_outcome_and_repair_coexist` |
| V12 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBkZWYgZW50ZXJfb3V0Y29tZShzZWxmKSAtPiBOb25lOlxuICAgICAgICBpZiBGYWxzZToiLCJvbGQiOiIgICAgZGVmIGVudGVyX291dGNvbWUoc2VsZikgLT4gTm9uZTpcbiAgICAgICAgaWYgc2VsZi5wZW5kaW5nX3Njb3BlZF9vdXRjb21lczoiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_late_scoped_finish_uses_frozen_admission_and_joins_before_closing` |
| V13 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgc2VsZi5wZW5kaW5nX3Njb3BlZF9vdXRjb21lczpcbiAgICAgICAgICAgIHNlbGYucGhhc2UgPSBQaGFzZS5TVUNDRVNTXG4gICAgICAgICAgICByZXR1cm4iLCJvbGQiOiIgICAgICAgIGlmIHNlbGYucGVuZGluZ19zY29wZWRfb3V0Y29tZXM6XG4gICAgICAgICAgICByYWlzZSBUcmFuc2l0aW9uVmlvbGF0aW9uKFxuICAgICAgICAgICAgICAgIFwic3VjY2VzcyByZXF1aXJlcyBqb2luaW5nIHBlbmRpbmcgc2NvcGVkIG1lYXN1cmVtZW50c1wiXG4gICAgICAgICAgICApIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_late_scoped_finish_uses_frozen_admission_and_joins_before_closing` |
| V14 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InNlbGYuX3Njb3BlZF9yZXN1bHRzW3JlcG9ydF0gPSByZXBsYWNlKHJlc3VsdCwgYWRtaXNzaW9uPXJlcGxhY2UoYWRtaXNzaW9uLCB2ZXJpZmljYXRpb25fcmVwb3J0PXNlbGYucG9pbnRlcnMudmVyaWZpY2F0aW9uX2NoYWluX2hlYWQpKSIsIm9sZCI6InNlbGYuX3Njb3BlZF9yZXN1bHRzW3JlcG9ydF0gPSByZXN1bHQiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_late_scoped_finish_uses_frozen_admission_and_joins_before_closing` |
| V15 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIG9yIEZhbHNlIiwib2xkIjoiICAgICAgICAgICAgb3IgcmVwb3J0IGluIHNlbGYuX3Njb3BlZF9yZXN1bHRzIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_scoped_finish_rejects_forgery_partial_measurement_and_bad_eff_atomically` |
| V16 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05` | `tools/worker_terminal_record.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIFwiLS1uby1yZW5hbWVzXCIsXG4gICAgICAgICAgICBcIi16XCIsXG4gICAgICAgICAgICBcIkhFQURcIixcbiAgICAgICAgICAgIFwiLS1cIiwiLCJvbGQiOiIgICAgICAgICAgICBcIi0tbm8tcmVuYW1lc1wiLFxuICAgICAgICAgICAgXCItelwiLFxuICAgICAgICAgICAgZXhwZWN0ZWRfYmFzZSxcbiAgICAgICAgICAgIFwiLS1cIiwiLCJ0YXJnZXQiOiJ0b29scy93b3JrZXJfdGVybWluYWxfcmVjb3JkLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_scope_is_derived_from_committed_git_paths` |
| V17 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05` | `tools/round_evidence.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InBhdGggPT0gYm91bmRhcnkiLCJvbGQiOiJwYXRoID09IGJvdW5kYXJ5IG9yIChib3VuZGFyeS5lbmRzd2l0aChcIi9cIikgYW5kIHBhdGguc3RhcnRzd2l0aChib3VuZGFyeSkpIiwidGFyZ2V0IjoidG9vbHMvcm91bmRfZXZpZGVuY2UucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_scope_is_derived_from_committed_git_paths` |
| V18 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InJldHVybiBmcm96ZW5zZXQocmVwYWlyYWJsZSkiLCJvbGQiOiJyZXR1cm4gZnJvemVuc2V0KHJlcGFpcmFibGUgfCBzZXQoY2hhbmdlZF9kZWNsYXJlZF9zY29wZSkpIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_scope_is_derived_from_committed_git_paths` |
| V19 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIG93bl9jYXJkcyAmIGNoYW5nZWQ6Iiwib2xkIjoiaWYgbm90IG93bl9jYXJkcyAmIGNoYW5nZWQ6IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_scope_is_derived_from_committed_git_paths` |
| V20 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIEZhbHNlOiIsIm9sZCI6IiAgICAgICAgICAgIGlmIChcbiAgICAgICAgICAgICAgICBmYWN0Lm1lYXN1cmVtZW50X2NvbW1pdCAhPSBhZG1pc3Npb24ubWVhc3VyZW1lbnRfY29tbWl0XG4gICAgICAgICAgICAgICAgb3IgZmFjdC5jbG9zaW5nX3ZlcmlmaWNhdGlvbl9yZXBvcnRcbiAgICAgICAgICAgICAgICAhPSBzZWxmLnBvaW50ZXJzLnZlcmlmaWNhdGlvbl9jaGFpbl9oZWFkXG4gICAgICAgICAgICApOiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_refuses_missing_wrong_and_foreign_baseline_facts` |
| V21 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgc2VsZi5waGFzZSBpcyBub3QgUGhhc2UuVkVSSUZZX0NMRUFOOlxuICAgICAgICAgICAgc2VsZi5waGFzZSA9IFBoYXNlLk9VVENPTUVcbiAgICAgICAgICAgIHJldHVybiIsIm9sZCI6IiAgICAgICAgaWYgc2VsZi5waGFzZSBpcyBub3QgUGhhc2UuVkVSSUZZX0NMRUFOOlxuICAgICAgICAgICAgcmFpc2UgVHJhbnNpdGlvblZpb2xhdGlvbihcbiAgICAgICAgICAgICAgICBcIm91dGNvbWUgcmVxdWlyZXMgYSBjdW11bGF0aXZlIGNsZWFuIHZlcmlmaWNhdGlvbiBjaGFpblwiXG4gICAgICAgICAgICApIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_requires_clean_and_covers_all_roots` |
| V22 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgY3VycmVudF9icmFuY2hfb3BlbjpcbiAgICAgICAgICAgIHNlbGYucGhhc2UgPSBQaGFzZS5PVVRDT01FXG4gICAgICAgICAgICByZXR1cm4iLCJvbGQiOiIgICAgICAgIGlmIGN1cnJlbnRfYnJhbmNoX29wZW46XG4gICAgICAgICAgICByYWlzZSBUcmFuc2l0aW9uVmlvbGF0aW9uKFxuICAgICAgICAgICAgICAgIFwib3V0Y29tZSByZXF1aXJlcyBhbiBlbXB0eSB0YXJnZXQtb3BlbiBPUC9JVi9FRkYgc3Vic2V0IGZvciBcIlxuICAgICAgICAgICAgICAgIFwidGhlIGN1cnJlbnQgYnJhbmNoXCJcbiAgICAgICAgICAgICkiLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3Jldmlldy1jeWNsZS1waGFzZS1jb250cmFjdC5weSJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_requires_clean_and_covers_all_roots` |
| V23 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIEZhbHNlOiIsIm9sZCI6ImlmIG1lYXN1cmVkICE9IHNjb3BlLmZyZXNoX3JlZnM6IiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_requires_clean_and_covers_all_roots` |
| V24 | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgc2VsZi5fc3luY19vdXRjb21lX3BvaW50ZXJzKClcbiAgICAgICAgcmV0dXJuIHNlbGYucG9pbnRlcnMucm9vdF9zb3VyY2VzWzBdIiwib2xkIjoiICAgICAgICBzZWxmLl9zeW5jX291dGNvbWVfcG9pbnRlcnMoKVxuICAgICAgICByZXR1cm4gc291cmNlIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills-scoped-outcome --ref 20972faa0d56e6078924b366cad120db5b27d221 --owner verifier:01a0af89-cd22-7c70-ad32-ceee1d47d4f9 --spec .ruff_cache/scoped-outcome-verifier/fresh-samples.json --max-live-owners 1 --max-managed-bytes 2147483648 --min-free-bytes 1073741824 --json` | match | `test_closing_requires_clean_and_covers_all_roots` |

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01` | 13 | `S=ceil(sqrt(13))=4`: T1.a1→V01; T2.a1→V02; T2.a2→V03; T3.a2→V02 | V01 strips admitted provenance; V02 disables frozen-mapping equality; V03 disables target membership. Exact bytes are in the corresponding canonical payloads. | V01→T1; V02→T2,T3; V03→T2. All predicted sets equal observed sets. | Byte-identical; all associated runner restores true. |
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02` | 40 | `S=7`: T1.a1→V01; T5.a5→V04; T5.a6→V05; T10.a2→V06; T11.a3→V07; T13.a1→V08; T14.a1→V09 | Canonical V01,V04–V09 payloads alter provenance, requested command scope, rendered mode, current-report validation, explicit outcomes, measured-ref equality and typed outcomes. | V01→T1; V04,V05→T5; V06→T10; V07→T2,T6,T11; V08→T13; V09→T14. | Byte-identical; no failed restore. |
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03` | 19 | `S=5`: T2.a4→V07; T6.a1→V07; T10.a2→V06; T11.a3→V07; T14.a1→V09 | Canonical V06,V07,V09 payloads remove current-report, dirty-outcome and typed-outcome checks. | V06→T10; V07→T2,T6,T11; V09→T14. V07 discriminates the three sampled methods separately. | Byte-identical; no failed restore. |
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04` | 38 | `S=7`: T7.a5→V10; T7.a9→V11; T12.a1→V12; T12.a2→V13; T12.a3→V14; T13.a1→V08; T13.a3→V15 | Canonical V08,V10–V15 payloads remove EFF queue/lineage writes, bypass pending joins, rewrite frozen verification evidence, weaken measurement equality and permit report-name reuse. | V10,V11→T7; V12,V13,V14→T12; V08,V15→T13. | Byte-identical; no failed restore. |
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05` | 22 | `S=5`: T4.a5→V16; T4.a7→V17; T4.a8→V18; T4.a9→V19; T17.a1→V20 | Canonical V16–V20 change the Git diff base, remove directory ownership, drop changed-card selection, invert reuse eligibility and disable baseline identity validation. | V16–V19→T4; V20→T17. | Byte-identical; no failed restore. |
| `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06` | 48 | `S=7`: T9.a1→V21; T9.a2→V22; T9.a3→V23; T9.a5→V24; T12.a1→V12; T12.a2→V13; T17.a1→V20 | Canonical V12,V13,V20–V24 bypass pending joins, clean/open-set entry guards, exact fresh coverage, source sequencing and baseline identity. | V21–V24→T9; V12,V13→T12; V20→T17. | Byte-identical; no failed restore. |

## Ordered assertion inventory

The inventory conservatively includes the retained assertion obligations carried into this repair, as well as the repair’s 24 new assertion callsites. It does not shrink earlier cards to zero merely because their behavior already existed. An `assert_atomic` call is one compound assertion identity requiring both refusal and unchanged state; loop iterations are not multiplied.

For T1–T17, the full method prefix is `tests.test_review_cycle_phase_contract.ScopedOutcomeTests.` and the source is `tests/test_review_cycle_phase_contract.py` at the verified commit. Within each row, `a1`, `a2`, … identify the listed source lines in order.

| ID | Exact method suffix | Ordered assertion lines |
|---|---|---|
| T1 | `test_scoped_preserves_carried_iv_provenance` | 7683, 7684, 7685, 7686, 7688, 7689 |
| T2 | `test_scoped_carried_provenance_refusals_are_atomic` | 7703, 7710, 7723, 7731 |
| T3 | `test_scoped_mapping_authority_precedes_first_measurement` | 7741, 7784, 7790 |
| T4 | `test_closing_scope_is_derived_from_committed_git_paths` | 7826, 7836, 7851, 7852, 7854, 7855, 7875, 7881, 7898, 7902, 7905 |
| T5 | `test_scoped_verified_subset_is_exact` | 7913, 7914, 7915, 7918, 7919, 7931, 7932, 7934, 7935, 7936, 7937, 7938, 7939, 7940 |
| T6 | `test_scoped_dirty_cards_are_refused_with_outcome` | 7946, 7955 |
| T7 | `test_scoped_outcome_and_repair_coexist` | 7985, 7988, 7989, 7990, 7993, 7997, 7998, 7999, 8000, 8001, 8005, 8006, 8007 |
| T8 | `test_closing_remeasures_only_changed_scoped_achievements` | 8037, 8038, 8042, 8047, 8067, 8068, 8078 |
| T9 | `test_closing_requires_clean_and_covers_all_roots` | 8083, 8085, 8089, 8103, 8104, 8105, 8114 |
| T10 | `test_scoped_absent_stale_foreign_empty_and_incomplete_mapping_are_atomic` | 8120, 8147 |
| T11 | `test_new_scoped_begin_cannot_use_historical_union_or_stale_report` | 8156, 8159, 8162, 8170 |
| T12 | `test_late_scoped_finish_uses_frozen_admission_and_joins_before_closing` | 8179, 8180, 8182, 8185, 8187 |
| T13 | `test_scoped_finish_rejects_forgery_partial_measurement_and_bad_eff_atomically` | 8221, 8229, 8232 |
| T14 | `test_scoped_public_values_are_copied_and_revalidated` | 8239, 8242, 8254, 8262 |
| T15 | `test_scoped_eff_drains_normally_and_preserves_active_effect_repair` | 8287, 8302, 8356, 8357, 8358, 8359, 8386, 8393, 8425, 8434, 8435, 8436, 8437 |
| T16 | `test_later_nonachievement_replaces_older_achievement_even_with_late_finish` | 8455, 8456 |
| T17 | `test_closing_refuses_missing_wrong_and_foreign_baseline_facts` | 8492, 8502 |
| P1 | `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_impl_guide_goal_summary_keeps_outcome_after_cumulative_clean` | Ordered callsites: `assertIn` scoped wording, `assertRegex` closing ordering, `assertLess` fresh verification before cumulative clean; method starts at `tests/test_goal_loop_contract.py:998`. |

The card inventories are ordered concatenations: IMPL-01 = T1,T2,T3; IMPL-02 = T1,T2,T3,T5,T10,T11,T13,T14; IMPL-03 = T2,T6,T10,T11,T13,T14; IMPL-04 = T7,T12,T13,T14,T15; IMPL-05 = T4,T8,T16,T17; IMPL-06 = T4,T8,T9,T12,T15,T17,P1.

The spec deliberately omitted `evidence_plan`, so the canonical runner used singleton execution. Its raw-A field is consequently null; the independently enumerated per-card A/S values above provide the assertion inventory. No grouping route or fallback was used.

Actual batch economics, applicable to every row above: `G=24`, `C=16`, `F=0`; 24 mutation actions, 16 measured baseline actions, eight inherited baselines, 40 total command actions; one reset, zero reset failures, 24 verified restorations. Planned and actual action counts agree. The inherited baselines are V05←V04, V11←V10, V13/V14←V12, V19←V18 and V22/V23/V24←V21; each uses the exact same command and target with verified intervening restoration. V15 received a new measured baseline.

V01 and V02 were the first serial compile-safe readings and both matched. The singleton runner reports no grouped-pilot designation. Every listed assertion identity occurs once within its card’s sample; shared obligations across cards are explicit. V02’s two sampled methods and V07’s three sampled methods have separate observed failing-test identities.

V08 and V09 establish sensitivity to the specific validation/diagnostic being sampled; another guard may still refuse malformed input. V15 establishes report-name collision detection at T13.a3, not the separate duplicate-finish assertion at T13.a2. These narrower readings are not promoted into broader claims.

### Retained production-revert proof

I also inspected the existing integrator evidence at `/tmp/scoped-outcome-continuation/integrator-probes.json`, SHA-256 `4c3d104d539823f2a54e0784d18fb0a268b457309457690686891bd3a741f301`.

Its `FULL-BASELINE-PRODUCTION-REVERT` kept the five original scoped-outcome tests and reverted the full production file. The report’s decoded old payload is 268,624 B, SHA-256 `c9dde5581a1a892975e689ec3b8a12b1d56856c14ed79f4340c00e651342d424`, and equals the current production bytes. The new payload is 249,242 B, SHA-256 `a2a3caaa2d5a5c93c9667230b95268e9955792f5143c491cdad58a4006804611`, and equals the original baseline blob.

That retained run collected five green baseline tests, reddened all five after the revert and restored successfully. It supports the retained tests’ production dependency. It is prior integrator evidence, not one of this verifier’s fresh 24 mutations.

## Per-card verification

### IMPL-01 — Preserve admitted carried-IV provenance ⚠️

**Status:** Behavior and independent sampling pass; the shared global-regression requirement remains unmet.

**DoD checklist:**

- [x] Legal carried-IV replan followed by fresh explicit verification accepts the complete current-IV/predecessor-IV/canonical-OP mapping. `_reset_for_replanned_guide` freezes normalized target-card provenance; `begin_scoped_outcome` checks its equality separately from selected target membership.
- [x] `test_scoped_preserves_carried_iv_provenance` passes. The exact original IV-01 reader exits 0 and prints `admitted=True`.
- [x] The implementation’s per-bullet walk and managed restores were inspected; this verifier completed `A=13`, `S=4`, V01–V03.
- [ ] DoD 4: the complete published suite timed out; complete fresh coverage is unestablished.

**Tests and edge cases:** T1 verifies public admission/result contents after caller-object tampering and copying. T2 rejects removed, added or replaced provenance, provenance-only selection, interface pollution and a dirty covering card before mutation. T3 rejects swapped card mappings before the first measurement.

**Architecture:** The shared admission/reset layer is appropriate. Direct, direct-origin, carried, re-carried and EFF paths use the shared reset; full re-audit replaces the same frozen mapping. The latter composition paths were inspected statically; the new focused regression executes the carried route.

### IMPL-02 — Establish exact verified-subset measurement ⚠️

**Status:** Exact subset selection and immutable evidence pass; the shared global criterion remains unmet.

**DoD checklist:**

- [x] A scoped reading uses the current accepted report’s explicitly verified subset, exact source refs and complete card mapping. It does not substitute historical cumulative verification.
- [x] The named scenario tests pass. The exact OP-01 reader exits 0 with `behavioral_pass=True`.
- [x] The implementation walk is present and this verifier completed `A=40`, `S=7`, using V01,V04–V09.
- [ ] DoD 4: the fresh whole block failed and cannot establish complete coverage floors.

**Tests and edge cases:** T5 checks exact command scope, rendered scoped mode, measured refs and unchanged lifecycle pointers. T10 covers absent/stale/foreign/empty/incomplete inputs. T11 distinguishes current explicit verification from the historical union. T13/T14 test forged, partial and malformed public evidence.

**Architecture:** Validation precedes admission-state writes. Scope, source, current verification and frozen provenance remain separate constraints.

### IMPL-03 — Establish dirty-card refusal and named outcomes ⚠️

**Status:** Dirty-card rejection passes, including explicit diagnostics; the global criterion remains unmet.

**DoD checklist:**

- [x] Partial, failed, blocked and currently not-checked covering cards refuse scoped admission with the relevant card/outcome.
- [x] The required tests pass. The exact OP-02 reader exits 0 with `behavioral_pass=True`.
- [x] The implementation walk is present and this verifier completed `A=19`, `S=5`, using V06,V07,V09.
- [ ] DoD 4: the global regression run timed out and coverage admission failed.

**Tests and edge cases:** T6 exercises all three dirty terminal values and shared ownership. T11 rejects a historically verified card absent from the current report’s verified rows. T2 confirms the same rule after a real carried-IV replan. T14 revalidates typed outcomes rather than trusting a forged public value.

**Architecture:** The existing scoped-admission validation owns this refusal. No separate permissive route was introduced.

### IMPL-04 — Establish concurrent repair and ordinary EFF ⚠️

**Status:** Repair coexistence, EFF accounting and pending joins pass; the global criterion remains unmet.

**DoD checklist:**

- [x] Scoped measurement coexists with repair without rewriting its pending attempt, round or guide. Emitted EFF refs use ordinary queue, open-set and lineage accounting.
- [x] The required tests pass. The exact OP-03 reader exits 0 with `behavioral_pass=True`.
- [x] The implementation walk is present and this verifier completed `A=38`, `S=7`, using V08,V10–V15.
- [ ] DoD 4: the full suite did not complete, and fresh complete coverage remains unavailable.

**Tests and edge cases:** T7 executes both start orders. T12 verifies that a late finish retains its admitted verification report and must join before closing/success. T13 rejects forged/partial evidence and report-name reuse. T15 exercises ordinary EFF draining and preservation of an active effect repair.

**Architecture:** The existing outcome queue and target-lineage mechanisms remain authoritative. No parallel outcome state store was added.

### IMPL-05 — Establish changed-scope closing selection from Git ⚠️

**Status:** The new integration evidence establishes actual Git-derived scope; the global criterion remains unmet.

**DoD checklist:**

- [x] Changed declared ownership selects fresh measurement; untouched achieved findings retain valid provenance-backed reuse.
- [x] The named tests and new committed-Git integration test pass. The exact OP-04 reader exits 0 with `behavioral_pass=True`.
- [x] The implementation walk is present and this verifier completed `A=22`, `S=5`, V16–V20.
- [ ] DoD 4: the shared global regression and complete-coverage requirements remain unmet.

**Tests and edge cases:** T4 creates committed measurement and repair revisions, derives changed paths through `git_changed_paths`, parses the measured guide’s ownership and feeds the resulting card set into selection and closing. It covers directory ownership, exact files, new files, both rename endpoints, deletion and unrelated paths; a similarly prefixed sibling remains outside ownership. T17 rejects missing, wrong, duplicate, foreign and malformed baseline facts.

**Architecture:** Git enumeration remains in the existing mechanical tools. The phase oracle consumes explicit scope facts. Mutating the Git base, directory matching, card selection or reuse decision independently reddens the integration test.

### IMPL-06 — Establish cumulative-clean complete closing ⚠️

**Status:** Clean closing, pending joins and complete root traversal pass; the global criterion remains unmet.

**DoD checklist:**

- [x] Closing requires cumulative clean verification, an empty target-open subset, joined scoped work and complete required root coverage.
- [x] The required tests and planner-ordering contract pass. The exact OP-05 reader exits 0 with `behavioral_pass=True`.
- [x] The implementation walk is present and this verifier completed `A=48`, `S=7`, using V12,V13,V20–V24.
- [ ] DoD 4: the fresh full suite timed out and did not produce an admissible complete coverage dataset.

**Tests and edge cases:** T9 refuses dirty entry, open-target entry and incomplete fresh measurement, then requires the second source before success. T12 prevents pending scoped work from being bypassed. T8/T17 bind reuse to the correct measurement commit and current closing verification. P1 preserves verification-before-clean and closing-before-business-verification ordering.

**Architecture:** The original package/root identity and spent round count remain intact. The existing cost-only factory permits current OP and IV measurement sources; the earlier original-only-root diagnosis is not carried forward.

## Business-condition conformance

These booleans record observed implementation behavior at the pinned commit. They are not an outcome-review result, achieved-finding declaration or terminal cycle-success attestation.

| Condition | Boolean | Meaning and evidence |
|---|---|---|
| BC-1 | true | Exact current verified-subset behavior passes the original OP-01 reader, T5/T10/T11 and fresh mutations. |
| BC-2 | true | Dirty/currently not-checked covering cards refuse with named outcomes; OP-02, T2/T6/T11 and V07 pass. |
| BC-3 | true | Concurrent repair and ordinary EFF accounting preserve package/round/pending state; OP-03, T7/T12/T15 and fresh mutations pass. |
| BC-4 | true | Actual committed Git changes drive ownership selection and fresh-versus-reused measurement; OP-04, T4/T8/T17 and V16–V20 pass. |
| BC-5 | true | Cumulative clean, pending joins, complete roots and closing order hold; OP-05, T9/T12/P1 and fresh mutations pass. |
| full_regression | false | The fresh full suite timed out in one module. |
| quality_gates | false | The published block returned 1, and complete fresh coverage floors were not established. |
| holistic_audit | false | The audit was completed and found the reproducible IV-01 performance regression. |

## Holistic audit

### Consistency across cards — ✅

The source readers, scoped admission, repair selection, EFF accounting and closing sequence agree. Frozen provenance is retained without making provenance-only refs selectable. Initial-guide union validation and replanned-guide exact mapping validation remain distinct.

All seven original artifacts were read. The package’s original Goal doc, First guide, Parent cycle, six current targets and spent round count were preserved. No new package or root identity was inferred.

### Regressions — ❌

The fresh full suite failed by its own 1,800-second module timeout. `tests.test_falsifiable_card_contract` emitted no usable coverage data; the runner refused complete combination.

Independent bounded measurements reproduce quadratic scanning in `three_digit_reference_defects` on prefixes of the implementation report’s 714,926-character canonical payload. A full-report invocation also exceeded a separate 30-second observation bound and its child was killed and joined. IV-01 records this repairable defect.

The former historical filename failure did not recur in the completed lightweight-contract module.

### Missed aspects — ⚠️

The six cards’ behavior and sampling obligations are covered. Their common global-regression criterion is still open. The report reader’s handling of large canonical payloads was not covered by the implementation’s scoped evidence and is now a new holistic finding.

### Implementation cleanliness — ✅

The production change uses one frozen normalized mapping and existing reset/admission paths. Public-behavior assertions replaced private-state assertions. No unrelated architecture, cache or lifecycle registry was introduced.

D-01 is bound to the approved historical path, adding commit `46c035599e078d66966c8193fefefa1ced35f1ee` and unchanged blob `2b91ed23599bd3521d2b6a8f3329f18c813ac2ec`. The 229-byte prospective ceiling, original ancestry boundary and floor of two older exemptions remain unchanged. Controls for new ASCII/Unicode names, copied paths, changed staging, removal and re-addition are present and passed within the 128-test lightweight module.

The new two-line provenance comment at `references/review-cycle-phase-contract.py:5242` explains why admission authority must be separate from selection: keep. The D-01 two-line comment at `tests/test_lightweight_contract.py:3417` explains the narrow historical exception: keep. The helper docstring names its exact identity check: keep. No extraction is warranted for those short explanations.

### Quality metrics — ❌

The full suite completed 3,433 tests; the remaining module’s 188 expected tests were not reported complete. All 18 per-card inventory methods passed within their completed modules.

The coverage percentages printed later are retained as output only. They are not admitted as fresh complete measurements. No conventional mutation score was produced; selected falsifiability evidence is 24 matching mutations and 24 verified restores.

Machine-readable per-test durations were not available in the retained full-block evidence. Module durations are not substituted for single-test mean, median or percentile measurements.

### Security & performance of new code — ❌

The provenance fix retains fail-closed validation and immutable evidence. No new security defect was found in its inspected scope.

The newly committed report exposes an existing unbounded regex retry pattern in a mandatory corpus reader. This is a material performance regression for the integrated artifact set and prevents timely completion of the release gate. The actual timed-out process stack was not sampled; the causal diagnosis rests on source inspection, the new payload, bounded scaling measurements and the direct full-report timeout.

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Regression | medium | `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06` | `tests/test_falsifiable_card_contract.py:6031`, `three_digit_reference_defects` at line 6041; triggered by `docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md:278` | The unanchored greedy path prefix retries through a 714,926-character canonical payload without a matching suffix. Independent doubling measurements show roughly quadratic cost; a direct full-report read exceeds 30 s. The fresh 188-test module times out at 1,800 s, preventing a complete coverage dataset and leaving every card’s global criterion unmet. | Bound reference scanning work while preserving detection of real malformed finding refs. Add a regression with a long canonical payload and adjacent real references, then complete the unchanged full published block and fresh independent verification. |

The measured reader is:

```text
[A-Za-z0-9_./-]+\.md#([A-Z]{2,4}-0\d\d)
```

It is applied to raw artifact text. Both this reader and the concurrent runner are unchanged from baseline `4327`; the new integrated report supplies the long nonmatching token.

| Exact payload prefix | Elapsed seconds | Defects returned |
|---:|---:|---|
| 4,096 characters | 0.065881 | `[]` |
| 8,192 characters | 0.258530 | `[]` |
| 16,384 characters | 1.040999 | `[]` |
| 32,768 characters | 4.179819 | `[]` |
| 65,536 characters | 16.051281 | `[]` |

The positive malformed-reference control was detected and the valid two-digit control returned no defect. The separate full-report observation returned `reader_completed=false`, `timeout_seconds=30`, `child_killed_and_joined=true`, elapsed 30.010 s. No gate parameter or source file was changed for these observations.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md#IV-01` | The reference reader completes the full immutable implementation report within a 30-second observation bound and returns no malformed-reference defects; the unchanged full suite then completes with a fresh complete coverage dataset. | From the target repository, an independent verifier runs `/usr/local/opt/python@3.14/bin/python3.14 -B -c 'from pathlib import Path; from tests.test_falsifiable_card_contract import three_digit_reference_defects; p="docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md"; print(three_digit_reference_defects([(p,Path(p).read_text())]))'` as a child with a 30-second timeout, recording completion, exit status, stdout and elapsed time; kill and join on timeout. Then inspect the actual completion/status/coverage evidence from `python3 tools/concurrent_test_run.py` at the repaired commit. | Full-report reader exceeded 30 seconds and was killed/joined; 65,536-character prefix took 16.051281 s. Fresh full suite exited 1 after the falsifiable-card module’s 1,800-second timeout and refused complete coverage combination. |

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep the existing digest-order rationale because swapping guard order destroys independent evidence.","judgment":"legitimate-why","lines":11,"path":"references/review-cycle-phase-contract.py","start":4183},{"decision":"Keep the existing push-event distinction because branch creation and manual dispatch must remain valid.","judgment":"legitimate-why","lines":20,"path":"tests/test_lightweight_contract.py","start":1704},{"decision":"Keep the existing second terminal-defense rationale because phase mutation must not revive success.","judgment":"legitimate-why","lines":5,"path":"tests/test_review_cycle_phase_contract.py","start":11033}],"judgments":[{"decision":"pass","evidence":"Complete admitted provenance and selectable target membership are different constraints; frozen mapping equality precedes selection and mutation. V01-V03 reproduce the distinction.","rule":"Think Before Coding","subject":"references/review-cycle-phase-contract.py begin_scoped_outcome"},{"decision":"pass","evidence":"One immutable normalized mapping is reused across IV, EFF and full replan routes; no second lifecycle store or new public routing surface was added.","rule":"Simplicity First","subject":"references/review-cycle-phase-contract.py _reset_for_replanned_guide"},{"decision":"pass","evidence":"D-01 is confined to the approved path, adding commit and unchanged stage-zero blob; original ancestry boundary, floor and prospective 229-byte ceiling remain intact.","rule":"Surgical Changes","subject":"tests/test_lightweight_contract.py historical_path_component_exemption"},{"decision":"needs-change","evidence":"The report contains a 714926-character canonical payload. The unchanged reference reader shows quadratic scaling and the fresh full suite times out after 1800 seconds; complete fresh coverage is unavailable despite all 24 scoped samples matching.","rule":"Goal-Driven Execution","subject":"docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md and tests/test_falsifiable_card_contract.py three_digit_reference_defects"}],"measurement":{"base":"7ddcdc7d5c0552c11ffed3c50dcffba2012e817a","changed_paths":[{"base":{"blob_oid":"d470a89d64d37b9f47ceedfce967bad3f16c10df","bytes":50911,"sha256":"82d18678e5c474c2fa990dcc0599785a304dbca0998a49618bdfbf5ed0f53c69"},"head":{"blob_oid":"685e7096a15b361df25e813755f7aed3457e8781","bytes":51382,"sha256":"fde40eecf876ba25ba595d5f3f1b8df883234c750abd037205d2a61fa65a2490"},"old_path":"CLAUDE.md","path":"CLAUDE.md","status":"M"},{"base":{"blob_oid":"497b96499de71cae7133d95c73f715837a6aa619","bytes":3095,"sha256":"26b68c21c0a600d3696d62e141bab74d71a230a30f16d71937cee59915241cf8"},"head":{"blob_oid":"90545bde34d88a0f99f6cfe846135542c55399d7","bytes":4096,"sha256":"12c51d9b9499d277418d43fc5a74712f29bdec6fe03adcaf878ec302a32e3b45"},"old_path":"docs/cycle-state/review-cycle-direct-change-20260917-1137-decisions-20260917-1419.md","path":"docs/cycle-state/review-cycle-direct-change-20260917-1137-decisions-20260917-1419.md","status":"M"},{"base":null,"head":{"blob_oid":"548948d065ac3478b95acafaf137de9a42dfd2f9","bytes":829021,"sha256":"d872a772e19a7de3771e495778fe4c6df6358c6317b266ea760039c6cf1a1c1f"},"old_path":null,"path":"docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md","status":"A"},{"base":{"blob_oid":"bb2c119d0e9dd42c37f32fc38fff8277f30bbb77","bytes":267526,"sha256":"6f1aee262f205c4701fff3d8ef9c0c7b5f0a3e65149b4e7b4337687cf6683572"},"head":{"blob_oid":"fb039257fd4ebdc446c64bb37925d6bcbd41d179","bytes":268624,"sha256":"c9dde5581a1a892975e689ec3b8a12b1d56856c14ed79f4340c00e651342d424"},"old_path":"references/review-cycle-phase-contract.py","path":"references/review-cycle-phase-contract.py","status":"M"},{"base":{"blob_oid":"24fe3fa0cb2851d4e819295b28a35cafeaabea68","bytes":44915,"sha256":"af95dc08ef32a8249a7e5592567b522537a3810f5c231f77b18f802a1b65426e"},"head":{"blob_oid":"e414b550a56a8bdc871089e872c3c71c7a8f80ca","bytes":44915,"sha256":"83cf47696cbd82db1b01ef3da051fcec55caba5dd2ee8273cb968a212f891de5"},"old_path":"references/review-lifecycle.md","path":"references/review-lifecycle.md","status":"M"},{"base":{"blob_oid":"3829b6a1373c967e095332966b56e95e4f4b78a2","bytes":292995,"sha256":"d0b8860cc573826cce97bbfad4b3eb40450c16a252d6903267fd3d5551ab2cfb"},"head":{"blob_oid":"282a033583316862af3cd32760b166a187a5482a","bytes":298004,"sha256":"53e77598b46cf08fc05a563047d30112cd56011745c7d9de9eb96a1c2d940442"},"old_path":"tests/test_lightweight_contract.py","path":"tests/test_lightweight_contract.py","status":"M"},{"base":{"blob_oid":"f07682f3c1aefe9b06433ec039cedf971a727fe6","bytes":512271,"sha256":"51d338cc296ce543556631ff6a89105ddb84b6477dd54707d285b601fd1b5e4b"},"head":{"blob_oid":"4d96ce390339ca174a9173a9b87ab2ef20b0d53b","bytes":525256,"sha256":"14fa841b4d32d46d7add976bfd9935da1b74f162c1e61ed408ad16922d2de045"},"old_path":"tests/test_review_cycle_phase_contract.py","path":"tests/test_review_cycle_phase_contract.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"fb039257fd4ebdc446c64bb37925d6bcbd41d179","bytes":268624,"sha256":"c9dde5581a1a892975e689ec3b8a12b1d56856c14ed79f4340c00e651342d424"},"metrics":{"code_lines":5846,"comment_lines":96,"comment_to_code":"96/5846","longest_comment_block":{"end":4193,"lines":11,"start":4183},"parser":"python-tokenize"},"path":"references/review-cycle-phase-contract.py","status":"M"},{"head":{"blob_oid":"282a033583316862af3cd32760b166a187a5482a","bytes":298004,"sha256":"53e77598b46cf08fc05a563047d30112cd56011745c7d9de9eb96a1c2d940442"},"metrics":{"code_lines":5750,"comment_lines":405,"comment_to_code":"405/5750","longest_comment_block":{"end":1723,"lines":20,"start":1704},"parser":"python-tokenize"},"path":"tests/test_lightweight_contract.py","status":"M"},{"head":{"blob_oid":"4d96ce390339ca174a9173a9b87ab2ef20b0d53b","bytes":525256,"sha256":"14fa841b4d32d46d7add976bfd9935da1b74f162c1e61ed408ad16922d2de045"},"metrics":{"code_lines":12291,"comment_lines":62,"comment_to_code":"62/12291","longest_comment_block":{"end":11037,"lines":5,"start":11033},"parser":"python-tokenize"},"path":"tests/test_review_cycle_phase_contract.py","status":"M"}],"head":"20972faa0d56e6078924b366cad120db5b27d221","repository_distribution":{"longest_comment_block":{"count":97,"max":142,"median":"6/1","p90":23},"ratio":{"count":97,"max":"170/161","median":"56/1585","p90":"10/79"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

⚠️ **Selective repair required.** Retain all six cards in the repair set because their common global criterion remains unmet. IV-01 supplies the newly discovered reader defect; it is not six duplicate findings and does not establish an operator or capability block.

Preserve the current package, D-01 authorization and completed behavior/sampling evidence. Repair the reader through the ordinary authorized implementation route, then obtain a complete fresh published block and fresh independent verification. Outcome measurement and terminal success remain downstream of that evidence.

This invocation’s read-only transport ends with the complete report for parent persistence. The parent’s staged-role/lossless validation must run against the exact persisted bytes before committing them. No report-persistence check or commit is claimed here.

## Handoff

- Source: `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md`, `docs/impl-guides/scoped-outcome-repair-impl-report-20260917-1509.md`, previous verification-chain head `none`
- Scope: `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05`, `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06`, `IV-01`
- State: `partial`
- Evidence: verified source commit `20972faa0d56e6078924b366cad120db5b27d221`; six source readers reach their targets; 24 fresh managed mutations match with verified restores and zero final managed resources; `python3 tools/concurrent_test_run.py` exits 1 after the falsifiable-card module timeout; complete fresh coverage floors remain unestablished.
- Next: `/impl-guide docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md medium`

## Author clarification

Author clarification for `docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md`:

1. **IV-01 affects these exact current guide cards**, through their shared unmet global-regression criterion:

   - `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-01`
   - `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-02`
   - `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-03`
   - `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-04`
   - `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-05`
   - `docs/impl-guides/scoped-outcome-repair-guide-20260917-1419.md#IMPL-06`

2. **Corrected Next invocation**, replacing the same-guide `start-impl` command because IV-01 identifies an unplanned defect:

   `/impl-guide docs/impl-guides/scoped-outcome-repair-verify-report-20260917-1556.md medium`

All six partial outcomes, BC/global booleans, finding severity and evidence remain unchanged. All seven findings remain open. Preserve the original Goal doc, First guide and Parent cycle identities; this clarification makes no closure decision.

Signed: independent verifier `01a0af89-cd22-7c70-ad32-ceee1d47d4f9`.

## Transport normalization notes

Host formatting only, except the independent author’s two explicit clarifications retained above. The original native final is preserved verbatim at `/tmp/scoped-outcome-continuation/verify/verifier-final-verbatim.md` and in the durable native archive; SHA-256 `ecd074f915c8f4b690d84b4207d52ff133873c7129682723a40457bf5f4578de`. The independently authored addendum is preserved at `/tmp/scoped-outcome-continuation/verify/verifier-author-addendum.md`; SHA-256 `e4571f453ec882b0f191bf8c48ce5ec48e9d53ee25ea41eeb6301d1fed1ab6b8`.

Normalization removes exact-value punctuation, labels already recorded metadata facts, encodes the unchanged six admission bindings, moves prose outside the admission JSON fence, exposes literal chain/Handoff labels, expands authored all-card/empty sets, and places the original sample table before its inventory. The protected-admission JSON, all 24 canonical probe rows, six partial outcomes, BC/global booleans, finding severity, expected observable, Read how, values at emission and measurement results remain unchanged. The finding was originally reported by the holistic audit; its six-card Source and corrected Next follow the signed author addendum. No host verification, closure, gate pass or report-persistence check is claimed.

The Handoff Scope uses the template's bare `IV-01` finding ID beside the six exact card refs; its finding identity is unchanged.
