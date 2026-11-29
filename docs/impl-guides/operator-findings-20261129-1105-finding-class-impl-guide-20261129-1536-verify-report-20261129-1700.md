# Implementation Verification Report

**Delivery round:** 2 of 5
**Source:** `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md`, `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536-impl-report-20261129-1653.md`, `none`

## Verification moment
- **Date:** 2026-11-29 17:00:00
- **Branch:** detached HEAD in the dedicated clean verifier checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cls-iv` (the toolkit branch `claude/delivery-overhead-cuts-20261013` at the same commit)
- **Commit:** `130f4b9b6b4a6814f0de00d421e59727a6b1626c` — docs: report the 16.12.48 finding class target-IV replan attempt (round 2, IMPL-1 implemented)
- **Impl guide:** docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md
- **Implementation report:** docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536-impl-report-20261129-1653.md
- **Goal doc:** docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-goal.md
- **First guide:** docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114.md
- **Parent cycle:** docs/impl-guides/review-cycle-direct-change-20261129-1114.md
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md#IMPL-1`
- **Source reports:** `docs/audits/operator-findings-20261129-1105-finding-class.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.12.47
- **Reasoning tier applied:** verifier `standard` (required `standard`), start profile `promoted`, `claude-opus-5-5` at `high` through the Workflow `agent()` launch (`model: opus`, `effort: high`; admission reads `verifier_resolved_model` `claude-opus-5-5` and `verifier_resolved_effort` `high`). Final implementing rung from the implementation report: Agent 1 (IMPL-1) `standard/default`, delegated to Codex gpt-6-luna at max under the executor act X-10, with the integrator stage at claude-sonnet-5-5/high
- **Protected admission:** `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=130f4b9b6b4a6814f0de00d421e59727a6b1626c`; `no_history_run_id=a30ec210c042ade5b`; `execution_owner=verifier:0fe1c33559484799d573b691321eb6ed`; `verdict_owner=verdict:0fe1c33559484799d573b691321eb6ed`
- **Round evidence collection:** the launch's own `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts --guide docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md --wave 1 --admitted-head 130f4b9b6b4a6814f0de00d421e59727a6b1626c --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cls-iv-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1 --verification docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md`, exit 0 (`launch-verify/steps.json`), admitted HEAD `130f4b9b6b4a6814f0de00d421e59727a6b1626c`, merged with the wave collection `records.noindex/c30-cls-iv-w1/collect.json` (3 writers in all). The verifier then ran `round_evidence.py admitted-state --root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cls-iv --collected <both collections> --guide docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md --cards IMPL-1 --runtime claude-code --orchestrator-runtime claude-code --native <own record> --execution-owner verifier:0fe1c33559484799d573b691321eb6ed --verdict-owner verdict:0fe1c33559484799d573b691321eb6ed` (exit 0) and `protected_runtime_record.py --runtime claude-code --native <own record> --state <state> --dispatch-calls /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cls-iv-w1/launch-verify/dispatch-calls.json --launch-context /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cls-iv-w1/launch-verify/launch-context.json` (exit 0), and `--validate <record> --root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cls-iv` printed `valid`
- **Routing receipt:**
  - Source: `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md#IV-01`, carried by IMPL-1; first verification of this target-IV replan guide (Previous verification-chain head `none`, its Verification feedback the 1515 head).
  - Route `independent verification`, authority `final`. Capability: Workflow `agent(prompt, {label, phase, model, effort})` with `model: opus` and `effort: high`, resolving to `claude-opus-5-5` at `high`. Rung standard/promoted.
  - Payload: the protected dispatch payload is 35,941 B, SHA-256 `8c1cc7f6d90e4fd4d9970b0efe716d90f7bc36e0b9e18931f62539132490b458`, recomputed with `wc -c` and `shasum -a 256` and equal. The protocol digest `eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9` was recomputed from the resolved toolkit and is equal. The three source-tuple originals were re-hashed at the target (50,466 B, 66,973 B and 85,716 B, digests equal) and read in full after admission.
  - Envelope: task_class `independent verification`; route protected-dispatch-request-v1; authority `final`; reasoning_tier and required_reasoning_tier `standard`; start_profile `promoted`; resolved `claude-opus-5-5`/`high`; workspace_mode dedicated clean checkout, read-only; expected_base = started HEAD = `130f4b9b6b4a6814f0de00d421e59727a6b1626c`; canonical_cwd `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cls-iv`; head_tree = index_tree = `3ea8e9a863050f2f01615d2ad9dae98298c6b11f`; no staged, modified or untracked path; no_history_run_id `a30ec210c042ade5b`; payload binding envelope SHA-256 `1c67c9a3495f0fb23824e1eb5c669c9e3cdbe1a94262832a4ff665f9e1216d08`, instruction `71f63001027f0dbc581abb22e994614b65d07aa118fe5f24d1da76e8918395a1`; writer evidence the three terminal `complete`/`clean` receipts below.
  - Expected base and started HEAD: `130f4b9b6b4a6814f0de00d421e59727a6b1626c`.
  - Workspace: the dedicated clean checkout `verify-target-cls-iv`, read-only for this verifier. Readings ran in `git clone --shared` scratch clones under `launch-verify/verifier/`: `rclone` at `130f4b9b6b4a6814f0de00d421e59727a6b1626c`, `bclone` at the guide base `a0a03ef3c3a87380c96d75dd192541c815b0816e`, and `mclone` (`130f4b9b6b4a6814f0de00d421e59727a6b1626c` with the check reduced to a substring test); drafts and logs stay there.
  - Owners: execution `verifier:0fe1c33559484799d573b691321eb6ed`, verdict `verdict:0fe1c33559484799d573b691321eb6ed`.
  - No fallback and no escalation.
- **Cost vector:** tokens: runtime-only, `unavailable`; spend: `unavailable`. Wall clock (UTC): admission 15:55:50Z; originals read about 15:54Z to 15:56Z; readings, controls and named reader classes about 15:57Z to 15:58Z; gate-reuse 15:57Z; managed probes about 15:59Z; review evidence and draft from about 16:00Z. Coordination: one verifier launch, no sub-agent, one managed-probe owner with one serial batch, no whole-tree gate rerun (both runs reused). Prompt/context bytes: `prompt/context bytes: 239096 B` (the dispatch payload 35,941 B and the three source-tuple originals 203,155 B). No runtime cost receipt is embedded, because the runtime reported no token or spend values for this attempt
- **Managed-probe capacity evidence:** limits `--max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000`; conservative estimate 95,137,792 allocated / 87,838,820 logical bytes (git ls-tree blob sizes rounded to the 4,096 B allocation unit plus directory/.git overhead, no line-ending expansion); observed managed allocated bytes 0 → 94,515,200 (logical 0 → 87,950,088); free bytes 34,358,751,232 → 34,243,379,200; live owners before none, after only this verifier; admitted, no refusal; no capability requested
- **Managed-probe owner closeout:** owner `verifier:0fe1c33559484799d573b691321eb6ed`, `{"clean": true, "lease_absent": true, "path_absent": true, "registration_absent": true, "resource_path_absent": true, "proof_error": null}`; 2 of 2 restorations verified byte-for-byte
- **Source-integrity evidence:** the target checkout `verify-target-cls-iv` was snapshot after admission and before the probes, and again after the probes and the final audit; the two are identical (`diff` exit 0): head=130f4b9b6b4a6814f0de00d421e59727a6b1626c, head_tree=index_tree=3ea8e9a863050f2f01615d2ad9dae98298c6b11f, status_lines=0, tracked_bytes=87837086, untracked_bytes=0, refs=328 (refs_sha 8d67935f4fe6f3c2), local config sha e4d77cade1b63579, global config sha 9fa756e584586155, worktrees=1, `.git` entries 10, `.git/worktrees` 0. Readings ran in scratch clones with `PYTHONPATH` and `VIRTUAL_ENV` unset and the skills-runtime interpreter, then `/usr/local/opt/node@22/bin`, first on `PATH`
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cls-iv --assert-clean --json` exited 0 before and after the probes: managed_path_count 0, managed_registered_count 0, logical_bytes 0, allocated_bytes 0, rows [], duplicate_owners [], registry_path_divergence [], common_directories [], private_object_stores [], violations []

## Protected independent admission

```json
{"admission_started_at":"2026-11-29T15:55:50.813Z","admitted_writer_rows":[{"final_head":"a2085da2bbc22fa654b34e91d2d621b18642a26a","joined_at":"2026-11-29T15:40:19.880825+00:00","owner":"01a227df-2a69-72d2-b0a6-9977fca4178d","terminal_receipt":{"actual_changed_paths":["tests/test_falsifiable_card_contract.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"0e3a95224182a759ee572c74dfe88b38924235a4","final_head":"a2085da2bbc22fa654b34e91d2d621b18642a26a","owner":"01a227df-2a69-72d2-b0a6-9977fca4178d","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"130f4b9b6b4a6814f0de00d421e59727a6b1626c","joined_at":"2026-11-29T15:55:29.169802+00:00","owner":"orchestrator:integration-final-130f4b9b6b4a","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536-impl-report-20261129-1653.md"],"cards":[],"collector_status":"normal","expected_base":"27cc11aab0570ef2af8601870d01e0c59cc15158","final_head":"130f4b9b6b4a6814f0de00d421e59727a6b1626c","owner":"orchestrator:integration-final-130f4b9b6b4a","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"27cc11aab0570ef2af8601870d01e0c59cc15158","joined_at":"2026-11-29T15:40:20.319617+00:00","owner":"orchestrator:integration-w1-27cc11aab057","terminal_receipt":{"actual_changed_paths":["tests/test_falsifiable_card_contract.py"],"cards":[],"collector_status":"normal","expected_base":"0e3a95224182a759ee572c74dfe88b38924235a4","final_head":"27cc11aab0570ef2af8601870d01e0c59cc15158","owner":"orchestrator:integration-w1-27cc11aab057","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["01a227df-2a69-72d2-b0a6-9977fca4178d","orchestrator:integration-final-130f4b9b6b4a","orchestrator:integration-w1-27cc11aab057"],"execution_owner":"verifier:0fe1c33559484799d573b691321eb6ed","expected_base":"130f4b9b6b4a6814f0de00d421e59727a6b1626c","issued_at":"2026-11-29T15:55:50.813Z","no_history_run_id":"a30ec210c042ade5b","verdict_owner":"verdict:0fe1c33559484799d573b691321eb6ed"},"dispatch_payload_binding":{"envelope_sha256":"1c67c9a3495f0fb23824e1eb5c669c9e3cdbe1a94262832a4ff665f9e1216d08","expected_base":"130f4b9b6b4a6814f0de00d421e59727a6b1626c","instruction_sha256":"71f63001027f0dbc581abb22e994614b65d07aa118fe5f24d1da76e8918395a1","native_message":"opaque","payload_bytes":35941,"payload_encoding":"plaintext-utf8","payload_sha256":"8c1cc7f6d90e4fd4d9970b0efe716d90f7bc36e0b9e18931f62539132490b458","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":50466,"path":"docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md","sha256":"ad2082bc95c3d99c47b28ecde559ccb16908e07f1fc1281290b3f6c39fe6bed2"},{"bytes":66973,"path":"docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536-impl-report-20261129-1653.md","sha256":"790849214135fe599782151a1de00e248f122289d0a63d7765490947f53d0e73"},{"bytes":85716,"path":"docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md","sha256":"b0ecf6da47ab4cac04b180b0061d17d06979621168ce6ad2b249fbbaad66763c"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 6119/6119; reused from `27cc11aab0570ef2af8601870d01e0c59cc15158` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cls-iv-w1/launch-verify/gate-environment.json` SHA-256 `7ac3779bce801ebd2c017613f564e82bbf8079e47a1292378309dce50ba6c828` per gate-reuse. `round_evidence.py gate-reuse --root <the target checkout> --measured 27cc11aab0570ef2af8601870d01e0c59cc15158 --implementation-report <the implementation report> --gate "full regression" --command "python3 tools/concurrent_test_run.py" --environment <that file>` printed `"reusable":true`, schema `full-gate-reuse-v3`, `changed_gate_inputs` empty and the implementation report receipted by its commit's `Gate-Receipt` trailer, identity mismatches empty. The reused run reads `Ran 6119 tests in 217.4s across 124 modules (0 failed)`, log 11,805 B SHA-256 `001a327107eb6fb1ec550c8ce1e48867e1c1a945e37f97553e7d09342d62cd79`. Depth `full` |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cls-iv-w1/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `27cc11aab0570ef2af8601870d01e0c59cc15158` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cls-iv-w1/launch-verify/gate-environment.json` SHA-256 `7ac3779bce801ebd2c017613f564e82bbf8079e47a1292378309dce50ba6c828` per gate-reuse (`"reusable":true`, `full-gate-reuse-v3`, no changed gate input, no identity mismatch); `QUALITY GATES OK`, log 8,165 B SHA-256 `fe3a1fb0d6b18e973c97a833c51d5871c54a980d9ba2636e9692e382a05ac3de`. This verifier also re-ran `finding_guard.py check --root . --base HEAD` at `130f4b9b6b4a6814f0de00d421e59727a6b1626c` (`finding guard: ok (1896 findings, 1710 cards, 61 open)`) and `skill_payload_budget.py` (status zero) |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `130f4b9b6b4a6814f0de00d421e59727a6b1626c`; it emits no new target IV |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 13 |
| DoD points met | 13 (100%) |
| Tests required | 2 (the card's Unit and Integration scenarios) |
| Tests existing | 2 (100%) |
| Tests passing | 6119 / 6119 (whole tree, reused run at `27cc11aab0570ef2af8601870d01e0c59cc15158`) |
| Falsifiability samples recorded | 1 of 1 walked cards |
| Branch coverage (changed files) | N/A (the one changed file is a test module with no source floor; every published floor met in the reused quality-gate run) |
| Mutation score (changed files) | N/A (no mutation tool configured); 2 of 2 sampled mutations reddened their predicted test |
| New findings (holistic audit) | 0 |

## Completion score: 100%

(1 * 1.0 + 0 * 0.5) / (1 - 0) * 100 = 100%.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md#IMPL-1` | verified | `27cc11aab0570ef2af8601870d01e0c59cc15158` (IMPL-1, executor commit `a2085da2` on one tree), at `130f4b9b6b4a6814f0de00d421e59727a6b1626c`. IV-01's cell prints `FAILED (failures=1)`, `exit=1` where the guide base `a0a03ef3` prints `Ran 1 test`, `OK`, `exit=0`; its `#### 2h.` control prints `exit=1` at both. Lead L1 prints `{'renamed': 1, 'deepened': 1, 'before_2f': 1, 'duplicated': 1}` (base all `0`), control every key `unapplied` at both. The class passes unmodified and fails `AssertionError: 0 != 1` with the check reduced to a substring test. Module 225 tests `OK (skipped=6)`; named readers `Ran 121 tests`, `OK`; whole tree 6119/6119 and quality gates 11/11 reused; two of two sampled mutations reddened |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536-impl-report-20261129-1653.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536-verify-report-20261129-1700.md`
- Attempted set: `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md#IMPL-1`
- Re-measured set: `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md#IMPL-1`

---

## Probe results

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-cls-iv --ref 130f4b9b6b4a6814f0de00d421e59727a6b1626c --owner verifier:0fe1c33559484799d573b691321eb6ed --spec .plumbrule/verifier-specs/cls-iv-falsifiability.json --generated-specs /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-cls-iv-w1/launch-verify/verifier/probes/generated.json --max-live-owners 2 --max-managed-bytes 1000000000 --min-free-bytes 100000000 --json`

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `V-01` | `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md#IMPL-1` | `impl-verify/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IlxuIyMjIyMgMmcuIEZpbmRpbmcgY2xhc3NcbiIsIm9sZCI6IlxuIyMjIyAyZy4gRmluZGluZyBjbGFzc1xuIiwidGFyZ2V0IjoiaW1wbC12ZXJpZnkvU0tJTEwubWQifQ` | `batch-1 --spec .plumbrule/verifier-specs/cls-iv-falsifiability.json` | match | `test_conditional_reference_and_reader_locations_are_pinned` |
| `V-02` | `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md#IMPL-1` | `tests/test_falsifiable_card_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICBpZiBcIiMjIyMgMmcuIEZpbmRpbmcgY2xhc3NcIiBpbiBsaW5lXG4iLCJvbGQiOiIgICAgICAgICAgICAgICAgaWYgbGluZSA9PSBcIiMjIyMgMmcuIEZpbmRpbmcgY2xhc3NcIlxuIiwidGFyZ2V0IjoidGVzdHMvdGVzdF9mYWxzaWZpYWJsZV9jYXJkX2NvbnRyYWN0LnB5In0` | `batch-1 --spec .plumbrule/verifier-specs/cls-iv-falsifiability.json` | match | `test_conditional_reference_and_reader_locations_are_pinned` |

`batch-1` measured every `Probe` singly (no `evidence_plan`): 2 groups, 2 measured and 0 inherited baselines, 2 mutation actions, 4 command actions, 2 restorations verified, no fail-stop. The command is `python3 -m unittest tests.test_falsifiable_card_contract.FindingClassDocumentationTests` (1 test at baseline).

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md#IMPL-1` | 3 | 2 — `S = ceil(sqrt(3)) = 2`, singleton probes `V-01`, `V-02`. Ordered identities: `FindingClassDocumentationTests.test_conditional_reference_and_reader_locations_are_pinned` #1 `assertEqual(1, len(finding_class_heading_positions(verify)))`, #2 `assertNotEqual(renamed_verify, verify)`, #3 `assertEqual(0, len(finding_class_heading_positions(renamed_verify)))`. Sampled: #1 (`V-01`) and #3 (`V-02`) | `V-01` `impl-verify/SKILL.md` `#### 2g. Finding class` → `##### 2g. Finding class` (a heading the old substring pin accepted); `V-02` `tests/test_falsifiable_card_contract.py` `if line == "#### 2g. Finding class"` → `if "#### 2g. Finding class" in line` (the check reduced to a substring test) | `V-01` `test_conditional_reference_and_reader_locations_are_pinned`; `V-02` `test_conditional_reference_and_reader_locations_are_pinned` | byte-identical (2 of 2 restorations verified) |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md#IV-01` | From the toolkit root, in a fresh disposable clone the command creates: `d=$(mktemp -d) && git clone -q --shared . "$d/r" && cd "$d/r" && python3 -c "import pathlib;p=pathlib.Path('impl-verify/SKILL.md');t=p.read_text(encoding='utf-8');p.write_text(t.replace(chr(10)+'#### 2g. Finding class'+chr(10),chr(10)+'#### 2g. Finding classes'+chr(10),1),encoding='utf-8')" && python3 -m unittest tests.test_falsifiable_card_contract.FindingClassDocumentationTests; echo "exit=$?"` | `exit=1` on stdout; stderr `AssertionError: 1 != 0`, `Ran 1 test`, `FAILED (failures=1)` (the renamed heading is detected) | `130f4b9b6b4a6814f0de00d421e59727a6b1626c` |

---

## Per-card verification

### IMPL-1 — FindingClassDocumentationTests pins the 2g heading as one whole line between 2f and Step 3, with its own negative control ✅

**Status:** Implemented as the card states: the substring `assertIn` is replaced by a nested whole-line check, `finding_class_heading_positions`, applied to the live `impl-verify/SKILL.md` text (`assertEqual(1, …)`) and to an in-memory copy whose heading reads `#### 2g. Finding classes` (`assertNotEqual` on the copy, then `assertEqual(0, …)`); every other assertion, the class name and both decorators are unchanged.

**DoD checklist:**
- [x] IV-01's reading prints `exit=1` (stderr `FAILED (failures=1)`) at `130f4b9b6b4a6814f0de00d421e59727a6b1626c`, the result tree, and `Ran 1 test`, `OK`, `exit=0` at the guide base `a0a03ef3`; its control with `#### 2h. Finding class` prints `exit=1` at both — `rclone`/`bclone` logs `iv01*`.
- [x] `python3 -m unittest tests.test_falsifiable_card_contract.FindingClassDocumentationTests` prints `Ran 1 test`, `OK` on the unmodified tree at `130f4b9b6b4a6814f0de00d421e59727a6b1626c` (and at the base).
- [x] Lead L1 (its extracted command byte-identical to the planner's `plan/leads/L1.cmd`, SHA-256 `1bf724cf…a15`) prints exactly `{'renamed': 1, 'deepened': 1, 'before_2f': 1, 'duplicated': 1}` at `130f4b9b6b4a6814f0de00d421e59727a6b1626c` and `{'renamed': 0, 'deepened': 0, 'before_2f': 0, 'duplicated': 0}` at the base; its control `plan/leads/L1-neg.cmd` prints every key `unapplied` at both.
- [x] The test's own negative control is live: in `mclone`, `if line == "#### 2g. Finding class"` → `if "#### 2g. Finding class" in line`, `impl-verify/SKILL.md` unchanged, the class fails `AssertionError: 0 != 1`; managed probe `V-02` measured the same reddening.
- [x] The method keeps the `## Expected effects` sentence, the worker Step 2 citation, the Step 2 citation of `references/finding-class.md`, the 48,000 B bound and the five `CLAUDE.md` names (`tests/test_falsifiable_card_contract.py:7577-7637`); `git diff --stat a0a03ef3 130f4b9b6b4a6814f0de00d421e59727a6b1626c -- impl-verify/SKILL.md` prints nothing.
- [x] `python3 -m unittest tests.test_falsifiable_card_contract` prints `Ran 225 tests`, `OK (skipped=6)`; `def test_` count 225 at the base and at `130f4b9b6b4a6814f0de00d421e59727a6b1626c`, so none removed.
- [x] `ruff format --check` prints `1 file already formatted` and `ruff check` `All checks passed!` for the module, each exit 0.
- [x] `context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and the `CLAUDE.md` context one-liner prints `[]` for the module.
- [x] The named whole-tree readers pass by class at `130f4b9b6b4a6814f0de00d421e59727a6b1626c`: `TimingLogTests`, `FindingClassDocumentationTests`, `LifecycleGlobSelectorSweepTests`, `MisdeclaredCorpusSweepTests`, `CycleStateHookTests`, `LifecycleFixtureRoleTests`, `ProseAssertionSubjectTests`, `InProcessCommandLineTests`, `NodeTestInventoryTests`, `ReceiptRoleCensusTests`, `VersionConsistencyTests` — together `Ran 121 tests`, `OK`, with node@22 first on `PATH`.
- [x] The corpus sweep `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record` passes inside that run.
- [x] Existing tests pass: reused whole-tree run 6119/6119 at `27cc11aab0570ef2af8601870d01e0c59cc15158`.
- [x] New tests cover the change: the method's three new assertions pin the live heading and refuse the renamed copy.
- [x] The local gate block passes: reused quality-gate run 11/11 at `27cc11aab0570ef2af8601870d01e0c59cc15158`.

**Tests:**
- Unit: ✅ the check returns one position for the live text and none for the renamed copy; with the check reduced to a substring test the copy passes the check and the test fails on its negative control (`V-02`, `mclone`).
- Integration: ✅ in disposable clones the class exits 1 for IV-01's rename and for each of L1's three other mutations, and 0 for the unmodified file (IV-01 cell, lead L1); `V-01` (heading deepened) reddens the method under the managed route.
- E2E: N/A (not required by card).

**Edge cases:**
- ✅ A heading renamed to a longer title is refused: L1 `renamed` `1`, IV-01 `exit=1`.
- ✅ A deepened heading `##### 2g. Finding class` is refused: `deepened` `1`, `V-01` match.
- ✅ The 2g block moved before `#### 2f.` is refused: `before_2f` `1`.
- ✅ A second `#### 2g. Finding class` line is refused: `duplicated` `1`.
- ✅ A heading after `### Step 3` is refused: the order condition `convention < heading < step_three` fails, and the pre-existing `step_two` slice already excluded it.
- ✅ The unmodified heading passes: the class prints `OK` at `130f4b9b6b4a6814f0de00d421e59727a6b1626c`.

**Architecture:** ✅ One nested function inside the one test method, in the card's one Scope file; no module, fixture or helper outside the method.

**Convention fit:** ✅ — `finding_class_heading_positions` names its role; `` `grep -n 'def section_outside_fences\|def fenced_line_indices' tests/test_falsifiable_card_contract.py` `` → hit (lines 200 and 233), optional per the card's Reuse line since the skill file carries one `#### 2f. `, one `### Step 3` and one heading line, none inside a fence; the three literals are the test's own expected values.

**Notes:** The delivered check is file-wide (implementation report Warning 2): it also refuses a second `#### 2f. ` or `### Step 3` line anywhere in the file. That equals the card's "the one line that starts `#### 2f. `" wording and is no narrowing of IV-01; it is not fence-aware, which the card's Reuse line leaves optional.

**Finding class (2g):** `IV-01` declares `Class: singular`, so no `Class:` sweep is re-run and this report owes no `## Class negative controls` row.

---

## Holistic audit

### Consistency across cards — ✅
One card. The new check copies OP-03's newline-bounded location of the heading, so the test and the source reading now agree on the heading shape; the in-test control renames the heading exactly as IV-01's Read how and the 1515 verifier's `V-12` did. No duplication of an existing helper: the module's fence-aware helpers slice sections, and none counts whole lines between two markers.

### Regressions — ✅
The reused integrated whole-tree run at `27cc11aab0570ef2af8601870d01e0c59cc15158` reads `Ran 6119 tests in 217.4s across 124 modules (0 failed)` and the quality-gate block `QUALITY GATES OK` (11/11); `gate-reuse` v3 admitted both against `130f4b9b6b4a6814f0de00d421e59727a6b1626c` with no changed gate input and no identity mismatch. The implementation report's Warning 1 (the gate ran under Node 26.13.1, not node@22) changes no verdict: `git diff --name-only a152ee26 130f4b9b6b4a6814f0de00d421e59727a6b1626c` names only this test module and lifecycle documents, the 1515 verifier's own run at `a152ee26` under node 22.23.5 read 6119/6119, and this verifier's named reader run, which includes `NodeTestInventoryTests`, passed with node@22 first on `PATH`. The previous head verified the first guide's IMPL-1..IMPL-3; no file in their declared scope changed in `a152ee26..130f4b9b6b4a6814f0de00d421e59727a6b1626c` except this card's test module, whose other assertions are unchanged, so no downgrade and no regression IV is owed.

### Missed aspects — ✅
IV-01's Recommendation (a whole-line pin, exactly one heading line between `#### 2f.` and `### Step 3`, a renamed heading reddens) is met in full. The guide's two deviations hold: the in-test negative control is present and live (`V-02`), and lead L1 reads the three further shapes. The 1515 head's suggested `CLAUDE.md` convention note stays unapplied, as the guide's out-of-scope list states. The unconfirmed `rejected` proposal for IV-01 remains Mateusz's; this verification closes IV-01 by card.

### Implementation cleanliness — ✅
No debug output, commented code or TODO in the added lines; ruff format and check pass; `version.txt`, `CHANGELOG.md`, `CLAUDE.md` and every lifecycle artifact other than the implementation report are unchanged in `0e3a9522..130f4b9b6b4a6814f0de00d421e59727a6b1626c`, as owed to the release step.

### Quality metrics — ✅
The one changed file is a test module with no coverage floor; every published floor was met in the reused quality-gate run (finding_guard 94%, tools/* 88%, scratch_workspace 88%, review-cycle-phase-contract 89%, learning_report_guard 98%). No mutation tool is configured; both sampled managed mutations reddened their predicted test.

### Security & performance of new code — ✅
Test-only change; the check reads one tracked file line by line, linear in its lines, with no input, subprocess or retry.

---

## Findings (sorted by severity)

No earlier target IV is left open: `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md#IV-01` is this guide's one source and closes by IMPL-1's verification above, so nothing is carried. This verification emits no new finding.

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep: pre-existing rationale for two measured lifecycle glob selector defects; IMPL-1 does not touch these lines","judgment":"legitimate-why","lines":19,"path":"tests/test_falsifiable_card_contract.py","start":5631}],"judgments":[{"decision":"pass","evidence":"Before reading the diff the verifier read IV-01 in the 1515 head: the requirement is a whole-line pin so a renamed heading reddens, located the way OP-03 locates it (one line between 2f and Step 3). At the guide base a0a03ef3 the IV-01 cell prints `Ran 1 test`, `OK`, `exit=0`; at 130f4b9b it prints `FAILED (failures=1)`, `exit=1`. The delivered nested function reuses the already-loaded `verify` text and the guide's two bounds. Its one stricter reading (the 2f and Step 3 marker lines and the heading must each be unique in the whole file) equals the guide's 'the one line' wording on today's file, where each occurs once.","rule":"Think Before Coding","subject":"tests/test_falsifiable_card_contract.py FindingClassDocumentationTests.test_conditional_reference_and_reader_locations_are_pinned"},{"decision":"pass","evidence":"`git diff --numstat 0e3a9522 27cc11aa` prints `37 1 tests/test_falsifiable_card_contract.py`: one nested function local to the test method plus three assertions (assertEqual 1, assertNotEqual, assertEqual 0) replace one assertIn. No module, fixture, helper outside the method, option or new test method is added (225 `def test_` lines at the guide base and at 130f4b9b), and the same function judges both the live text and the renamed in-memory copy.","rule":"Simplicity First","subject":"tests/test_falsifiable_card_contract.py nested finding_class_heading_positions and its three assertions"},{"decision":"pass","evidence":"`git diff --name-only 0e3a9522 27cc11aa` prints only tests/test_falsifiable_card_contract.py, the card's whole Scope; 27cc11aa..130f4b9b adds only the implementation report. `git diff --stat a0a03ef3 130f4b9b -- impl-verify/SKILL.md references tools CLAUDE.md version.txt CHANGELOG.md tests/fixtures` prints nothing. The hunk replaces only the substring assertIn; the other assertions, the class name, `@gate_scope(WHOLE_TREE_SCOPE)` and `@assertion_subject(PROSE_CONTRACT_SUBJECT)` are unchanged context.","rule":"Surgical Changes","subject":"the changed-path set of 0e3a9522..130f4b9b against Agent 1's one owned path"},{"decision":"pass","evidence":"In shared scratch clones under the skills-runtime interpreter: the IV-01 cell prints `exit=1` at 130f4b9b and `exit=0` at a0a03ef3; its `#### 2h.` control prints `exit=1` at both. Lead L1 prints {'renamed': 1, 'deepened': 1, 'before_2f': 1, 'duplicated': 1} at 130f4b9b and all 0 at a0a03ef3; its control prints every key `unapplied` at both. With `line ==` reduced to `in line` the class fails `AssertionError: 0 != 1`. Managed probes V-01 (heading deepened) and V-02 (substring-reduced check) each reddened the one predicted test, restorations verified.","rule":"Goal-Driven Execution","subject":"tests/test_falsifiable_card_contract.py negative control, IV-01's reading and lead L1 at 130f4b9b"}],"measurement":{"base":"0e3a95224182a759ee572c74dfe88b38924235a4","changed_paths":[{"base":null,"head":{"blob_oid":"f57aaeb9f2f7a93376a5e18162f44de4f57673a1","bytes":66973,"sha256":"790849214135fe599782151a1de00e248f122289d0a63d7765490947f53d0e73"},"old_path":null,"path":"docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536-impl-report-20261129-1653.md","status":"A"},{"base":{"blob_oid":"285a6d40e02f286066f32f6090ad0b706d266af0","bytes":340295,"sha256":"8bc0f6f05b0ad8aa4dcd3c98e4359fb1cd3f0e217c4a770679289742bba46cba"},"head":{"blob_oid":"664ee6d32845f926f9def77ce706c790a77808c1","bytes":341594,"sha256":"677285c2958e0f8ca914d03787822b6ae0054bce26c907faaabf6f24884c7754"},"old_path":"tests/test_falsifiable_card_contract.py","path":"tests/test_falsifiable_card_contract.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"664ee6d32845f926f9def77ce706c790a77808c1","bytes":341594,"sha256":"677285c2958e0f8ca914d03787822b6ae0054bce26c907faaabf6f24884c7754"},"metrics":{"code_lines":7042,"comment_lines":334,"comment_to_code":"334/7042","longest_comment_block":{"end":5649,"lines":19,"start":5631},"parser":"python-tokenize"},"path":"tests/test_falsifiable_card_contract.py","status":"M"}],"head":"130f4b9b6b4a6814f0de00d421e59727a6b1626c","repository_distribution":{"longest_comment_block":{"count":201,"max":142,"median":"3/1","p90":14},"ratio":{"count":201,"max":"170/161","median":"19/1426","p90":"73/959"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

**Probe results:** 2 of 2 managed mutations matched (`V-01`, `V-02`).

**Card outcomes:** `verified`: IMPL-1. Cumulative closure covers every target card of this guide.

**Formally open refs:** none of this lineage; `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md#IV-01` closes by IMPL-1's verification and its effect reading prints its target (`exit=1`) at `130f4b9b6b4a6814f0de00d421e59727a6b1626c`. `docs/audits/operator-findings-20261129-1105-finding-class.md` `OP-01` to `OP-03` were closed by the first guide's verification and await the cycle's closing outcome.

- ✅ **Implementation complete** — cumulative closure covers every target card, no target IV is open, and all global checks are green.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md`, `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536-impl-report-20261129-1653.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md#IMPL-1`
- State: `verified`
- Evidence: `130f4b9b6b4a6814f0de00d421e59727a6b1626c` and `python3 -m unittest tests.test_falsifiable_card_contract.FindingClassDocumentationTests` (OK unmodified; `exit=1` under IV-01's rename), with the whole tree `Ran 6119 tests in 217.4s across 124 modules (0 failed)` reused from `27cc11aab0570ef2af8601870d01e0c59cc15158`
- Next: `none`
