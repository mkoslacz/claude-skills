# Implementation Verification Report

**Delivery round:** 2 of 20
**Source:** `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md`, `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950-impl-report-20261204-2115.md`, `none`

## Verification moment
- **Date:** 2026-12-04 21:25:00
- **Branch:** `claude/delivery-overhead-cuts-20261013` (verified in the dedicated clean checkout `verify-target-v165-iv`, detached at the same commit)
- **Commit:** `796d9377f2f8a497ddf807da3cadfdae3cf6ba2d` — docs: report the v165 target-IV replan attempt (IMPL-1; round 2)
- **Impl guide:** `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md`
- **Implementation report:** `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950-impl-report-20261204-2115.md`
- **Goal doc:** `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110-goal.md`
- **First guide:** `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261204-1110.md`
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md#IMPL-1`
- **Source reports:** `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110-verify-report-20261204-1925.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.12.69
- **Reasoning tier applied:** verifier: task class independent verification, authority final, reasoning tier standard (required standard), start profile promoted, `claude-opus-5-5` at `high` (read back from this run's own native record `agent-ac14899f5aedde95d.jsonl`, its first `assistant` record); final implementing rung from the implementation report: Agent 1 (IMPL-1) tier standard, profile default, delegated Codex `gpt-6-luna` at `max` under X-10, integrator `claude-sonnet-5-5` at `high`; the verifier rung is at least the card's final implementing rung
- **Protected admission:** direct-protected-admission-v2 record produced by `protected_runtime_record.py --runtime claude-code` from this run's own native record `agent-ac14899f5aedde95d.jsonl`, the launch's `dispatch-calls.json` and `launch-context.json`, and the state `round_evidence.py admitted-state` derived from the launch's two collections (`collect.json`, `launch-verify/collect-final.json`) with `--cards IMPL-1` (exit 0); `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=796d9377f2f8a497ddf807da3cadfdae3cf6ba2d`; `no_history_run_id=ac14899f5aedde95d`; `execution_owner=verifier:64633bc69527d46b61d2038be88eef95`; `verdict_owner=verdict:64633bc69527d46b61d2038be88eef95`. Recomputed envelope: task_class independent verification; route standard/promoted, authority final; capability protected-dispatch-request-v2 with original reads on demand, read-only on the target checkout; reasoning_tier standard, required_reasoning_tier standard, start_profile promoted; resolved_model `claude-opus-5-5`, resolved_effort `high`; workspace_mode the dedicated clean checkout, read-only, drafts and logs under the verifier scratch; started_head = recovered_head = head = expected_base `796d9377f2f8a497ddf807da3cadfdae3cf6ba2d`, recovery_action none; canonical_cwd `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-v165-iv`; worktree_git_dir `.git`; head_tree = index_tree `8ed5b008fa793e557f50c7fedb17f1d9afbb89bb`; staged_paths, tracked_worktree_diff and untracked_paths empty; no_history_run_id `ac14899f5aedde95d`; no_history_semantic_inputs the ordered invocation `/impl-verify docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950-impl-report-20261204-2115.md` and the three-path source tuple (58,635 B, 68,373 B, 140,428 B), each re-read whole through `context_packet.py read-source` with `decision: full-read` and the binding's digest; mechanical_launch_envelope `launch-verify/prompt.txt` (37,375 B, SHA-256 `a2340bd4d8ff34ed6a8278633a78f077f7714a5da4d8eaece51b901cebd845bc`, re-hashed before reading, equal to the binding's `payload_bytes`/`payload_sha256`), launch call Workflow `agent(prompt, {label, phase, model, effort})` with `model` `opus` and `effort` `high`, worker protocol digest `eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9` recomputed and matched; writer_terminal_evidence 3 admitted writers (the Agent 1 card writer and two orchestrator integration writers), each `complete` with clean closeout and joined before admission; execution_owner `verifier:64633bc69527d46b61d2038be88eef95`; verdict_owner `verdict:64633bc69527d46b61d2038be88eef95`; fallback none; escalation none; issued_at equals admission_started_at `2026-12-04T20:17:09.477Z`; `protected_runtime_record.py --validate` reads `valid` against the target root. No harness-constraint carrier was supplied, so no constraint validation was owed
- **Round evidence collection:** `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts --guide docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md --wave 1 --admitted-head 796d9377f2f8a497ddf807da3cadfdae3cf6ba2d --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-v165-iv-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-1` exit 0 (launch step `collect`), admitted HEAD `796d9377f2f8a497ddf807da3cadfdae3cf6ba2d`; merged with the wave collection `c30-v165-iv-w1/collect.json`; the verifier's `round_evidence.py admitted-state` over both exited 0
- **Routing receipt:** source/open set: `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110-verify-report-20261204-1925.md#IV-01`, carded by IMPL-1; route independent verification, authority final, capability protected-dispatch-request-v2 with original reads on demand (guide, implementation report and the 1925 head read whole; the guide's IV-01 `Read how` and lead L1 compared byte for byte with this verifier's command files: the source cell equals the 1925 head's Expected-effects cell); rung standard/promoted, `claude-opus-5-5` at `high`; expected base `796d9377f2f8a497ddf807da3cadfdae3cf6ba2d`; started HEAD `796d9377f2f8a497ddf807da3cadfdae3cf6ba2d`; workspace the dedicated clean checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-v165-iv`, read-only; execution owner `verifier:64633bc69527d46b61d2038be88eef95`, verdict owner `verdict:64633bc69527d46b61d2038be88eef95`; fallback none; escalation none
- **Cost vector:** tokens (this verifier's native record read with `tools/delegation_usage.py` `read_agent` before report assembly): input 82, output 24,604, cache creation 248,967, cache read 7,137,409 over 40 messages from 2026-12-04T20:17:06Z; spend: unavailable (the record carries no price); wall clock 20:17:06Z (launch) to about 20:27Z (draft); coordination: one protected verifier, no sub-agent, no `run-probes` call, verifier `git clone --shared` clones `base` at `5f645d60` and `mclone` at `796d9377`, plus the clones the source command and lead L1 create themselves; local counts: 2 source readings and 2 lead-L1 readings (HEAD and guide base), 2 named-test runs (both layouts), 2 pre-existing-failure runs (HEAD and base), 85 Scope reader tests in one run, 16 Node inventory tests under Node 22, 3 scratch-clone mutation controls, 2 `gate-reuse` admissions, 0 whole-tree runs; no runtime cost receipt is embedded; prompt/context bytes: 37375 B prompt, 267,436 B of original source tuple read
- **Managed-probe capacity evidence:** not applicable — no `run-probes` owner was allocated: the guide (`## Open at planning`, `## Execution plan` Before the verifier) directs every mutation of this test to a disposable `git clone --shared`, because the 1925 head's managed child failed `DeliveryFlowE2ETests`' class setup at baseline (PROBE-14); the three mutation controls ran in the verifier clone `mclone`
- **Managed-probe owner closeout:** not applicable — no managed-probe owner was allocated, so no `verifier:` owner closeout exists
- **Source-integrity evidence:** target checkout `verify-target-v165-iv` at admission and at the end: HEAD `796d9377f2f8a497ddf807da3cadfdae3cf6ba2d`, HEAD tree = index tree `8ed5b008fa793e557f50c7fedb17f1d9afbb89bb`, `git status --porcelain --ignored` 0 lines (Python ran with `PYTHONDONTWRITEBYTECODE=1`, mypy and ruff caches under the verifier scratch), 98,027,557 bytes of tracked regular files, 427 refs (digest `a571658ab197c4a9`), local config digest `e4d77cade1b63579`, index digest `01b72ce6e9aca860`, Git dir `.git`, one worktree and no `.git/worktrees` entry
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/verify-target-v165-iv --assert-clean --json` exit 0 (managed_path_count 0, managed_registered_count 0, logical_bytes 0, allocated_bytes 0, duplicate_owners [], registry_path_divergence [], common_directories [], private_object_stores [], violations [])

## Protected independent admission

```json
{"admission_started_at":"2026-12-04T20:17:09.477Z","admitted_writer_rows":[{"final_head":"3e52e6038f9eb1afe6a9f1c54ef6f3b7b50ab1a1","joined_at":"2026-12-04T19:33:40.215245+00:00","owner":"01a2427f-203a-7f40-9f63-8e59194e42ff","terminal_receipt":{"actual_changed_paths":["tests/test_delivery_flow_e2e.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"a0a8512b193d886b8e85f63205ddbb8c3babe3a3","final_head":"3e52e6038f9eb1afe6a9f1c54ef6f3b7b50ab1a1","owner":"01a2427f-203a-7f40-9f63-8e59194e42ff","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"796d9377f2f8a497ddf807da3cadfdae3cf6ba2d","joined_at":"2026-12-04T20:16:26.308193+00:00","owner":"orchestrator:integration-final-796d9377f2f8","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950-impl-report-20261204-2115.md"],"cards":[],"collector_status":"normal","expected_base":"aa61bfbfb9597c1c430ec67da120beb682006f86","final_head":"796d9377f2f8a497ddf807da3cadfdae3cf6ba2d","owner":"orchestrator:integration-final-796d9377f2f8","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"aa61bfbfb9597c1c430ec67da120beb682006f86","joined_at":"2026-12-04T19:49:27.247006+00:00","owner":"orchestrator:integration-w1-aa61bfbfb959","terminal_receipt":{"actual_changed_paths":["tests/test_delivery_flow_e2e.py"],"cards":[],"collector_status":"normal","expected_base":"a0a8512b193d886b8e85f63205ddbb8c3babe3a3","final_head":"aa61bfbfb9597c1c430ec67da120beb682006f86","owner":"orchestrator:integration-w1-aa61bfbfb959","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["01a2427f-203a-7f40-9f63-8e59194e42ff","orchestrator:integration-final-796d9377f2f8","orchestrator:integration-w1-aa61bfbfb959"],"execution_owner":"verifier:64633bc69527d46b61d2038be88eef95","expected_base":"796d9377f2f8a497ddf807da3cadfdae3cf6ba2d","issued_at":"2026-12-04T20:17:09.477Z","no_history_run_id":"ac14899f5aedde95d","verdict_owner":"verdict:64633bc69527d46b61d2038be88eef95"},"dispatch_payload_binding":{"envelope_sha256":"1fe717fc54c2e65afc1b7e6e49aa8f2d739b7c5ec55a4e662f229d400a050ed2","expected_base":"796d9377f2f8a497ddf807da3cadfdae3cf6ba2d","instruction_sha256":"4a3514d9c12f3c18e103f52f017bb7769a308751aefe7f7419880d60341ef289","native_message":"opaque","payload_bytes":37375,"payload_encoding":"plaintext-utf8","payload_sha256":"a2340bd4d8ff34ed6a8278633a78f077f7714a5da4d8eaece51b901cebd845bc","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":58635,"path":"docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md","sha256":"8ed15a1de6b8ca873b641cf12bf1f52c4ac0023f3370847a049f1d375d571686"},{"bytes":68373,"path":"docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950-impl-report-20261204-2115.md","sha256":"1edbeb5348de06aaff8f2c4448e2a4430cef2eaa931d7b0f927a01639bf87a83"},{"bytes":140428,"path":"docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110-verify-report-20261204-1925.md","sha256":"5b165a4ca8cb7accf28face7582cb011ad1de4f9b326695df675f094a9eb7807"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 6826/6826; reused from `aa61bfbfb9597c1c430ec67da120beb682006f86` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-v165-iv-w1/launch-verify/gate-environment.json` SHA-256 `3ebc30c77cacd7b66944ca30d3263fdce7c2c17968d93dec1fbf0caae6d97767` per gate-reuse (`full-gate-reuse-v3`: exit 0, `reusable` true, `changed_gate_inputs` [], identity mismatches [], the only change after `aa61bfbf` the receipted implementation report); log `full-gate.log` 17,186 B SHA-256 `bc32570e835c46160cf67492bcde426dd61a131e21657cd699f9f168294e6fce` re-hashed by this verifier, failing-records block empty, `LANE modules=11 differential=0 held=0 stale=0 flaky=0` |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-v165-iv-w1/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `aa61bfbfb9597c1c430ec67da120beb682006f86` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex/c30-v165-iv-w1/launch-verify/gate-environment.json` SHA-256 `3ebc30c77cacd7b66944ca30d3263fdce7c2c17968d93dec1fbf0caae6d97767` per gate-reuse (`full-gate-reuse-v3`: exit 0, `reusable` true, no mismatch); log `quality-gate.log` 8,647 B SHA-256 `c0dd12c85195208649c0e6090f12343464b0dd6b460c55b3bebfca511471851e` re-hashed, `GATE 01` to `GATE 11` each `EXIT=0` and `QUALITY GATES OK` |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `796d9377f2f8a497ddf807da3cadfdae3cf6ba2d` |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 1 (attempted and re-measured in this first pass of the guide) |
| ✅ Implemented | 1 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 13 |
| DoD points met | 13 (100%) |
| Tests required | 1 integration scenario (the unit side is explicitly not testable for this card) |
| Tests existing | 1 (100%) |
| Tests passing | 6826 / 6826 in the reused whole-tree run; the named test 1 / 1 under each layout and 85 / 85 Scope readers re-run by this verifier |
| Falsifiability samples recorded | 1 of 1 walked cards (2 sampled mutations plus 1 edge control, all in scratch clone `mclone`, every one reddening its target) |
| Branch coverage (changed files) | N/A — the changed file is a test module; every published floor met in the reused quality gates (`references/finding_guard.py` 94%, `tools/*` 88%) |
| Mutation score (changed files) | N/A — no mutation tool configured; 3 of 3 verifier mutations reddened the sampled test |
| New findings (holistic audit) | 0 |

## Completion score: 100%

(1 × 1.0 + 0 × 0.5) / (1 − 0) × 100 = 100.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md#IMPL-1` | verified | `796d9377f2f8a497ddf807da3cadfdae3cf6ba2d` (result commit `aa61bfbf`, writer `3e52e603`): IV-01's source command exits 1 (`FAILED (failures=1)`, failed step `close:collect` naming `tests/test_scope_2.py`) where the guide base `5f645d60` exits 0 with `OK`; lead L1 prints `unmutated legacy True`, `unmutated new True`, `mutant legacy False`, `mutant new False` where the base prints all four `True`; named test `OK` in both layouts; 85 Scope reader tests `OK`; scratch-clone controls m1, m2, m3 each redden the test |

## Verification chain

- Report under test: `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950-impl-report-20261204-2115.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950-verify-report-20261204-2125.md`
- Attempted set: `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md#IMPL-1`
- Re-measured set: `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md#IMPL-1`
- Cumulative verified set: `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md#IMPL-1`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md#IMPL-1` | 3 | 2 — S = ceil(sqrt(3)) = 2 of the 3 assertions of the changed test `test_collect_admits_a_writer_change_to_a_scoped_test_module_shard` (the new launch-input `assertEqual`, then `ok` with the `{module, shard}` `owned_paths` set reached through `close_round`); singleton scratch-clone controls in `mclone` at `796d9377`, baseline `Ran 1 test` `OK`; plus edge control m3 (a test mutation) | m1 `tools/wave_driver.py` `files = tuple(BACKTICKED.findall(files_field.group(1))) if files_field else ()` → `files = tuple(__import__('tools.round_evidence', fromlist=['with_test_shards']).with_test_shards(BACKTICKED.findall(files_field.group(1)))) if files_field else ()`; m2 `tools/round_evidence.py` `result[name.group(1)] = with_test_shards(paths)` → `result[name.group(1)] = list(paths)` (the agent-line side only; `card_scope_paths` keeps the shard); m3 the test's own ten-line shard commit block (its `worktree = Path(...)` line through the `git(... "commit" ...)` call) removed | m1: `test_collect_admits_a_writer_change_to_a_scoped_test_module_shard` (`Lists differ: ['tests/test_scope.py'] != ['tests/test_scope.py', 'tests/test_scope_2.py']` at the new `assertEqual`); m2: `test_collect_admits_a_writer_change_to_a_scoped_test_module_shard` (`close:collect` refuses `tests/test_scope_2.py` as changed outside guide ownership); m3: `test_collect_admits_a_writer_change_to_a_scoped_test_module_shard` (`Items in the first set but not the second`) | byte-identical — `tools/wave_driver.py` and `tools/round_evidence.py` SHA-256 equal before and after (`round_evidence.py` `2b2392561259b3b05c43aa925b8446e2dfaf2b248b9bc2a031b94ecfe945d4a6`), the test restored by `git checkout` to `7259fa86bd277f3be7e3457ed9a4c1b98e7f7c5e6e6424e574999b88de6146a9`, `git status --porcelain` 0 lines |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1110-verify-report-20261204-1925.md#IV-01` | `d=$(mktemp -d) && git clone -q --shared . "$d/c" && cd "$d/c" && python3 -c "import pathlib;p=pathlib.Path('tools/round_evidence.py');s=p.read_text(encoding='utf-8');o='            if shard not in owned:'+chr(10)+'                owned.append(shard)';assert s.count(o)==1;p.write_text(s.replace(o,'            if False:'+chr(10)+'                owned.append(shard)'),encoding='utf-8')" && python3 -m unittest tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_collect_admits_a_writer_change_to_a_scoped_test_module_shard` — from the toolkit root, in a fresh `mktemp -d` shared clone the command creates itself | no stdout; exit 1; `Ran 1 test`, `FAILED (failures=1)`: the test fails with the shard rule disabled (target); off-target control at the guide base `5f645d60`: exit 0, `OK` | `796d9377f2f8a497ddf807da3cadfdae3cf6ba2d` |

---

## Per-card verification

### IMPL-1 — the shard collect test admits the writer's shard change only through with_test_shards ✅

**Status:** the end-to-end collect test now hands Agent 1 only `tests/test_scope.py`, commits the shard itself in Agent 1's worktree, and fails whenever the Scope-derived shard append is disabled, in both layouts.

**DoD checklist:**
- [x] The reading, at target — this verifier's run of the source command at `796d9377` exits 1 with no stdout and `FAILED (failures=1)`; at the guide base `5f645d60` (verifier clone `base`) it exits 0 with `OK`; the final close's `required-readings.json` row reads `(no stdout; exit 1)`
- [x] Red under the mutant and green at the fix, in both layouts — lead L1 at `796d9377` prints exactly `unmutated legacy True`, `unmutated new True`, `mutant legacy False`, `mutant new False`; at `5f645d60` all four lines end `True`
- [x] For the reason the IV names — the source command's stderr at `796d9377` carries `"failed_step": "close:collect"` and `close:collect: round evidence blocked: writer 'agent-1/writer' changed outside guide ownership: ['tests/test_scope_2.py']`
- [x] Only the module is handed to the writer — `tests/test_delivery_flow_e2e.py:3726` `self.assertEqual(["tests/test_scope.py"], agent["files"])` on the launch input's Agent 1 row; lines 3727-3737 commit `tests/test_scope_2.py` in `Path(agent["worktree"])`; control m1 reddens that assertion
- [x] One file — `git diff --name-only 84e7abec 796d9377 -- tools references tests '*/SKILL.md' CLAUDE.md version.txt CHANGELOG.md` prints exactly `tests/test_delivery_flow_e2e.py`; its two hunks (new lines 3708-3714 and 3719-3740) lie between the test's `def` at 3701 and the next test at 3749
- [x] Both layouts — the named test reads `Ran 1 test` `OK` by its full name under the default layout and under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` at `796d9377`; `test_mid_round_observation_under_another_phase_label` under `new` reads `FAILED (failures=1)` (`Tuples differ`) at `796d9377` and at `5f645d60` alike, so it is pre-existing
- [x] Whole-tree readers named in Scope and the corpus sweep — one run of the ten classes/tests by name at `796d9377` reads `Ran 85 tests` `OK`; `NodeTestInventoryTests` also `OK` (16 tests) with `/usr/local/opt/node@22/bin` first on `PATH`
- [x] No recorded figure moves — `context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, the `CLAUDE.md` context one-liner prints `[]` for the module, `skill_payload_budget.py` exits 0 (its known `impl-guide` 3 B headroom warning)
- [x] Assertion style — the diff adds one `assertEqual` and no `assertIn`/`assertRegex`; its one `read_text` reads `launch-input.json` into JSON compared with `assertEqual`; `ProseAssertionSubjectTests` is in the 85-test run, `OK`
- [x] `ruff format --check` (`1 file already formatted`), `ruff check` (`All checks passed!`) and `mypy` (`Success: no issues found in 61 source files`), each exit 0 at `796d9377`
- [x] Existing tests pass — reused whole-tree run at `aa61bfbf`, 6826/6826
- [x] New tests cover the change — the strengthened test itself; controls m1, m2 and the source mutant each redden it
- [x] Local gate block passes — reused quality gates 11/11 at `aa61bfbf`; `finding_guard.py check --root . --base HEAD` re-run here: `ok (1978 findings, 1793 cards, 61 open)`

**Tests:**
- Unit: N/A — the card declares the unit side not testable; `tests.test_round_evidence`' two shard tests are unchanged
- Integration: ✅ 1/1 exists and passes in both layouts; it fails under the source mutant (both layouts), under the agent-line-only mutant m2 and under the launch-files mutant m1
- E2E: the test is the end-to-end case

**Edge cases:**
- ✅ Shard rule in place: the writer's own shard commit is collected and the test passes (L1 `unmutated` lines `True`)
- ✅ Shard append disabled: `close-round` refuses at `close:collect` naming `tests/test_scope_2.py`, the test fails in both layouts (L1 `mutant` lines `False`)
- ✅ A launch input that hands the shard to the writer again fails the new `assertEqual` (control m1)
- ✅ A writer that changes only the module fails the set assertion (control m3: `Items in the first set but not the second`)
- ✅ A renamed test would make L1's `unmutated` lines `False`: the control lines are present and read `True`
- ✅ A rewritten shard-append site makes both commands raise on their `assert`: both commands carry `assert s.count(o)==1`, and their mutants applied here (the site occurs once)

**Architecture:** ✅ one test module changed inside one test; `writer_commits` and every fixture helper byte-unchanged; no `CHAIN_MATRIX` cell and no `NO_CHAIN_SHAPE` key added (`tests/` diff names only the one module)

**Notes:** the agent-line-only control m2 shows the test now discriminates the agent-line side of `with_test_shards` (`plan_ownership`), the side the integration repair `cc60cce5` added, which IV-01's source mutant could not separate from the card side.

---

## Holistic audit

### Consistency across cards — ✅

One card in one test. The shard commit uses the module's own `git` helper and the add-then-commit shape `writer_commits` already uses (its `_adopt_extra` block), so no second writer-commit mechanism appears. The test agrees with production: `prepare` copies the agent line's backticked paths verbatim into `launch-input.json` (`tools/wave_driver.py:814`), and `plan_ownership` (`tools/round_evidence.py:1662`) applies `with_test_shards` at collect time, which is the asymmetry the test now pins.

### Regressions — ✅

Whole tree reused from the final close at `aa61bfbf` (6826/6826, `full-gate-reuse-v3` admitted with no changed gate input, the only later path the receipted implementation report); quality gates 11/11 reused. Run 1 of the final close at the same commit read one failure (`tests.test_report_content_contract.ClaimResolutionBindingTests.test_a_report_committed_before_its_act_names_the_successor_route`, `OSError: [Errno 66] Directory not empty` during `TemporaryDirectory` cleanup); the run of record, run 2 at the same tree, reads 0 failed, and the card touches no file that test reads. The module's one new-layout failure is identical at `5f645d60` and `796d9377`. The 1925 head verified the first guide's sixteen cards; this guide's one card changes none of their declared scope except `tests/test_delivery_flow_e2e.py`, which IMPL-9 of the first guide listed, and its strengthened test is the one IV-01 named, so no earlier closure is downgraded.

### Missed aspects — ✅

IV-01's recommendation, "make the fixture's agent line name only `tests/test_scope.py` ... the test must fail with the shard append disabled and pass with it", is met; the guide's deviation 1 (the writer commits the shard inside the test) completes it rather than narrowing it, measured by control m3. IV-01 is the guide's one Source, so no low-severity row is left uncarded. The guide's out-of-scope list (the pre-existing new-layout failure, the round-1 Warnings 3 and 8, the other 60 open refs) is unchanged by this round.

### Implementation cleanliness — ✅

No debug output, commented-out code or TODO in `git diff a0a8512b aa61bfbf`; `version.txt`, `CHANGELOG.md`, `CLAUDE.md`, every `SKILL.md` and every fixture unchanged. The whole-tree gate ran under Node 26 rather than with `node@22` first on `PATH` as the guide's execution plan named (implementation report Warnings 4); the change carries no Node code and this verifier's rerun of the Node-bearing Scope reader `NodeTestInventoryTests` under Node 22.23.5 reads `OK`, so it moves no verdict here.

### Quality metrics — ✅

From the reused quality gates at `aa61bfbf`: `references/finding_guard.py` 94% (floor 91), `tools/*` 88% (83), `references/scratch_workspace.py` 88% (83), `references/review-cycle-phase-contract.py` 89% (85), `references/learning_report_guard.py` 98% (95). No mutation tool is configured; three verifier mutations reddened the sampled test.

### Security & performance of new code — ✅

Test-only change: no new input, endpoint, query or retry. The added test work is one extra `git add` and `git commit` in a fixture worktree; the named test runs in about 3.3 s.

---

## Findings (sorted by severity)

None. No target `IV-nn` is emitted, and no earlier target IV remains open on this chain: IV-01 of the 1925 head is this guide's Source and its one card is verified here.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep: a pre-existing four-line block outside the round's hunks that records why a caller-supplied capture closes an agent; the round added and grew no comment.","judgment":"legitimate-why","lines":4,"path":"tests/test_delivery_flow_e2e.py","start":3533}],"judgments":[{"decision":"pass","evidence":"The guide's deviation 1 states the one non-obvious assumption, that an agent line naming only the module also stops writer_commits writing the shard, so the shard must be committed inside the test; the test does exactly that in the worktree launch-input.json records (lines 3727-3737), and this verifier's control m1 (launch files carrying the shard) reddens the new assertEqual, proving the stated precondition is pinned rather than assumed.","rule":"Think Before Coding","subject":"tests/test_delivery_flow_e2e.py test_collect_admits_a_writer_change_to_a_scoped_test_module_shard: the assumption that the writer must commit the shard itself"},{"decision":"pass","evidence":"git diff --numstat a0a8512b aa61bfbf prints 16 added and 1 removed line for tests/test_delivery_flow_e2e.py and no other product path; the shard commit reuses the module's git helper and the add-then-commit shape writer_commits already uses, and no helper, fixture field or option is introduced.","rule":"Simplicity First","subject":"tests/test_delivery_flow_e2e.py test_collect_admits_a_writer_change_to_a_scoped_test_module_shard: one narrowed replacement, one assertEqual, one inline commit"},{"decision":"pass","evidence":"git diff --name-only 84e7abec 796d9377 -- tools references tests '*/SKILL.md' CLAUDE.md version.txt CHANGELOG.md prints only tests/test_delivery_flow_e2e.py, and its two hunks (3708-3714 and 3719-3740) lie between the test's def at 3701 and the next def at 3749; writer_commits (line 867) is byte-unchanged.","rule":"Surgical Changes","subject":"tests/test_delivery_flow_e2e.py: every hunk inside test_collect_admits_a_writer_change_to_a_scoped_test_module_shard"},{"decision":"pass","evidence":"Re-measured by this verifier: IV-01's source command exits 1 at 796d9377 (FAILED (failures=1), failed_step close:collect naming tests/test_scope_2.py) and exits 0 with OK at the guide base 5f645d60; lead L1 prints unmutated True and mutant False in both layouts at 796d9377 and all four True at the base; the agent-line-only control m2 also reddens the test.","rule":"Goal-Driven Execution","subject":"tests/test_delivery_flow_e2e.py: IV-01's reading moves from OK to FAILED under the shard-append mutant"}],"measurement":{"base":"a0a8512b193d886b8e85f63205ddbb8c3babe3a3","changed_paths":[{"base":null,"head":{"blob_oid":"2aa01569cb1556b88874f96d69f7e7190eb4723f","bytes":68373,"sha256":"1edbeb5348de06aaff8f2c4448e2a4430cef2eaa931d7b0f927a01639bf87a83"},"old_path":null,"path":"docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950-impl-report-20261204-2115.md","status":"A"},{"base":{"blob_oid":"7409c4a519eedfda09654eb8d4e527836d3778ef","bytes":146777,"sha256":"8e45a1bf33e67add84d9a06f1673748efe417fa9bd9c7d40680fb2318e302c3d"},"head":{"blob_oid":"4eb96ff0f79ce337641190e827cd5bb0ff3a1daa","bytes":147368,"sha256":"7259fa86bd277f3be7e3457ed9a4c1b98e7f7c5e6e6424e574999b88de6146a9"},"old_path":"tests/test_delivery_flow_e2e.py","path":"tests/test_delivery_flow_e2e.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"4eb96ff0f79ce337641190e827cd5bb0ff3a1daa","bytes":147368,"sha256":"7259fa86bd277f3be7e3457ed9a4c1b98e7f7c5e6e6424e574999b88de6146a9"},"metrics":{"code_lines":3678,"comment_lines":20,"comment_to_code":"20/3678","longest_comment_block":{"end":3536,"lines":4,"start":3533},"parser":"python-tokenize"},"path":"tests/test_delivery_flow_e2e.py","status":"M"}],"head":"796d9377f2f8a497ddf807da3cadfdae3cf6ba2d","repository_distribution":{"longest_comment_block":{"count":272,"max":142,"median":"2/1","p90":11},"ratio":{"count":272,"max":"170/161","median":"3267/304951","p90":"17/264"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: no managed probe ran (the guide routes this test's mutations to scratch clones); the three scratch-clone controls and the source mutant each reddened the sampled test. Card outcomes: 1 of 1 `verified`. Open refs: IV-01's citing card is verified, so this chain carries no open target IV. Product effects: IV-01's reading returns its target at `796d9377`, and its control at the guide base reads off target.

- ✅ **Implementation complete** — cumulative closure covers IMPL-1, the guide's only card; no target IV is open on this chain and all three global checks are PASS.

## Suggested CLAUDE.md Updates

### Pattern Clarifications
- End-to-end collect tests: a fixture's agent line that already lists a derived path (a `_2` shard) makes the test pass with the derivation disabled; name only what the rule derives from, and have the writer change the derived path inside the test (IMPL-1).

## Handoff
- Source: `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md`, `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950-impl-report-20261204-2115.md`, `none`
- Scope: `docs/impl-guides/pragmatic-review-report-v165-impl-guide-20261204-1950.md#IMPL-1`
- State: `verified`
- Evidence: `796d9377f2f8a497ddf807da3cadfdae3cf6ba2d` and `python3 tools/concurrent_test_run.py` (reused from `aa61bfbfb9597c1c430ec67da120beb682006f86`, 6826/6826)
- Next: `none`
