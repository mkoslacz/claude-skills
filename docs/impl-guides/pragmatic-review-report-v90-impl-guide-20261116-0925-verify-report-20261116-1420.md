# Implementation Verification Report

**Delivery round:** 1 of 5
**Source:** `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md`, `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925-impl-report-20261116-1400.md`, `none`

## Verification moment
- **Date:** 2026-11-16 14:20:00
- **Branch:** detached HEAD in the dedicated clean verifier checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/verify-target-v90` (the toolkit branch `claude/delivery-overhead-cuts-20261013` at the same commit)
- **Commit:** `1f5c6632cd6d6671144fb88364e49b5494d88f19` — docs: report the 16.12.16 package implementation attempt 1 (v90; 1 card implemented)
- **Impl guide:** docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md
- **Implementation report:** docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925-impl-report-20261116-1400.md
- **Goal doc:** docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925-goal.md
- **First guide:** docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md
- **Parent cycle:** docs/impl-guides/review-cycle-delivery-20261116-0925.md
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md#IMPL-1`
- **Source reports:** `docs/audits/pragmatic-review-report-v90.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.12.15
- **Reasoning tier applied:** verifier `standard` (required `standard`), start profile `promoted`, `claude-opus-5-5` at `high` through the Workflow `agent()` launch; final implementing rung from the implementation report: Agent 1 (IMPL-1) `standard/default`, delegated Codex gpt-6-luna at max under the executor act X-10
- **Protected admission:** `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=1f5c6632cd6d6671144fb88364e49b5494d88f19`; `no_history_run_id=a14325bc9fdd67c63`; `execution_owner=verifier:b245c1aa042004c73f62ee46d16e5e85`; `verdict_owner=verdict:b245c1aa042004c73f62ee46d16e5e85`
- **Round evidence collection:** the launch's own `/usr/local/opt/python@3.14/bin/python3.14 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts --guide docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md --wave 1 --admitted-head 1f5c6632cd6d6671144fb88364e49b5494d88f19 --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/records.noindex/c29-v90-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1` exit 0 (launch envelope `collection_commands`; `admitted_state_probe` exit 0) at admitted HEAD `1f5c6632cd6d6671144fb88364e49b5494d88f19`, beside the round's `…/c29-v90-w1/collect.json`; then this verifier's `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/round_evidence.py admitted-state --root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/verify-target-v90 --guide docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md --cards IMPL-1 --collected …/c29-v90-w1/collect.json --collected …/c29-v90-w1/launch-verify/collect-final.json --runtime claude-code --orchestrator-runtime claude-code --native <this verifier's agent-a14325bc9fdd67c63.jsonl> --execution-owner verifier:b245c1aa042004c73f62ee46d16e5e85 --verdict-owner verdict:b245c1aa042004c73f62ee46d16e5e85 --output …/launch-verify/verifier/state.json` exit 0 (three admitted writers), `protected_runtime_record.py --runtime claude-code --native <same record> --state <that state.json> --dispatch-calls …/launch-verify/dispatch-calls.json --launch-context …/launch-verify/launch-context.json` exit 0, and `protected_runtime_record.py --validate <that record> --root <the verifier checkout>` printed `valid`
- **Routing receipt:** source `docs/audits/pragmatic-review-report-v90.md#CR-01` (the Goal's one root); open set: the one target card of this guide, first pass of this guide; route `independent verification`, authority `final`, Workflow `agent(prompt, {label, phase, model, effort})` resolving to `claude-opus-5-5` at `high`; capability: protected payload (35,292 B, SHA-256 `25725fd1bf6f`) bound by `…/launch-verify/binding.json`, prompt byte count and digest re-measured before reading; worker protocol digest `4a34015a9898` recomputed; the three source-tuple byte counts and digests re-measured and each original read in full; expected base `1f5c6632cd6d6671144fb88364e49b5494d88f19`; started HEAD `1f5c6632cd6d6671144fb88364e49b5494d88f19`; workspace: dedicated clean checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/verify-target-v90`, read-only; readings in shared clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/records.noindex/c29-v90-w1/launch-verify/verifier`: `rd` (at `1f5c6632`, the five required readings, the class run and the context-budget checks), `base` (at the wave base `aedf4500`, negative and prototype controls, restored) and `pilot` (at `1f5c6632`, mutation pilots, restored after each); execution owner `verifier:b245c1aa042004c73f62ee46d16e5e85`, verdict owner `verdict:b245c1aa042004c73f62ee46d16e5e85`; fallback none; escalation none
- **Cost vector:** tokens: runtime-only, `unavailable`; spend: `unavailable`; wall clock (UTC): admission 13:04:13Z; gate-reuse admitted both gates at about 13:06Z, so no whole-tree gate ran; the cell and leads 1, 2 and 4 13:07:18Z to 13:07:32Z; lead 3 175 s, ending about 13:10:30Z; negative control and the class run (Ran 18 tests in 53.9 s) about 13:11Z; mutation pilots about 13:12Z; run-probes 1 invocation, 1 spec, 3 probes, 102.5 s from 13:13:04Z; the full-SHA and prototype controls about 13:15Z; draft and preflight after them; coordination: 0 whole-tree runs, 0 quality-block runs, 1 run-probes invocation under one owner, 0 fan-out agents, 0 gate retries; prompt/context bytes: payload 35,292 B plus the three originals 160,705 B read in full
- **Managed-probe capacity evidence:** limits max_live_owners 1, max_managed_bytes 500,000,000, min_free_bytes 1,000,000,000; conservative estimate 88,129,536 allocated bytes (81,434,102 logical; git ls-tree blob sizes rounded to 4096 plus directory/.git overhead, no LFS bytes, no neutralized filters); free bytes before/after 8,203,997,184/8,205,373,440; managed allocated bytes 0 before and 87,511,040 after allocation; live owners before none, during only `verifier:b245c1aa042004c73f62ee46d16e5e85`; no capability requested; no refusal; 1 of 1 spec ran, 3 of 3 probes started, 3 `match`, 3 restorations verified
- **Managed-probe owner closeout:** `verifier:b245c1aa042004c73f62ee46d16e5e85`: clean true, lease_absent true, path_absent true, registration_absent true, resource_path_absent true, proof_error null
- **Source-integrity evidence:** before the readings, before the probes and after the probes in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/verify-target-v90`, identical (`diff` exit 0): status=0, tracked_bytes=81430665, untracked=0, index_tree=7b7eb05931f449bba90e88c091e94ce998cc020e, head=1f5c6632cd6d6671144fb88364e49b5494d88f19, config_sha=e4d77cade1b63579, refs_sha=b6fa01000b65dca0, worktrees=1, admin_sha=d0c0cccd08eb39df; `admin_sha` is the SHA-256 over the Git administration files outside objects, logs and the index, `config_sha` over `git config --local --list`, `refs_sha` over every ref and its object. No consumer repository was read or written
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/verify-target-v90 --assert-clean --json` exit 0: managed_path_count 0, managed_registered_count 0, logical_bytes 0, allocated_bytes 0, duplicate_owners [], common_directories [], private_object_stores [], violations []

## Protected independent admission

```json
{"admission_started_at":"2026-11-16T13:04:13.706Z","admitted_writer_rows":[{"final_head":"5b4f8cc3e607ef1d6f83079e45b2288966a76c5e","joined_at":"2026-11-16T11:21:58.674374+00:00","owner":"01a1e3f7-e955-7ab1-b425-b63b9dcf306d","terminal_receipt":{"actual_changed_paths":["docs/pipeline-notes.md","tests/test_launch_outcome_routes.py","tools/wave_driver.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"aedf4500bab8dd28a9e322337e07ca67a9153e6c","final_head":"5b4f8cc3e607ef1d6f83079e45b2288966a76c5e","owner":"01a1e3f7-e955-7ab1-b425-b63b9dcf306d","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"1f5c6632cd6d6671144fb88364e49b5494d88f19","joined_at":"2026-11-16T13:03:26.671254+00:00","owner":"orchestrator:integration-final-1f5c6632cd6d","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925-impl-report-20261116-1400.md"],"cards":[],"collector_status":"normal","expected_base":"9b1476c1667454dcc75e4f0f5122fac4a3f70c6a","final_head":"1f5c6632cd6d6671144fb88364e49b5494d88f19","owner":"orchestrator:integration-final-1f5c6632cd6d","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"9b1476c1667454dcc75e4f0f5122fac4a3f70c6a","joined_at":"2026-11-16T11:22:00.675865+00:00","owner":"orchestrator:integration-w1-9b1476c16674","terminal_receipt":{"actual_changed_paths":["docs/pipeline-notes.md","tests/test_launch_outcome_routes.py","tools/wave_driver.py"],"cards":[],"collector_status":"normal","expected_base":"aedf4500bab8dd28a9e322337e07ca67a9153e6c","final_head":"9b1476c1667454dcc75e4f0f5122fac4a3f70c6a","owner":"orchestrator:integration-w1-9b1476c16674","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["01a1e3f7-e955-7ab1-b425-b63b9dcf306d","orchestrator:integration-final-1f5c6632cd6d","orchestrator:integration-w1-9b1476c16674"],"execution_owner":"verifier:b245c1aa042004c73f62ee46d16e5e85","expected_base":"1f5c6632cd6d6671144fb88364e49b5494d88f19","issued_at":"2026-11-16T13:04:13.706Z","no_history_run_id":"a14325bc9fdd67c63","verdict_owner":"verdict:b245c1aa042004c73f62ee46d16e5e85"},"dispatch_payload_binding":{"envelope_sha256":"1d66efa990348a58ea2c02f0abe01a0d81df49a9b4504249d7a4d3fe1f46e4b6","expected_base":"1f5c6632cd6d6671144fb88364e49b5494d88f19","instruction_sha256":"8e994811ca097abb82372417ea0924c1d03de581dfd0f047da0390d1eee130fd","native_message":"opaque","payload_bytes":35292,"payload_encoding":"plaintext-utf8","payload_sha256":"25725fd1bf6f608620ba1f7b8c2c3ece4082251003585061cc4649d98002a563","protocol_sha256":"4a34015a9898c71a2edcefb117141fbd99af535db8b065974a6a992a578a8e59","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":64265,"path":"docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md","sha256":"eb8f51395364b2663f51f6effffcf4e122a6dd8e6c8840e55acbfe13a019958b"},{"bytes":76157,"path":"docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925-impl-report-20261116-1400.md","sha256":"88aff7b77f3c8ac4072612f8fe9a581d046038ac24740b3f7e379fd2d3b1aba8"},{"bytes":20283,"path":"docs/audits/pragmatic-review-report-v90.md","sha256":"2ac1ba2e621caccb1ca79affab02290594c4d8751045c5ed3885b77321627d4f"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 6026/6026; reused from `9b1476c1667454dcc75e4f0f5122fac4a3f70c6a` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/records.noindex/c29-v90-w1/launch-verify/gate-environment.json` SHA-256 `609a9e3c48f24ac5241eb521fde3119c885059afb5f15e1e1a58890b3b0ffec1` per gate-reuse (`full-gate-reuse-v3`, reusable true, no changed gate input, identity mismatches []; the one changed path, the implementation report, is receipted); the reused close-round log `…/c29-v90-w1/close-round/full-gate.log`, 11,842 B, SHA-256 `174f441038f00930ba3efbb8d1c4511549ccab95bbe47e8d855cb811836fda01`, re-hashed by this verifier, ends `Ran 6026 tests in 4010.6s across 124 modules (0 failed)` with an empty failing-records block |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/records.noindex/c29-v90-w1/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `9b1476c1667454dcc75e4f0f5122fac4a3f70c6a` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/records.noindex/c29-v90-w1/launch-verify/gate-environment.json` SHA-256 `609a9e3c48f24ac5241eb521fde3119c885059afb5f15e1e1a58890b3b0ffec1` per gate-reuse (`full-gate-reuse-v3`, reusable true, identity mismatches []); the reused log `…/c29-v90-w1/close-round/quality-gate.log`, 7,757 B, SHA-256 `11881687fb0425d8e68cc3c94271eae81123865b0cf2bb2e309841d7e9bf4861`, re-hashed by this verifier, 11 `EXIT=0` stages, ends `QUALITY GATES OK` |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `1f5c6632cd6d6671144fb88364e49b5494d88f19` |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 12 |
| DoD points met | 12 (100%) |
| Tests required | 1 |
| Tests existing | 1 (100%) |
| Tests passing | 1 / 1 |
| Falsifiability samples recorded | 1 of 1 walked cards |
| Branch coverage (changed files) | tools/wave_driver.py 88% (combined Cover in the reused quality gates) |
| Mutation score (changed files) | N/A — no mutation tool configured; 3 of 3 sampled run-probes mutations reddened their predicted test |
| New findings (holistic audit) | 0 |

## Completion score: 100%

Calculate: (1 * 1.0 + 0 * 0.5) / (1 - 0) * 100 = 100

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md#IMPL-1` | verified | `5b4f8cc3` integrated at `9b1476c1`; at `1f5c6632` the v90 CR-01 cell Ran 1 test OK, lead 1 Ran 4 tests OK, lead 2 Ran 1 test OK, lead 3 printed the five planned lines with exit 0 in 175 s, lead 4 printed `1` (`0` at the wave base); the new test errors in all four cases over the wave base's `tools/wave_driver.py` and fails exactly `[abbreviated]` over the prototype's; probes V-01 to V-03 match |

## Verification chain

- Report under test: `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925-impl-report-20261116-1400.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925-verify-report-20261116-1420.md`
- Attempted set: `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md#IMPL-1`
- Re-measured set: `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md#IMPL-1`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `V-01` | `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBpZiBvYnNlcnZhdGlvbiBpcyBOb25lOlxuICAgICAgICByZXR1cm5cbiAgICAgICAgcmFpc2UgV2F2ZURyaXZlckVycm9yKFxuIiwib2xkIjoiICAgIGlmIG9ic2VydmF0aW9uIGlzIE5vbmU6XG4gICAgICAgIHJhaXNlIFdhdmVEcml2ZXJFcnJvcihcbiIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/verify-target-v90 --ref 1f5c6632cd6d6671144fb88364e49b5494d88f19 --owner verifier:b245c1aa042004c73f62ee46d16e5e85 --spec verifier-probes/impl-1.json --generated-specs /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/records.noindex/c29-v90-w1/launch-verify/verifier/probes/gen.json --max-live-owners 1 --max-managed-bytes 500000000 --min-free-bytes 1000000000 --timeout 900 --json` | match | `test_a_decision_closed_target_ref_needs_its_later_observation` |
| `V-02` | `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgcGFzc1xuIiwib2xkIjoiICAgICAgICByb3VuZF9jbG9zZS5fcm93X2NvbW1pdChyb290LCBvYnNlcnZhdGlvbiwgbGVkZ2VyPWxlZGdlciwgaXRlcmF0aW9uPWl0ZXJhdGlvbilcbiIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/verify-target-v90 --ref 1f5c6632cd6d6671144fb88364e49b5494d88f19 --owner verifier:b245c1aa042004c73f62ee46d16e5e85 --spec verifier-probes/impl-1.json --generated-specs /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/records.noindex/c29-v90-w1/launch-verify/verifier/probes/gen.json --max-live-owners 1 --max-managed-bytes 500000000 --min-free-bytes 1000000000 --timeout 900 --json` | match | `test_a_decision_closed_target_ref_needs_its_later_observation` |
| `V-03` | `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md#IMPL-1` | `tools/wave_driver.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIHJvb3QsIG9ic2VydmF0aW9uLCBvYnNlcnZhdGlvbiwgd2hlcmU9XCItLWhlYWQgYW5kIC0tb2JzZXJ2YXRpb25cIlxuIiwib2xkIjoiICAgICAgICAgICAgcm9vdCwgaGVhZCwgb2JzZXJ2YXRpb24sIHdoZXJlPVwiLS1oZWFkIGFuZCAtLW9ic2VydmF0aW9uXCJcbiIsInRhcmdldCI6InRvb2xzL3dhdmVfZHJpdmVyLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/verify-target-v90 --ref 1f5c6632cd6d6671144fb88364e49b5494d88f19 --owner verifier:b245c1aa042004c73f62ee46d16e5e85 --spec verifier-probes/impl-1.json --generated-specs /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c29-next-20261116/records.noindex/c29-v90-w1/launch-verify/verifier/probes/gen.json --max-live-owners 1 --max-managed-bytes 500000000 --min-free-bytes 1000000000 --timeout 900 --json` | match | `test_a_decision_closed_target_ref_needs_its_later_observation` |

V-01 to V-03 are singleton probes (no evidence plan) of one run-probes invocation under the one owner `verifier:b245c1aa042004c73f62ee46d16e5e85` at `1f5c6632cd6d6671144fb88364e49b5494d88f19`, the generated spec present only in the managed checkout through `--generated-specs`. All three share one command running lead 1's four tests by name (one measured baseline, Ran 4, none failing, inherited by V-02 and V-03), so the three tests a probe does not target are its off-target control; each reddened set is the runner's measured set difference, and every restore was verified byte-identical. The runner reads at test granularity, so each prediction was first piloted by this verifier serially in its own scratch clone `pilot`, which read the failing subtest of V-01 as `absent`, of V-02 as `unobserved` and of V-03 as `forked`, one subtest each, and restored the file byte for byte.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md#IMPL-1` | 8 | 3 — S = ceil(sqrt(8)) = 3; assertions in file order, per `subTest` case of the new test: a1 to a4 the `assertEqual` of exit status and last stderr line for `absent`, `unobserved`, `abbreviated` and `forked`, a5 to a8 the `assertFalse(fixture.out.exists())` for the same cases (the two v67 decision tests gain arguments, not assertions); sampled a1 (V-01), a2 (V-02) and a4 (V-03); singleton probes, G=3 matched, C=1, F=0 | V-01 `tools/wave_driver.py` `_require_later_observation` `if observation is None:` followed by `raise` → followed by `return` (the no-flag launch admitted silently again); V-02 `round_close._row_commit(root, observation, ledger=ledger, iteration=iteration)` → `pass` (the first-write read removed); V-03 `root, head, observation, where=…` → `root, observation, observation, where=…` (the history-order check compares the observation with itself) | V-01 `test_a_decision_closed_target_ref_needs_its_later_observation` (subtest `absent`); V-02 the same test (subtest `unobserved`); V-03 the same test (subtest `forked`) | byte-identical, all three verified by the runner |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/audits/pragmatic-review-report-v90.md#CR-01` | `python3 -m unittest tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_a_decision_closed_target_ref_needs_its_later_observation` from the repository root. The observable is unittest's own result line, an exact structural reading | ``Ran 1 test in 3.105s OK``, exit 0, from the shared clone `rd` of the verified commit as the toolkit root | `1f5c6632cd6d6671144fb88364e49b5494d88f19` |

---

## Per-card verification

### IMPL-1 — launch-outcome refuses a decision-closed target ref until --observation names its committed O(n+1) ✅

**Status:** implemented as the card specifies; inside the existing `if decision_closed:` branch, after the committed-corpus check and before the subtraction, `_require_later_observation` refuses without `--observation` with the `observe` instruction, refuses a non-full SHA, and otherwise reads the commit through `round_close._require_history_order` and `round_close._row_commit`, the readers `resume` orders observations by.

**DoD checklist:**
- [x] with `--ledger`, a latest `O(n)` holding a decision-closed ref refuses before any output is written, with step 1's text, unless `--observation` names a full SHA descending from or equal to `--head` whose ledger history holds `O(n+1)`; the committed-corpus check runs first; the non-empty-subset refusal, the effect-pending route and the returned `O(n)` record are unchanged — `tools/wave_driver.py` `_require_later_observation` (lines 6079–6105) and its one call at 6170, read in the diff `aedf4500..9b1476c1`; `launch_outcome` calls `_validate_outcome_observation` before `StepLog(out)`, and every refusal case asserts the output directory absent
- [x] v90 CR-01's reading reads `Ran 1 test`, `OK` at `1f5c6632`; the absent-test error at the planning base is the guide's reading, not re-run here (the wave base `aedf4500` holds the planning base's `tools/wave_driver.py` and test module)
- [x] `test_a_decision_closed_target_ref_needs_its_later_observation` exists with `absent`, `unobserved`, `abbreviated` and `forked` under `subTest`, each removing `fixture.out`, asserting `(2, [last stderr line])` with `assertEqual` and the output directory absent, and passes; over the wave base's `tools/wave_driver.py` (this verifier's `base` clone with the result's test module overlaid) all four cases error — `absent` with `IndexError` on the empty stderr of an admitted launch rather than the guide's predicted assertion failure, the other three through argparse (`SystemExit: 2`); removing the full-SHA refusal errors exactly `[abbreviated]`, the history-order check exactly `[forked]` (V-03), the `_row_commit` read exactly `[unobserved]` (V-02), and the prototype's `tools/wave_driver.py` fails exactly `[abbreviated]`. The shape differs from the prediction as the implementation report's Deviations item 2 records; each control still reddens exactly the named case
- [x] lead 1 Ran 4 tests OK, and `tests.test_launch_outcome_routes.LaunchOutcomeRouteTests` Ran 18 tests OK in its own invocation
- [x] lead 2 Ran 1 test OK in its own invocation
- [x] `docs/pipeline-notes.md` line 268 carries the bullet directly after the pinned closing-outcome bullet at line 262; lead 4 prints `1` at `1f5c6632` and `0` at the wave base
- [x] the named whole-tree readers pass — as whole modules in the reused whole-tree run at `9b1476c1` (124 modules, 0 failed), with no gate input changed since
- [x] the three corpus sweeps pass in the same reused run
- [x] the context-budget one-liner, list form, prints `[]` for each of the three Scope files at `1f5c6632`, and `context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`
- [x] no file outside the three Scope files: `git diff --name-only aedf4500 1f5c6632` lists them and the implementation report only; `git diff --quiet` over `tools/round_close.py`, `references/finding_guard.py`, `references/inline-repair.md`, `tests/test_wave_driver_2.py`, `tests/test_round_close_outcome_resume.py`, the three `tests/test_delivery_flow_e2e*.py` modules, `tests/fixtures`, `CLAUDE.md`, `CHANGELOG.md` and `version.txt` exits 0, and no `SKILL.md` changed
- [x] the integrated whole-tree run and quality gates pass at the result commit (Global checks)
- [x] production effect: lead 3, run from the shared clone `rd` of `1f5c6632` (whose toolkit tree equals `9b1476c1` outside the implementation report), exits 0 and prints exactly the five lines under `With the planned bytes`: both packages refuse without the flag with the `observe` instruction, `a85d9ae4` admits as `O(1) 01f54537`, `bf82b95b` as `O(1) 41e4f1ce`, and the pinned head `5b76a876` refuses as `O(2) has no committed first write`; the planning base's five lines are the guide's and the implementation report's reading, not re-run here

**Tests:**
- Unit: ✅ 1/1 new test exists and passes; it is red over the wave base's and the prototype's sources
- Integration: ✅ lead 2 and lead 3 pass
- E2E: N/A — no delivery-flow test carries a decision row with `--ledger`, as the guide's triage notes record

**Edge cases:**
- ✅ a latest `O(n)` with no decision-closed ref needs no flag (lead 2, and the effect-pending tests of the class)
- ✅ an uncommitted decision report refuses before `--observation` is read (`test_an_uncommitted_decision_does_not_close_a_target_ref`, lead 1)
- ✅ `--observation` equal to `--head` passes the history-order check and refuses on `_row_commit` (lead 3's `v86 5b76a876` line)
- ✅ a refused launch writes nothing under `--out` (every case's `assertFalse`)
- ✅ each case clears the output first, so a mistaken admission cannot fail the next case
- ✅ the pinned route v67 built still launches (lead 3's `a85d9ae4` and `bf82b95b` lines)
- ⚠️ whether the named `O(n+1)` row omits the decided ref, and a later cycle's refused-then-relaunched closing outcome, are not testable here, as the card states; `resume` reads that subset when it admits the outcome

**Architecture:** ✅ one module-level helper beside the function it serves, wrapping `round_close.RoundCloseError` as the branch's committed-corpus check already does; no new reader of the ledger

---

## Holistic audit

### Consistency across cards — ✅
One card; no cross-card conflict. No duplication of repository code: the helper calls `round_close._require_history_order` and `round_close._row_commit`, the existing readers, rather than re-deriving history order or a first write, and its full-SHA check uses the module's own `FULL_SHA`, as `--head`'s check does. The new refusal texts share the `WAVE_DRIVER_OUTCOME:` prefix the function's other refusals use.

### Regressions — ✅
The reused whole-tree run at `9b1476c1` reads `Ran 6026 tests in 4010.6s across 124 modules (0 failed)` with an empty failing-records block, and the quality gates read 11 of 11 `EXIT=0`; `gate-reuse` v3 admits both at `1f5c6632`, whose only change is the receipted implementation report. `git grep` finds `_validate_outcome_observation` called only by `launch_outcome`, so the new keyword default `None` leaves no other caller. No card previously `verified` exists on this guide, so no downgrade is possible.

### Missed aspects — ✅
v90's one carded finding, `CR-01`, is planned and its reading moves. `CR-02` is closed `landed` by G-254 and is outside this guide, as its triage notes say. The `## Priced and kept` subjects of v90 are untouched: v67's pinned route still launches with `--observation`, `_replay_outcome_group` and `tools/round_close.py` are unchanged, and `tools/workflow_codex.py` is not in the diff.

### Implementation cleanliness — ✅
No debug output, commented-out code or TODO was added; the diff adds no comment line. One observation, not a finding: the new test reads `err.strip().splitlines()[-1]` before its `assertEqual`, so a mistakenly admitted launch, whose stderr is empty, surfaces as an `IndexError` error rather than an assertion failure. That is the guide's own step 2 order and still reddens exactly the case it guards, so no `IV-nn` is emitted. The bullet's "must descend from `--head`" is narrower than the reader, which also admits `--head` itself and then refuses it on `_row_commit` unless `--head` already holds `O(n+1)`, when no flag is needed (the implementation report's Warnings item 4); it misdirects no usable value.

### Quality metrics — ✅
Combined Cover in the reused quality gates: `tools/wave_driver.py` 88%; every published floor met (`references/finding_guard.py` 94%, `tools/*` 88%, `references/scratch_workspace.py` 88%, `references/review-cycle-phase-contract.py` 89%, `references/learning_report_guard.py` 98%). No mutation tool is configured; the three sampled run-probes mutations all matched.

### Security & performance of new code — ✅
The one new input, `--observation`, reaches Git only after `FULL_SHA` holds it to 40 lowercase hex characters, so it cannot be read as an option or a revision expression by `merge-base` or the first-write walk. The new work runs only on the decision-closed branch: one `merge-base` and one first-write walk of the ledger. Lead 3 ran in 175 s against the guide's 162 s planning reading, five guard analyses over two real histories.

---

## Findings (sorted by severity)

None — this verification emits no target `IV-nn`, and no earlier IV is carried.

## Expected effects

None — no finding is emitted.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep: it explains why the producing head is a merge whose diff also holds the reservation path; the diff does not touch it.","judgment":"legitimate-why","lines":3,"path":"tests/test_launch_outcome_routes.py","start":112},{"decision":"Keep: it records the measured launch-script size the harness refuses; the diff does not touch it.","judgment":"legitimate-why","lines":7,"path":"tools/wave_driver.py","start":99}],"judgments":[{"decision":"pass","evidence":"Verifier derived the requirement from v90 CR-01 before reading the test: a decision-closed ref that O(n) still holds means O(n+1) is owed, so launch-outcome must refuse unless --observation names a full SHA that descends from --head and whose ledger history holds the O(n+1) row, read by resume's own readers. The helper runs only inside the existing if decision_closed: branch, after the committed-corpus check and before the subtraction, and calls round_close._require_history_order(root, head, observation) and round_close._row_commit(root, observation, ledger, n+1). Verifier readings at 1f5c6632: the cell Ran 1 test OK, lead 1 Ran 4 tests OK, lead 2 Ran 1 test OK, lead 4 printed 1, and lead 3 printed the five guide lines in 175 s; over the wave base's tools/wave_driver.py the new test errors in all four cases.","rule":"Think Before Coding","subject":"tools/wave_driver.py _require_later_observation and its call in _validate_outcome_observation"},{"decision":"pass","evidence":"One module-level helper, one dataclass field, one argparse option and two pass-throughs; no module, allow-list, environment variable or second ledger reader. The helper reuses round_close's existing readers and wraps RoundCloseError the way the branch's committed-corpus check already does. The test adds one fixture helper and one four-case test and passes --observation in the two v67 decision tests.","rule":"Simplicity First","subject":"tools/wave_driver.py +42 -0 and tests/test_launch_outcome_routes.py +87 -1"},{"decision":"pass","evidence":"git diff --name-only aedf4500 1f5c6632 lists the three Scope files and the implementation report only; tools/round_close.py, references/finding_guard.py, references/inline-repair.md, tests/test_wave_driver_2.py, tests/test_round_close_outcome_resume.py, the three tests/test_delivery_flow_e2e*.py modules, tests/fixtures, CLAUDE.md, CHANGELOG.md, version.txt and every SKILL.md are unchanged (git diff --quiet exit 0). The diff adds no comment line.","rule":"Surgical Changes","subject":"tools/wave_driver.py, tests/test_launch_outcome_routes.py and docs/pipeline-notes.md, the round's changed paths aedf4500..1f5c6632"},{"decision":"pass","evidence":"Verifier probes V-01 to V-03 under run-probes at 1f5c6632 each reddened exactly the new test with every restore verified, and a serial pilot read the failing subtest as absent, unobserved and forked respectively: making the no-flag branch return, removing the _row_commit read, and making the history-order check compare the observation with itself. The production reading over the 16.12.14 and 16.12.5 histories refuses both pinned launches without the flag and admits each package's real O(2) commit.","rule":"Goal-Driven Execution","subject":"tests/test_launch_outcome_routes.py test_a_decision_closed_target_ref_needs_its_later_observation and lead 3"}],"measurement":{"base":"aedf4500bab8dd28a9e322337e07ca67a9153e6c","changed_paths":[{"base":null,"head":{"blob_oid":"071a28d710f7b842b0f003e6e5b1bbe8a78f6757","bytes":76157,"sha256":"88aff7b77f3c8ac4072612f8fe9a581d046038ac24740b3f7e379fd2d3b1aba8"},"old_path":null,"path":"docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925-impl-report-20261116-1400.md","status":"A"},{"base":{"blob_oid":"ff2f0dd9322038544c22481fcaf2020505234aa3","bytes":24735,"sha256":"f5179a10e035a3dd6a459e069685385f6656dc4e85c9e30dc21d3fce487e7a2e"},"head":{"blob_oid":"3f0ca507df51d2d40cc0504acf000b06f5831177","bytes":25366,"sha256":"dac2421f97b09da028ee3ac223e02760ab544ba810ac5b65d0af1cc1e92c479c"},"old_path":"docs/pipeline-notes.md","path":"docs/pipeline-notes.md","status":"M"},{"base":{"blob_oid":"5838bfa2b28b6ef0a8161e8984658a56040b7c64","bytes":29635,"sha256":"752256422099b4cf3ec3c7444a56e0cc6481662e17d091fdd7048bbe20d3e0df"},"head":{"blob_oid":"82185946e1939789fe49ffb87a4a17bea74c1252","bytes":33355,"sha256":"f5c4de5fba7a263462ad021567eaeabc2f0bd996f13bf1758c8715a0ebc97620"},"old_path":"tests/test_launch_outcome_routes.py","path":"tests/test_launch_outcome_routes.py","status":"M"},{"base":{"blob_oid":"e21efb412018132749c1aa0ee63536fde48c20ac","bytes":345347,"sha256":"d7e76ac82de53e1c7a6f6cf34a527d8143a4919b7e66b12614296286c6a945d4"},"head":{"blob_oid":"19c3abf34d5d44e7470b5f6e1319c27a0cd6d539","bytes":346865,"sha256":"cc1ff4e06d4d6c1f6acc1c8c243e26293d1c97350fed0d68bbb06ea8a306b22f"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"82185946e1939789fe49ffb87a4a17bea74c1252","bytes":33355,"sha256":"f5c4de5fba7a263462ad021567eaeabc2f0bd996f13bf1758c8715a0ebc97620"},"metrics":{"code_lines":744,"comment_lines":7,"comment_to_code":"7/744","longest_comment_block":{"end":114,"lines":3,"start":112},"parser":"python-tokenize"},"path":"tests/test_launch_outcome_routes.py","status":"M"},{"head":{"blob_oid":"19c3abf34d5d44e7470b5f6e1319c27a0cd6d539","bytes":346865,"sha256":"cc1ff4e06d4d6c1f6acc1c8c243e26293d1c97350fed0d68bbb06ea8a306b22f"},"metrics":{"code_lines":8219,"comment_lines":119,"comment_to_code":"119/8219","longest_comment_block":{"end":105,"lines":7,"start":99},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"}],"head":"1f5c6632cd6d6671144fb88364e49b5494d88f19","repository_distribution":{"longest_comment_block":{"count":195,"max":142,"median":"3/1","p90":17},"ratio":{"count":195,"max":"170/161","median":"119/8219","p90":"47/582"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: V-01 to V-03 all `match`. Card outcomes: IMPL-1 `verified`. No target IV is emitted or open on this chain. Product effect confirmed independently: on the 16.12.14 second package pinned at `5b76a876` and the 16.12.5 package pinned at `2576591a`, `launch-outcome`'s observation step now refuses without `--observation` and names `O(2)`, admits each package's real `O(2)` commit, and refuses a commit holding no `O(2)`, where the planning base admitted both silently.

- ✅ **Implementation complete** — cumulative closure covers every target card, no target IV is open, and all global checks are green.

## Handoff
- Source: `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md`, `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925-impl-report-20261116-1400.md`, `none`
- Scope: `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md#IMPL-1`
- State: `verified`
- Evidence: `1f5c6632cd6d6671144fb88364e49b5494d88f19` and `python3 tools/concurrent_test_run.py` (reused from `9b1476c1`, `Ran 6026 tests in 4010.6s across 124 modules (0 failed)`)
- Next: `none`
