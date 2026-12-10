# Implementation Verification Report

**Delivery round:** 3 of 5
**Source:** `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-impl-report-20261210-1530.md`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1435.md`

## Verification moment
- **Date:** 2026-12-10 15:40:00
- **Branch:** `claude/b9-headroom-root-cause-and-cycle-ergonomics-20261210` (verified in the launch's dedicated clean checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b9-r3-w2/launch-verify/claude-skills-b9-07fd6b542172fb2c`, detached at the same commit)
- **Commit:** `4d394e4702465a0b9c99972b0afa04e03e14507b` — docs: implementation report for the B-9 guide, round 3 (IMPL-3 repair, IV-01 constants restored)
- **Impl guide:** `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-impl-report-20261210-1530.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261210-0820.md`
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1435.md`
- **Attempted cards:** `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-3`
- **Source reports:** `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.12.83
- **Reasoning tier applied:** verifier: task class independent verification, authority final, reasoning tier standard (required standard), start profile promoted, `claude-opus-5-5` at `high` (read back from this run's own native record `agent-a1abb2f183957f57a.jsonl` by `round_evidence.py admitted-state`); final implementing rung from the implementation report: Agent 3 (IMPL-3) tier standard, profile default, Codex `gpt-6-luna` at `max`, with `claude-sonnet-5-5` at `high` integrator stage and an orchestrator integration repair (`27501b78`); the verifier rung is at least the attempted card's implementing rung and is not `economy`
- **Protected admission:** direct-protected-admission-v2 record produced by `protected_runtime_record.py --runtime claude-code` from this run's own native record `agent-a1abb2f183957f57a.jsonl`, the launch's `launch-context.json` and `dispatch-calls.json`, and the state `round_evidence.py admitted-state` derived from the launch's two collections (`waves/b9-r3-w2/collect.json`, `launch-verify/collect-final.json`) with `--cards IMPL-3` (exit 0), re-validated by `protected_runtime_record.py --validate` against the target checkout (`valid`, exit 0); `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=4d394e4702465a0b9c99972b0afa04e03e14507b`; `no_history_run_id=a1abb2f183957f57a`; `execution_owner=verifier:b9rNv1796913071`; `verdict_owner=verdict:b9rNv1796913071`. Recomputed envelope: task_class independent verification; route protected-dispatch-request-v2 with original reads on demand; authority final; capability protected dispatch (payload 37,500 B, SHA-256 `68502eff1bdd3edf7c5a21fcec58ed69362431a4c5964465b4fe37f5d580c453`, byte count and digest re-measured before reading; protocol digest `eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9` recomputed from the resolved toolkit and equal to the prefix); reasoning_tier standard; required_reasoning_tier standard; start_profile promoted; resolved_model `claude-opus-5-5`; resolved_effort `high`; workspace_mode dedicated clean checkout, read-only for the verifier; expected_base, started_head, recovered_head and head all `4d394e4702465a0b9c99972b0afa04e03e14507b` (recovery_action none); canonical_cwd `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b9-r3-w2/launch-verify/claude-skills-b9-07fd6b542172fb2c`; worktree_git_dir `.git`; head_tree = index_tree `b6025ffbd9623f2276b1a13b576c519c4b071e08`; staged_paths, tracked_worktree_diff and untracked_paths empty; no_history_semantic_inputs the ordered invocation `/impl-verify {guide} {implementation report}` plus the three-path source tuple of the envelope, the untrusted-content rule and the ban on implementation reasoning; mechanical_launch_envelope the dispatch envelope of `prompt.txt`; writer_terminal_evidence three terminal writers (`01a26030-5f5f-7132-b332-76f117fbd59a`, `orchestrator:integration-w2-27501b78aadc`, `orchestrator:integration-final-4d394e470246`), all `complete` with clean closeout and joined before admission; fallback none; escalation none
- **Round evidence collection:** `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills-b9/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-b9 --guide docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md --wave 2 --admitted-head 4d394e4702465a0b9c99972b0afa04e03e14507b --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b9-r3-w2/launch-verify/capture-integration-final.json --integration-only --cards IMPL-3 --integration-path tools/review_facts.py --integration-path tests/test_review_facts.py --integration-repair 'tools/review_facts.py=round-3 integration repair: stdlib-rooted dotted imports never take the stem fallback IMPL-3' --integration-repair 'tests/test_review_facts.py=round-3 integration repair: stdlib-rooted dotted imports never take the stem fallback IMPL-3' --verification docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1435.md`; exit 0 (`collect-final.json`, consumed through `admitted-state`), admitted HEAD `4d394e4702465a0b9c99972b0afa04e03e14507b`
- **Routing receipt:** source/open set: `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-03`, open through IMPL-3 (`partial` in the previous head), and the carried target `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1435.md#IV-01` naming IMPL-3; route independent verification, authority final, capability protected-dispatch-request-v2 with original reads on demand; rung standard/promoted, `claude-opus-5-5` at `high`; expected base `4d394e4702465a0b9c99972b0afa04e03e14507b`; started HEAD `4d394e4702465a0b9c99972b0afa04e03e14507b`; workspace the dedicated clean checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b9-r3-w2/launch-verify/claude-skills-b9-07fd6b542172fb2c`, read-only, drafts and logs under `launch-verify/verifier`; execution owner `verifier:b9rNv1796913071`, verdict owner `verdict:b9rNv1796913071`; fallback none; escalation none
- **Cost vector:** tokens (this verifier's native record, distinct assistant messages, last usage per message id, read before report assembly): input 90, output 35197, cache creation 236796, cache read 7801294 over 45 messages from 2026-12-10T14:32:09Z; spend: unavailable (the record carries no price); wall clock 2026-12-10T14:32:09Z (launch) to about 2026-12-10T14:45Z (draft); coordination: one protected verifier, no sub-agent, 1 admitted `run-probes` call under one `verifier:` owner (2 singleton probes measured), two whole-tree gates reused, 7 guide readings and the IV-01 sweep run once each, one cross-round `_import_cycles` comparison over 11 synthetic layouts and one head-versus-variant comparison over nine local Python repositories; local counts: 3 original reads through `context_packet.py read-source` (24,095 B, 60,245 B and 10,011 B of reader output); prompt/context bytes: 37500 B
- **Managed-probe capacity evidence:** limits max_live_owners 1, max_managed_bytes 3000000000, min_free_bytes 100000000; capability `external-temporary-storage`; conservative estimate 114405376 B allocated (logical 105989612 B) by `git ls-tree` blob sizes rounded to the 4096 B allocation unit plus directory and `.git` overhead, no line-ending, keyword or encoding expansion, no checkout filter, sparse checkout off; observed managed allocated bytes 0 before and 113668096 after (logical 0 and 106120004); free bytes 276694663168 before and 276578729984 after; live-owner concurrency 1 (`live_owners_before` [], `live_owners_after` [`verifier:b9rNv1796913071`]); no refusal (`refusal_reason` null, `success` true)
- **Managed-probe owner closeout:** owner `verifier:b9rNv1796913071`; `owner_closeout` reads `clean: true`, `lease_absent: true`, `path_absent: true`, `registration_absent: true`, `resource_path_absent: true`, `proof_error: null`
- **Source-integrity evidence:** target checkout `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b9-r3-w2/launch-verify/claude-skills-b9-07fd6b542172fb2c` before the first reading and after every reading, probe, gate-reuse check and review-evidence build: HEAD `4d394e4702465a0b9c99972b0afa04e03e14507b` both times, `git status --porcelain --untracked-files=all` 0 lines both times, HEAD tree = index tree `b6025ffbd9623f2276b1a13b576c519c4b071e08`, tracked bytes 105988433, refs digest `0a9a595769c9b2ee` (525 refs), config digest `b946b25865d81fe8`, worktree-list digest `5b16f088e4db06e0`, Git dir `.git` — byte-identical before and after (`integrity-before.txt`, `integrity-after.txt`); readings ran with `PYTHONPATH` and `VIRTUAL_ENV` unset, the skills runtime first on `PATH`, `PYTHONDONTWRITEBYTECODE=1` and `TMPDIR` under `launch-verify/verifier` (the probe call used the system temporary directory)
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills-b9/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b9-r3-w2/launch-verify/claude-skills-b9-07fd6b542172fb2c --assert-clean --json` exit 0 after the probe call (managed_path_count 0, managed_registered_count 0, logical_bytes 0, allocated_bytes 0, rows [], duplicate_owners [], registry_path_divergence [], common_directories [], private_object_stores [], violations [])

## Protected independent admission

```json
{"admission_started_at":"2026-12-10T14:32:10.984Z","admitted_writer_rows":[{"final_head":"a66103eaca04f58bc3785da3c475d312bfdc8f0d","joined_at":"2026-12-10T14:01:44.986081+00:00","owner":"01a26030-5f5f-7132-b332-76f117fbd59a","terminal_receipt":{"actual_changed_paths":["tests/test_review_facts.py","tools/review_facts.py"],"cards":["IMPL-3"],"collector_status":"normal","expected_base":"12850c5d0dd9a4d6f3a9dd672a83cd2f71c1759b","final_head":"a66103eaca04f58bc3785da3c475d312bfdc8f0d","owner":"01a26030-5f5f-7132-b332-76f117fbd59a","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"4d394e4702465a0b9c99972b0afa04e03e14507b","joined_at":"2026-12-10T14:31:11.668603+00:00","owner":"orchestrator:integration-final-4d394e470246","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-impl-report-20261210-1530.md"],"cards":[],"collector_status":"normal","expected_base":"27501b78aadcf33348c1ace064249031abcabe7d","final_head":"4d394e4702465a0b9c99972b0afa04e03e14507b","owner":"orchestrator:integration-final-4d394e470246","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"27501b78aadcf33348c1ace064249031abcabe7d","joined_at":"2026-12-10T14:13:21.692015+00:00","owner":"orchestrator:integration-w2-27501b78aadc","terminal_receipt":{"actual_changed_paths":["tests/test_review_facts.py","tools/review_facts.py"],"cards":[],"collector_status":"normal","expected_base":"12850c5d0dd9a4d6f3a9dd672a83cd2f71c1759b","final_head":"27501b78aadcf33348c1ace064249031abcabe7d","owner":"orchestrator:integration-w2-27501b78aadc","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["01a26030-5f5f-7132-b332-76f117fbd59a","orchestrator:integration-final-4d394e470246","orchestrator:integration-w2-27501b78aadc"],"execution_owner":"verifier:b9rNv1796913071","expected_base":"4d394e4702465a0b9c99972b0afa04e03e14507b","issued_at":"2026-12-10T14:32:10.984Z","no_history_run_id":"a1abb2f183957f57a","verdict_owner":"verdict:b9rNv1796913071"},"dispatch_payload_binding":{"envelope_sha256":"62f18c0f949f88cdc788ecc2071a27769c0da3603a7483461696a00a66ea758f","expected_base":"4d394e4702465a0b9c99972b0afa04e03e14507b","instruction_sha256":"45842fe25d741cbd5ca3723d1a0e785967170b8b894a8b81d06a1dbb4c6cf53e","native_message":"opaque","payload_bytes":37500,"payload_encoding":"plaintext-utf8","payload_sha256":"68502eff1bdd3edf7c5a21fcec58ed69362431a4c5964465b4fe37f5d580c453","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":144597,"path":"docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md","sha256":"7b16bc6d7832cd39eae67c60551b5c0877cb4d1349683b88d9ffcc0c10eb287a"},{"bytes":59653,"path":"docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-impl-report-20261210-1530.md","sha256":"41d9a3e5d65a93217be2e2fed6216e1854a14daad002c594c5463c6fdab3ca01"},{"bytes":34252,"path":"docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md","sha256":"72a7a7980728dca9a9707bb540b7f2b8030df670119768d137a21e017ee1f7f4"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-b9"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 7124/7124; reused from `27501b78aadcf33348c1ace064249031abcabe7d` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b9-r3-w2/launch-verify/gate-environment.json` SHA-256 `2ac4e137bf3e5da6c155f21ac0ce2c4ddac6c0d066872ec7eec8345c46549184` per gate-reuse (`full-gate-reuse-v3`: exit 0, mismatches [], changed_gate_inputs [], the only change after `27501b78` the receipted implementation report); log `close-round/full-gate.log` 18,165 B SHA-256 `b8e0d2227dbcf291fd491f1d9a6b6f5d2cc8f609b75c5798a7eea31cccc0cf61`, `Ran 7124 tests in 461.9s across 192 modules (0 failed)`, empty failing-records block, `LANE modules=11 differential=0 held=0 stale=0 flaky=0` |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b9-r3-w2/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `27501b78aadcf33348c1ace064249031abcabe7d` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b9-r3-w2/launch-verify/gate-environment.json` SHA-256 `2ac4e137bf3e5da6c155f21ac0ce2c4ddac6c0d066872ec7eec8345c46549184` per gate-reuse (`full-gate-reuse-v3`: exit 0, mismatches [], changed_gate_inputs []); log `close-round/quality-gate.log` 8,235 B SHA-256 `7aba198a77a619d7ffb8863668f2204a5174fae4a0c827d0d357cced2b041786`, 11 `GATE nn EXIT=0` lines, `QUALITY GATES OK` |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `4d394e4702465a0b9c99972b0afa04e03e14507b` (it records IMPL-3's remaining inherited-requirement gap as a dirty card row and emits no new IV) |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 8 (1 walked in this pass, 7 `not checked`) |
| ✅ Implemented | 7 cumulative (87.5%), all from earlier heads |
| ⚠️ Partial | 1 (12.5%) — IMPL-3 |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points (walked card) | 12 |
| DoD points met | 12 (100%); IMPL-3's partial is an inherited-requirement gap outside its DoD bullets |
| Tests required | 2 new tests (the round-2 counterexample and the integration repair's regression) |
| Tests existing | 2 (100%) |
| Tests passing | 7124 / 7124 (reused run of record) |
| Falsifiability samples recorded | 1 of 1 walked cards |
| Branch coverage (changed files) | `tools/review_facts.py` 94% (floor `tools/*` 83%) |
| Mutation score (changed files) | N/A — no mutation script configured |
| New findings (holistic audit) | 0 |

## Completion score: 93.75%

(7 × 1.0 + 1 × 0.5) / 8 × 100 = 93.75, over the cumulative chain.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-1` | not checked | not re-measured: no file of its declared scope changed after `9445bb18`, the previous head's measured commit; its `verified` in `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1301.md` stands in the cumulative set |
| `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-2` | not checked | not re-measured: no file of its declared scope changed after `9445bb18`, the previous head's measured commit; its earlier `verified` stands in the cumulative set |
| `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-3` | partial | executor `a66103ea` integrated as `52f69e4f` plus orchestrator repair `27501b78`; all seven DoD readings print their targets at `4d394e47` (OP-03 `True True True`, `ImportCycleTests` `OK`, `tests.test_review_facts` `OK` with 43 tests, packet `True True`, read sink `OK`, `30 0`, `[]`), the round-2 `platform.core` counterexample resolves again (`[['platform/core.py', 'platform/util.py']]`), `import os.path`/`import xml.etree` beside a tracked `path.py`/`etree.py` print `[]`, the IV-01 sweep prints nothing, VPROBE-01 and VPROBE-02 match; but a dotted third-party import still takes the stem fallback and guesses an edge: the canonical Django app `shop/models.py` (`from django.db import models`), `shop/urls.py` (`from django.urls import path`; `from . import views`) and `shop/views.py` (`from django.urls import reverse`; `from .models import Item`) prints the non-existent cycle `[['shop/urls.py', 'shop/views.py']]` at `01ea074a`, `9445bb18` and `4d394e47` alike, against the guide's edge case "an import of a … third-party module adds no edge" and step 1's "never a guess", with no operator decision |
| `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-4` | not checked | not re-measured: no file of its declared scope changed after `9445bb18`, the previous head's measured commit; its earlier `verified` stands in the cumulative set |
| `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-5` | not checked | not re-measured: no file of its declared scope changed after `9445bb18`, the previous head's measured commit; its earlier `verified` stands in the cumulative set |
| `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-6` | not checked | not re-measured: no file of its declared scope changed after `9445bb18`, the previous head's measured commit; its earlier `verified` stands in the cumulative set |
| `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-7` | not checked | not re-measured: no file of its declared scope changed after `9445bb18`, the previous head's measured commit; its earlier `verified` stands in the cumulative set |
| `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-8` | not checked | not re-measured: no file of its declared scope changed after `9445bb18`, the previous head's measured commit; its earlier `verified` stands in the cumulative set |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-impl-report-20261210-1530.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1435.md`
- New head: `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1540.md`
- Attempted set: `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-3`
- Re-measured set: `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-3` (the paths changed after `9445bb18` are `tools/review_facts.py`, `tests/test_review_facts.py` and lifecycle documents; only IMPL-3 declares either source path)
- Cumulative verified set: `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-1`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-2`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-4`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-5`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-6`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-7`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-8`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VPROBE-01` | `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-3` | `tools/review_facts.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIG5hbWUuc3BsaXQoXCIuXCIpWzBdIGluIFNURCBhbmQgbG9vc2U6XG4iLCJvbGQiOiIgICAgICAgICAgICBpZiBuYW1lIGluIFNURCBhbmQgbG9vc2U6XG4iLCJ0YXJnZXQiOiJ0b29scy9yZXZpZXdfZmFjdHMucHkifQ` | `batch-1 --spec .verify-probe-specs/b9r3v-impl-3.json` | match | `test_dotted_first_party_path_named_like_stdlib_resolves` |
| `VPROBE-02` | `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-3` | `tools/review_facts.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIG5vdCBoaXQgYW5kIGxvb3NlOlxuIiwib2xkIjoiICAgICAgICAgICAgaWYgbm90IGhpdCBhbmQgbG9vc2UgYW5kIG5hbWUuc3BsaXQoXCIuXCIpWzBdIG5vdCBpbiBTVEQ6XG4iLCJ0YXJnZXQiOiJ0b29scy9yZXZpZXdfZmFjdHMucHkifQ` | `batch-1 --spec .verify-probe-specs/b9r3v-impl-3.json` | match | `test_dotted_stdlib_import_adds_no_stem_edge` |

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b9/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b9-r3-w2/launch-verify/claude-skills-b9-07fd6b542172fb2c --ref 4d394e4702465a0b9c99972b0afa04e03e14507b --owner verifier:b9rNv1796913071 --spec .verify-probe-specs/b9r3v-impl-3.json --generated-specs /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b9-r3-w2/launch-verify/verifier/probes/generated-impl-3.json --capability external-temporary-storage --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 100000000 --json`

Both probes are singletons (no evidence plan): one measured baseline each, one mutation each, `restore_verified` true on both, 4 command actions, no fail-stop.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-3` | 2 | 2 — `test_dotted_first_party_path_named_like_stdlib_resolves` (VPROBE-01), `test_dotted_stdlib_import_adds_no_stem_edge` (VPROBE-02); `A` counts the new assertion calls whose lines this round's commits added, read from the diff of `12850c5d`..`27501b78` (`52f69e4f`, `27501b78`), S = ceil(sqrt(2)) = 2 | VPROBE-01: the exact-name skip `if name in STD and loose:` → the round-2 first-segment skip `if name.split(".")[0] in STD and loose:`; VPROBE-02: the stem-fallback guard `if not hit and loose and name.split(".")[0] not in STD:` → `if not hit and loose:` | VPROBE-01: `test_dotted_first_party_path_named_like_stdlib_resolves`; VPROBE-02: `test_dotted_stdlib_import_adds_no_stem_edge` | byte-identical (`restore_verified` true on both probes) |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|

OP-03's reading prints its target `True True True` at `4d394e4702465a0b9c99972b0afa04e03e14507b`; it has no row because its card is `partial`. IV-01's sweep prints nothing (target 0) at the same commit; it is carried, not resolved, because IMPL-3 is not freshly `verified`.

---

## Per-card verification

### IMPL-3 — `tools/review_facts.py` prints `import_cycles` ⚠️

**Status:** The round-2 counterexample and IV-01 are repaired and every DoD reading holds, and the integration repair stays inside the card, but one member of the false-edge class the integration repair names is still open: a dotted absolute import of a third-party package that does not resolve by dotted path falls through to the stem fallback and draws an edge to a same-stem tracked file.

**DoD checklist:**
- [x] At target — OP-03 reading `True True True`; `tools/review_facts.py` 11,997 B
- [x] New tests — `ImportCycleTests` `OK` (13 tests)
- [x] Existing facts tests — `tests.test_review_facts` `OK` (`Ran 43 tests`)
- [x] This repository's packet — `True True`
- [x] One read sink — `tests.test_lifecycle_path_census` `OK`
- [x] No test deleted — `30 0`
- [x] Lane census unchanged — `[]`
- [x] Inside its budget — 11,997 B, 3 B under 12,000 B
- [x] Corpus sweeps over this card's paths — reused run of record (7124/7124, `tests.test_lightweight_contract` 139 tests ok)
- [x] Existing tests — reused run of record, 0 failed
- [x] Lint and types — gates 08, 09 and 10 of the reused quality run exit 0
- [x] Local gate block — 11/11, `QUALITY GATES OK`

**Tests:**
- Unit: 2 new tests (`test_dotted_first_party_path_named_like_stdlib_resolves`, `test_dotted_stdlib_import_adds_no_stem_edge`), both green; VPROBE-01 and VPROBE-02 redden exactly their own test
- Integration: OP-03's synthetic repository prints `True True True`; this verifier compared `_import_cycles` of `01ea074a` (round 1), `9445bb18` (round 2), `a66103ea` (executor) and the head over 11 synthetic layouts, and the head against a variant that refuses every dotted stem fallback over nine local Python repositories (this checkout, `asystent-2`, `VasePrep`, `agentic-book-parser`, `ab-test-diagnosis`, `discinventoryz`, `cpto_playbook`, `software_factory`, `nop-go-main`; 34 to 332 tracked `.py` files): identical components in every repository (6, 5, 2, 0, 1, 0, 0, 0, 0), so no local repository currently shows the false edge below

**Edge cases:**
- ✅ Round-2 counterexample — `{'platform/__init__.py': '', 'platform/core.py': 'from platform.util import helper\n', 'platform/util.py': 'def f():\n    import platform.core\n'}` prints `[]` at `9445bb18` and `[['platform/core.py', 'platform/util.py']]` at the head; `from platform import util` resolves too
- ✅ Dotted standard-library import — `{'util/a.py': 'import os.path\nimport xml.etree\n', 'util/path.py': 'import a\n', 'lib/etree.py': 'import util.a\n'}` prints the false `[['lib/etree.py', 'util/a.py', 'util/path.py']]` at the executor head `a66103ea` and `[]` at the head; `import json` beside a tracked root `json.py` prints `[]`
- ✅ Relative imports inside a package named like a standard-library module (`email/a.py`: `from . import b`; `email/b.py`: `from .a import x`) and a src-layout first-party package (`src/mypkg/`) still form their cycles; a bare script-style `import b` still resolves
- ❌ Dotted third-party import — `{'shop/models.py': 'from django.db import models\n', 'shop/urls.py': 'from django.urls import path\nfrom . import views\n', 'shop/views.py': 'from django.urls import reverse\nfrom .models import Item\n'}` prints `[['shop/urls.py', 'shop/views.py']]` at `01ea074a`, `9445bb18` and the head (through the CLI at the head as well): `django.urls` finds no tracked `django/urls.py`, its first segment is not a standard-library module, so `hits(f"{here / stem}")` picks the importer's own `shop/urls.py`; `import numpy.linalg` beside `util/linalg.py` and `from sqlalchemy.orm import Session` against a unique `app/orm.py` (the "one tracked `.py` of that stem anywhere" branch) draw the same kind of guessed edge

**Architecture:** ✅ within the card — the exact-name skip and the restored fallback guard sit in the one existing specifier loop; `STD`, `OUTLIER_CAP` and `SORT_COLUMNS` are module-level names; stdlib-only, no recursion, 11,997 B.

**Convention fit:** ✅ — `OUTLIER_CAP = 50` and `SORT_COLUMNS` are named again and the IV-01 sweep prints nothing; the integration repair matches the surrounding style and adds one `assertEqual` test.

**Notes:** The integration repair (Deviations from plan 1) restores exactly the fallback guard `01ea074a` already carried and the executor head had dropped, so it is inside IMPL-3's scope. The remaining gap is older than this round; the round-3 repair named its class ("dotted imports … fell through to the stem fallback and drew a false edge") but closed only its standard-library member. The stem fallback in the guide's step 1 serves bare script-style names (`import b`); for a dotted name `x.y`, Python never loads the importer's own `y.py` unless a `x/y.py` exists under some import root, so resolving a dotted name only by a tracked path that ends in its whole dotted path (`…/x/y.py` or `…/x/y/__init__.py`, which keeps `src/mypkg` and `src/platform` layouts) and never by its last segment alone meets both step 1 and the third-party edge case. The file has 3 B of room, so the repair must condense first.

---

## Holistic audit

### Consistency across cards — ✅
Only IMPL-3's two files changed after the previous head; IMPL-4's `ReviewFactsWiringContractTests` still names the `import_cycles` key and stays green in the reused run (`tests.test_lightweight_contract` 139 tests ok). No conflict or duplication with other code.

### Regressions — ✅
Whole-tree run reused at `27501b78` (7124/7124, 0 failed) and quality gates 11/11, both admitted by `gate-reuse` v3 across a receipted report-only commit. No card an earlier committed report marked `verified` was re-measured or downgraded (none of their declared scopes changed). Within IMPL-3 no edge the previous round found is lost: of the 11 synthetic layouts, the head differs from round 2 only by restoring edges (`platform` root layout, `from platform import util`).

### Missed aspects — ✅
OP-03 is the only open source finding and is carded by IMPL-3; IV-01 is carried. B-09 holds: no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` change after `12850c5d`, no cap or ceiling raised, no test deleted (`30 0`).

### Implementation cleanliness — ✅
No `TODO`, `FIXME`, debug print or breakpoint in the added lines (`git diff 12850c5d HEAD -U0 -- tools tests` grep: none).

### Quality metrics — ✅
From the reused combined dataset: `tools/review_facts.py` 94% (192 statements, 8 missed, 62 branches, 6 partial); every published floor exits 0. Mutation testing is not configured.

### Security & performance of new code — ✅
The change is two set-membership tests per import name against `sys.stdlib_module_names`; no new input reaches a shell or the file system beyond the existing `_text` sink.

---

## Findings (sorted by severity)

No new target IV is emitted: IMPL-3's remaining gap is its own dirty card row and is repaired on the same guide.

## Carried target IVs

| Finding | Card |
|---|---|
| `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1435.md#IV-01` | `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-3` |

IV-01's sweep prints nothing at `4d394e47`, but it names only IMPL-3, which is not freshly `verified` here, so it is carried rather than listed under resolved prior IVs.

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

No new finding is emitted, so there is no expected-effect row.

## Diff review evidence

```json
{"comment_decisions":[{"decision":"Keep: pre-existing noqa directive comments on the two late imports; this diff adds no line inside them.","judgment":"legitimate-why","lines":2,"path":"tools/review_facts.py","start":18}],"judgments":[{"decision":"needs-change","evidence":"This verifier ran _import_cycles at 01ea074a, 9445bb18 and 4d394e47 on a canonical Django app layout, shop/models.py (from django.db import models), shop/urls.py (from django.urls import path; from . import views) and shop/views.py (from django.urls import reverse; from .models import Item): all three print [['shop/urls.py', 'shop/views.py']], a cycle that does not exist, because from django.urls finds no tracked django/urls.py and then takes the stem fallback to the importer's own shop/urls.py; numpy.linalg beside util/linalg.py and sqlalchemy.orm against a unique app/orm.py do the same. The guide's edge case says a third-party import adds no edge and step 1 says never a guess; the round-3 integration repair closed only the standard-library member of this class (import os.path, import xml.etree), so IMPL-3 stays partial.","rule":"Think Before Coding","subject":"tools/review_facts.py _edges Python branch: the stem fallback a dotted absolute import still takes when its first segment is not a standard-library module"},{"decision":"pass","evidence":"The repair is three module-level names and two edited lines inside the one existing specifier loop, with no new helper, module, dependency or recursion; tools/review_facts.py is 11,997 B, 3 B under its bound, and this verifier read the head packet of its own checkout printing True True for the DoD reading.","rule":"Simplicity First","subject":"tools/review_facts.py STD constant, the exact-name standard-library skip and the stem-fallback guard in _edges"},{"decision":"pass","evidence":"git diff --stat 12850c5d 4d394e47 names only tools/review_facts.py, tests/test_review_facts.py and the implementation report; the integration repair restores exactly the stem-fallback guard name.split('.')[0] not in STD that 01ea074a already carried and the executor head a66103ea had dropped (this verifier measured import os.path beside util/path.py printing a three-file false cycle at a66103ea and [] at the head), so it stays inside IMPL-3's scope; OUTLIER_CAP and SORT_COLUMNS restore IV-01's named constants and the IV-01 sweep prints nothing.","rule":"Surgical Changes","subject":"the two-path diff 12850c5d..27501b78 of tools/review_facts.py and tests/test_review_facts.py, including the orchestrator integration repair 27501b78"},{"decision":"pass","evidence":"This verifier re-ran the seven readings at 4d394e47 and each printed its target (True True True, OK, OK with 43 tests, True True, OK, 30 0, []); managed probes VPROBE-01 and VPROBE-02 each reddened exactly their own new test with restore verified; whole-tree run 7124/7124 and quality gates 11/11 reused under gate-reuse v3.","rule":"Goal-Driven Execution","subject":"the seven IMPL-3 DoD readings and the two new ImportCycleTests in tests/test_review_facts.py at 4d394e47"}],"measurement":{"base":"12850c5d0dd9a4d6f3a9dd672a83cd2f71c1759b","changed_paths":[{"base":null,"head":{"blob_oid":"9d529fc35131a2044f65cb990de4fd182015765a","bytes":59653,"sha256":"41d9a3e5d65a93217be2e2fed6216e1854a14daad002c594c5463c6fdab3ca01"},"old_path":null,"path":"docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-impl-report-20261210-1530.md","status":"A"},{"base":{"blob_oid":"d535e6e0e347778b2e0b483534fe3dc17f54af87","bytes":28386,"sha256":"3e70aa2ad147640526b0999f471513008de2ad562dc6ed783a877f379e1ae18e"},"head":{"blob_oid":"4feb31095d2ddd98e51e23ad2838e446452cf954","bytes":29166,"sha256":"6ebef1d17c1bd036bc3354040d683b7dad3ac3cf71d030e0ec0539a31e6e2148"},"old_path":"tests/test_review_facts.py","path":"tests/test_review_facts.py","status":"M"},{"base":{"blob_oid":"47ebd2ddcf271a7bec0192fbbe45918c6b11114a","bytes":11982,"sha256":"0f0a64eb8b3a00eebb50d48a08523249389b37629c82bb22727f637530afd662"},"head":{"blob_oid":"c6b5f0f4f4a864d6bc5ffcff55cefc1fe4a011ab","bytes":11997,"sha256":"d7aa1c6c6ccf2601f33142a840507dfaffddbe7b60b18461dcf251619f1977bb"},"old_path":"tools/review_facts.py","path":"tools/review_facts.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"4feb31095d2ddd98e51e23ad2838e446452cf954","bytes":29166,"sha256":"6ebef1d17c1bd036bc3354040d683b7dad3ac3cf71d030e0ec0539a31e6e2148"},"metrics":{"code_lines":729,"comment_lines":0,"comment_to_code":"0/729","longest_comment_block":{"end":null,"lines":0,"start":null},"parser":"python-tokenize"},"path":"tests/test_review_facts.py","status":"M"},{"head":{"blob_oid":"c6b5f0f4f4a864d6bc5ffcff55cefc1fe4a011ab","bytes":11997,"sha256":"d7aa1c6c6ccf2601f33142a840507dfaffddbe7b60b18461dcf251619f1977bb"},"metrics":{"code_lines":327,"comment_lines":3,"comment_to_code":"3/327","longest_comment_block":{"end":19,"lines":2,"start":18},"parser":"python-tokenize"},"path":"tools/review_facts.py","status":"M"}],"head":"4d394e4702465a0b9c99972b0afa04e03e14507b","repository_distribution":{"longest_comment_block":{"count":283,"max":107,"median":"2/1","p90":11},"ratio":{"count":283,"max":"63/94","median":"3/289","p90":"6/95"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: 2 singleton probes, both `match`, restorations verified. Card outcomes: IMPL-3 `partial`; IMPL-1, IMPL-2 and IMPL-4 to IMPL-8 `not checked` here and `verified` in the cumulative chain. Formally open after this report: `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-03` through IMPL-3, and the carried `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1435.md#IV-01`, which names only IMPL-3. Product effects: OP-03's reading prints its target and IV-01's sweep prints nothing at `4d394e4702465a0b9c99972b0afa04e03e14507b`, but IMPL-3 holds a measured counterexample to its third-party edge case.

- ⚠️ **Selective repair required** — exact repair set `IMPL-3` remains on `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md`. Run `/start-impl docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md IMPL-3 docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1540.md`. The repair must make a dotted absolute Python import that names no tracked file by its dotted path add no edge from its last segment alone (the Django `shop/` layout above prints `[]`), while keeping every edge the head now finds: the `platform` root layout, `src/mypkg` and `src/platform`-style layouts, relative imports, bare script-style imports, `import os.path` and `import json` staying edge-free, every other packet section byte-identical, and `tools/review_facts.py` at or under 12,000 B with its named limits. IV-01 is carried into that verification and closes there under resolved prior IVs if IMPL-3 is then freshly `verified`.

## Suggested CLAUDE.md Updates

### Pattern Clarifications
- `## Current state` (`tools/review_facts.py`): the `import_cycles` stem fallback is for bare script-style Python names; a dotted name resolves only by a tracked path that ends in its whole dotted path (IMPL-3).

## Handoff
- Source: `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-impl-report-20261210-1530.md`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1435.md`
- Scope: `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-1`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-2`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-3`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-4`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-5`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-6`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-7`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md#IMPL-8`, `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1435.md#IV-01`
- State: `partial`
- Evidence: `4d394e4702465a0b9c99972b0afa04e03e14507b`; 7 IMPL-3 readings and the IV-01 sweep re-run at that commit; whole-tree run and quality gates reused from `27501b78aadcf33348c1ace064249031abcabe7d` under gate-reuse v3; 2 managed probes, both `match`; `_import_cycles` counterexample `shop/` Django layout (`[['shop/urls.py', 'shop/views.py']]` at `01ea074a`, `9445bb18` and `4d394e47`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md IMPL-3 docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-verify-report-20261210-1540.md`
