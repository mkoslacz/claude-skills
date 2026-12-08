# Implementation Verification Report

**Delivery round:** 2 of 5
**Source:** `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md`, `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-impl-report-20261208-1026.md`, `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md`

## Verification moment
- **Date:** 2026-12-08 10:41:00
- **Branch:** `claude/gate-routing-wave-speedup-20261208` (verified in the dedicated clean checkout `waves/grws-r2-w1/verify-target`, detached at the same commit)
- **Commit:** `88e3696cd3acb6789ce462b3768e049b671e53eb` — docs: report the gate-routing-wave-speedup delivery round 2 (IMPL-2 repaired: cumulative accounting selection; 6861 tests green)
- **Impl guide:** `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md`
- **Implementation report:** `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-impl-report-20261208-1026.md`
- **Goal doc:** `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261208-0811.md`
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md`
- **Attempted cards:** `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-2`
- **Source reports:** `docs/audits/operator-findings-20261208-0317-gate-routing-wave-speedup.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 16.12.76
- **Reasoning tier applied:** verifier: task class independent verification, authority final, reasoning tier standard (required standard), start profile promoted, `claude-opus-5-5` at `high` (read back from this run's own native record `agent-a47f0bf08b7fc4b5d.jsonl` by `round_evidence.py admitted-state`); final implementing rung from the implementation report: Agent 2 (IMPL-2) tier standard, profile default, `claude-sonnet-5-5` at `high`. The verifier rung is at least the implementing rung of the attempted card
- **Protected admission:** direct-protected-admission-v2 record produced by `protected_runtime_record.py --runtime claude-code --native agent-a47f0bf08b7fc4b5d.jsonl --state state.json --launch-context launch-context.json --dispatch-calls dispatch-calls.json` (exit 0) from the state `round_evidence.py admitted-state --cards IMPL-2 --runtime claude-code --orchestrator-runtime claude-code` derived (exit 0) from the launch's two ordered collections (`grws-r2-w1/collect.json`, `launch-verify/collect-final.json`), re-validated by `protected_runtime_record.py --validate admission.json --root <target checkout>` (`valid`); `resolved_model=claude-opus-5-5`; `resolved_effort=high`; `expected_base=88e3696cd3acb6789ce462b3768e049b671e53eb`; `no_history_run_id=a47f0bf08b7fc4b5d`; `execution_owner=verifier:grws-v2-9c6deab3`; `verdict_owner=verdict:grws-v2-9c6deab3`. Recomputed envelope: task_class independent verification; route protected-dispatch-request-v2; authority final; capability original reads on demand, read-only on the target checkout; reasoning_tier standard, required_reasoning_tier standard, start_profile promoted; resolved_model `claude-opus-5-5`, resolved_effort `high`; workspace_mode the dedicated clean checkout, read-only, drafts and logs under the verifier scratch; expected_base = started_head = head `88e3696cd3acb6789ce462b3768e049b671e53eb`, recovery_action none; canonical_cwd `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/grws-r2-w1/verify-target`; worktree_git_dir `/Users/botmateusz/workspaces/claude/claude-skills/.git/worktrees/verify-target1`; head_tree = index_tree `5444b14dbcf2177183f098a09910daab54cd90fc`; staged_paths, tracked_worktree_diff and untracked_paths empty; no_history_run_id `a47f0bf08b7fc4b5d`; no_history_semantic_inputs the payload's `/impl-verify` invocation and its ordered three-path source tuple (byte counts and digests re-validated by `read-source`, decision `full-read` for all three) plus the untrusted-content rule and the ban on implementation reasoning; mechanical_launch_envelope the payload's protected dispatch envelope (payload 37111 B, SHA-256 `da711d4f5f412ff72b5fea807f4967e83f57b1b80e23bf4f4e830ac5cffc71b6`, protocol SHA-256 `eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9` recomputed); writer_terminal_evidence the three admitted writer rows below, each terminal `complete` with clean closeout and joined before admission; fallback none; escalation none
- **Round evidence collection:** `/Users/botmateusz/.claude/skills-runtime/bin/python3 /Users/botmateusz/workspaces/claude/claude-skills-speedup/tools/round_evidence.py collect --root /Users/botmateusz/workspaces/claude/claude-skills-speedup --guide docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md --wave 1 --admitted-head 88e3696cd3acb6789ce462b3768e049b671e53eb --capture /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/grws-r2-w1/launch-verify/capture-integration-final.json --integration-only --cards IMPL-2 --verification docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md --attempt-context /Users/botmateusz/workspaces/claude/claude-skills-speedup/.plumbrule/tmp.noindex/waves/grws-r2/attempt-context.json` (launch step `collect`) exit 0, admitted HEAD `88e3696cd3acb6789ce462b3768e049b671e53eb`; merged with the wave collection `grws-r2-w1/collect.json`; this verifier's `round_evidence.py admitted-state` over both exited 0
- **Routing receipt:** source/open set: `docs/audits/operator-findings-20261208-0317-gate-routing-wave-speedup.md#OP-02` (IMPL-2; OP-01, OP-03 and OP-04 closed by `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md`); route independent verification, authority final, capability protected-dispatch-request-v2 with original reads on demand (guide, implementation report and source report read whole through `context_packet.py read-source`); rung standard/promoted, `claude-opus-5-5` at `high`; expected base `88e3696cd3acb6789ce462b3768e049b671e53eb`; started HEAD `88e3696cd3acb6789ce462b3768e049b671e53eb`; workspace the dedicated clean checkout, read-only, readings run in it with `PYTHONDONTWRITEBYTECODE=1` and temporary roots outside it; execution owner `verifier:grws-v2-9c6deab3`, verdict owner `verdict:grws-v2-9c6deab3`; fallback none; escalation none
- **Cost vector:** tokens (this verifier's native record read with `tools/delegation_usage.py` `read_agent` before report assembly): input 104, output 26,460, cache creation 245,089, cache read 8,887,163 over 51 messages from 2026-12-08T09:33:44Z; spend: unavailable (the record carries no price); wall clock 09:33:44Z (launch) to about 09:42Z (draft); coordination: one protected verifier, no sub-agent, one `run-probes` call under one `verifier:` owner (37.4 s), two gate-reuse comparisons, 0 whole-tree runs; local counts: 6 Definition-of-Done readings, 1 seven-variant accounting-selection reading; prompt/context bytes: 37111 B prompt, 179,362 B of original source tuple read
- **Managed-probe capacity evidence:** limits max_live_owners 2, max_managed_bytes 2000000000, min_free_bytes 1000000000; conservative estimate 108802048 B allocated (100,635,104 B logical) by `git ls-tree` blob sizes rounded to the 4096 B allocation unit plus directory and `.git` overhead, no filter, CRLF, ident or encoding expansion paths, sparse checkout off; observed managed allocated bytes 0 before and 108064768 after allocation; free bytes 276070588416 before and 275960578048 after; live-owner concurrency 1 (none before, this owner after); 2 probes in 1 spec: 2 match, 0 mismatch, 0 refused, 0 skipped; both restorations verified
- **Managed-probe owner closeout:** owner `verifier:grws-v2-9c6deab3`; the call's `owner_closeout` reads `clean: true`, `lease_absent: true`, `path_absent: true`, `registration_absent: true`, `resource_path_absent: true`, `proof_error: null`
- **Source-integrity evidence:** target checkout before the probe call and after it: HEAD `88e3696cd3acb6789ce462b3768e049b671e53eb`, HEAD tree = index tree `5444b14dbcf2177183f098a09910daab54cd90fc`, `git status --porcelain --untracked-files=all` 0 lines and `--ignored` 0 lines both times; refs digest (`git for-each-ref`, 624 refs) `f6f7fbcdaaddeec7`, config digest (`git config --list --show-origin`) `c74b9d4826c377a0`, worktree registry digest (`git worktree list --porcelain`) `fddef57b578ca5a1`, tracked-bytes digest (`git ls-files -z | xargs -0 cat`) `0b04afda3e32f5b4`, each identical before and after; every mutation ran in the managed worktree; readings created only temporary repositories outside the checkout
- **Final post-join global audit:** `TMPDIR=/private/tmp/claude-501/s/193120847042/scratchpad/ python3 /Users/botmateusz/workspaces/claude/claude-skills-speedup/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/grws-r2-w1/verify-target --assert-clean --json` exit 0 after the probe call (managed_path_count 0, managed_registered_count 0, logical_bytes 0, allocated_bytes 0, rows [], duplicate_owners [], registry_path_divergence [], common_directories [], private_object_stores [], violations [])

## Protected independent admission

```json
{"admission_started_at":"2026-12-08T09:33:45.824Z","admitted_writer_rows":[{"final_head":"d948d400493d59f11e9836f0cbf2729d96e05643","joined_at":"2026-12-08T09:09:52.907801+00:00","owner":"a42268c59e3f44c62","terminal_receipt":{"actual_changed_paths":["tests/test_round_close_effect_branch.py","tools/round_close.py"],"cards":["IMPL-2"],"collector_status":"normal","expected_base":"8f066369d9d113f38f108f0a5bd0437e75922225","final_head":"d948d400493d59f11e9836f0cbf2729d96e05643","owner":"a42268c59e3f44c62","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"88e3696cd3acb6789ce462b3768e049b671e53eb","joined_at":"2026-12-08T09:32:27.554916+00:00","owner":"orchestrator:integration-final-88e3696cd3ac","terminal_receipt":{"actual_changed_paths":["docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-impl-report-20261208-1026.md"],"cards":[],"collector_status":"normal","expected_base":"4d4a0d79c326b16ab72162e61a08616d1062b342","final_head":"88e3696cd3acb6789ce462b3768e049b671e53eb","owner":"orchestrator:integration-final-88e3696cd3ac","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"4d4a0d79c326b16ab72162e61a08616d1062b342","joined_at":"2026-12-08T09:09:53.351766+00:00","owner":"orchestrator:integration-w1-4d4a0d79c326","terminal_receipt":{"actual_changed_paths":["tests/test_round_close_effect_branch.py","tools/round_close.py"],"cards":[],"collector_status":"normal","expected_base":"8f066369d9d113f38f108f0a5bd0437e75922225","final_head":"4d4a0d79c326b16ab72162e61a08616d1062b342","owner":"orchestrator:integration-w1-4d4a0d79c326","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5-5","admitted_writer_owners":["a42268c59e3f44c62","orchestrator:integration-final-88e3696cd3ac","orchestrator:integration-w1-4d4a0d79c326"],"execution_owner":"verifier:grws-v2-9c6deab3","expected_base":"88e3696cd3acb6789ce462b3768e049b671e53eb","issued_at":"2026-12-08T09:33:45.824Z","no_history_run_id":"a47f0bf08b7fc4b5d","verdict_owner":"verdict:grws-v2-9c6deab3"},"dispatch_payload_binding":{"envelope_sha256":"9349b9096eb6c529f93cd1411f076d6f0a6ab2229681cf9735b0133e94c7c468","expected_base":"88e3696cd3acb6789ce462b3768e049b671e53eb","instruction_sha256":"5da91756dee472b19d773a218d6c676e1abb073bd8216224faf35e36864c5a50","native_message":"opaque","payload_bytes":37111,"payload_encoding":"plaintext-utf8","payload_sha256":"da711d4f5f412ff72b5fea807f4967e83f57b1b80e23bf4f4e830ac5cffc71b6","protocol_sha256":"eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9","schema":"protected-payload-binding-v1","source_tuple":[{"bytes":87672,"path":"docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md","sha256":"dd66e8a131729eecd506c81d4efbb2cc946dd69b28304d46ea6ba53f5aa7f634"},{"bytes":63679,"path":"docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-impl-report-20261208-1026.md","sha256":"824052019233f51c4c056b01d4c2865830c72c34ae02189aef18b70c8cbbe4fc"},{"bytes":28011,"path":"docs/audits/operator-findings-20261208-0317-gate-routing-wave-speedup.md","sha256":"d4f03a759d9f143dacd61c40445bb5d02a3e6f58734d1a98403986f2437efdae"}],"toolkit_root":"/Users/botmateusz/workspaces/claude/claude-skills-speedup"},"schema":"direct-protected-admission-v2","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5-5"}
```

## Global checks

| Check | Outcome | Evidence |
|---|---|---|
| full regression | PASS | `python3 tools/concurrent_test_run.py` exit 0; tests 6861/6861; reused from `4d4a0d79c326b16ab72162e61a08616d1062b342` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/grws-r2-w1/launch-verify/gate-environment.json` SHA-256 `9c94b7b03dc099f62cbaa2f2e9c5c94c268f328e87ee13c615e7fdd4d29e3e95` per gate-reuse (`full-gate-reuse-v3`: exit 0, `changed_gate_inputs` [], identity mismatches [], the only change after it the receipted implementation report); log `full-gate.log` SHA-256 `efd75258effe263de4767bed9f4d2ce4fe1ebab5d6114e8cb15e6013d1f2e501` re-hashed by this verifier, `Ran 6861 tests in 691.7s across 183 modules (0 failed)`, failing-records block empty, `LANE modules=11 differential=0 held=0 stale=0 flaky=0` |
| quality gates | PASS | `/bin/sh /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/grws-r2-w1/close-round/quality-gates.sh` exit 0; stages 11/11; reused from `4d4a0d79c326b16ab72162e61a08616d1062b342` under environment `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/grws-r2-w1/launch-verify/gate-environment.json` SHA-256 `9c94b7b03dc099f62cbaa2f2e9c5c94c268f328e87ee13c615e7fdd4d29e3e95` per gate-reuse (`full-gate-reuse-v3`: exit 0, no mismatch); log `quality-gate.log` SHA-256 `6c7b91701de503d463f1c9d78e4a77e3fae84e24c7e3d2b0416b14a0171d8ae3` re-hashed, `GATE 01 EXIT=0` to `GATE 11 EXIT=0` and `QUALITY GATES OK` |
| holistic audit | PASS | `## Holistic audit`; completed independent walk at `88e3696cd3acb6789ce462b3768e049b671e53eb` |

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 4 |
| ✅ Implemented | 4 (100%) cumulative — IMPL-2 verified by this pass; IMPL-1, IMPL-3 and IMPL-4 verified by `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md` and not re-measured (no file of their declared scope changed) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 13 walked (IMPL-2) |
| DoD points met | 13 (100%) |
| Tests required | 2 new tests for the repair (the round-1 counterexample and its subset neighbour) |
| Tests existing | 2 (100%) |
| Tests passing | 6861 / 6861 |
| Falsifiability samples recorded | 1 of 1 walked cards |
| Branch coverage (changed files) | combined line and branch, final close quality gate 02 at `4d4a0d79`: `tools/round_close.py` 91%; `tools/*` 88% against the 83% floor |
| Mutation score (changed files) | N/A — no mutation tooling configured; 2 of 2 verifier mutations matched their prediction |
| New findings (holistic audit) | 0 |

## Completion score: 100%

(4 × 1.0 + 0 × 0.5) / (4 − 0) × 100 = 100%, cumulative over the chain: IMPL-2 here, IMPL-1, IMPL-3 and IMPL-4 in `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md`.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-1` | not checked | Not re-measured: neither of its declared scope files changed since `321f7a0b593f2c1d4fe2057a4c5795478da20713`, the commit `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md` verified it at (`git diff --name-only 321f7a0b..88e3696c` names only `tools/round_close.py`, `tests/test_round_close_effect_branch.py` and four `docs/` paths); the whole-tree run reused at `4d4a0d79` is green |
| `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-2` | verified | Writer commit `d948d400`, integrated `4d4a0d79`. At `88e3696c`, this verifier's own runs of all six readings: `0 []`, `1 False True`, `1 False True`, `OK`, `OK`, `6 True []`; the round-1 counterexample re-measured over `EffectBranchFixture` (two emitted refs): an earlier subset file beside a later cumulative one now returns the same result as the cumulative file alone, a subset alone is refused as absent, a superset still reaches `unused entering-ref accounting`; the eight-site `resume_machine` audit is recorded in the implementation report and matches this verifier's read of `tools/`; PROBE-01 and PROBE-02 match; whole tree 6861/6861 reused per gate-reuse v3 |
| `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-3` | not checked | Not re-measured: none of its declared scope files changed since `321f7a0b593f2c1d4fe2057a4c5795478da20713`; verified in `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md` |
| `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-4` | not checked | Not re-measured: neither of its declared scope files changed since `321f7a0b593f2c1d4fe2057a4c5795478da20713`; verified in `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md` |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-impl-report-20261208-1026.md`
- Previous verification-chain head: `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md`
- New head: `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-1041.md`
- Attempted set: `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-2`
- Re-measured set: `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-2`
- Cumulative verified set: `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-1`, `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-2`, `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-3`, `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-4`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `PROBE-01` | `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-2` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGFuZCBlbWl0dGVkXG4gICAgICAgICAgICAmIHtcbiIsIm9sZCI6IiAgICAgICAgICAgIGFuZCBlbWl0dGVkXG4gICAgICAgICAgICA8PSB7XG4iLCJ0YXJnZXQiOiJ0b29scy9yb3VuZF9jbG9zZS5weSJ9` | `batch-1 --spec .plumbrule-verify/impl-2.json` | match | `test_a_file_naming_only_some_emitted_refs_is_not_a_candidate`, `test_a_later_cumulative_file_beside_an_earlier_subset_is_admitted` |
| `PROBE-02` | `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-2` | `tools/round_close.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGFuZCBlbWl0dGVkXG4gICAgICAgICAgICA9PSB7XG4iLCJvbGQiOiIgICAgICAgICAgICBhbmQgZW1pdHRlZFxuICAgICAgICAgICAgPD0ge1xuIiwidGFyZ2V0IjoidG9vbHMvcm91bmRfY2xvc2UucHkifQ` | `batch-1 --spec .plumbrule-verify/impl-2.json` | match | `test_a_row_for_an_effect_no_outcome_emitted_is_unused` |

Probe batch `batch-1`: `python3 /Users/botmateusz/workspaces/claude/claude-skills-speedup/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/grws-r2-w1/verify-target --ref 88e3696cd3acb6789ce462b3768e049b671e53eb --owner verifier:grws-v2-9c6deab3 --spec .plumbrule-verify/impl-2.json --generated-specs /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/grws-r2-w1/launch-verify/verifier/generated-specs.json --capability external-temporary-storage --max-live-owners 2 --max-managed-bytes 2000000000 --min-free-bytes 1000000000 --timeout 1800 --json`

The spec holds two singleton `Probe`s (no `evidence_plan`), each run by `python3 -m unittest -v tests.test_round_close_effect_branch.ProspectiveReplanAfterEffectTests` unmutated and mutated in the managed worktree at `88e3696c`; `Reddened` is the runner's measured set difference (PROBE-01 baseline measured, PROBE-02 baseline inherited under the same command and target with verified restore). The spec was generated by this verifier (`--generated-specs`) and never present in the target checkout. PROBE-01 restores the round-1 predicate's behaviour (any emitted ref in common); PROBE-02 narrows the predicate to the card's literal exact-set wording, which would turn a superset file into an absent one.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-2` | 2 | 2 of 2 (S = ceil(sqrt(2)) = 2; population the two assertions this repair adds to `ProspectiveReplanAfterEffectTests`; singleton plan, G 2, C 1, F 0, 3 command actions, 1 baseline measured and 1 inherited, 2 mutations) — `test_a_later_cumulative_file_beside_an_earlier_subset_is_admitted` `assertEqual(cumulative, self.evidence()[1])`; `test_a_file_naming_only_some_emitted_refs_is_not_a_candidate` `assertIn("no committed entering-ref accounting is retained for", …)` (PROBE-01; PROBE-02 additionally pins the unused-row edge case the repair must keep) | PROBE-01 `tools/round_close.py` `            and emitted` / `            <= {` → `            and emitted` / `            & {`; PROBE-02 `<= {` → `== {` | PROBE-01 `test_a_file_naming_only_some_emitted_refs_is_not_a_candidate`, `test_a_later_cumulative_file_beside_an_earlier_subset_is_admitted`; PROBE-02 `test_a_row_for_an_effect_no_outcome_emitted_is_unused` | byte-identical (2 restorations verified) |

## Effect readings

| Finding | Read how | Value now | Measured commit |
|---------|----------|-----------|-----------------|
| `docs/audits/operator-findings-20261208-0317-gate-routing-wave-speedup.md#OP-02` | the source row's `Read how`, verbatim (byte-identical to IMPL-2's first Definition-of-Done reading: SHA-256 of command plus newline `1b28d24d2fa2c5da6a495826c26ad95f6251063097149ad5d21b6d5420a33e27`, recomputed from both), from the toolkit root | `0 []` (target `0 []`) | `88e3696cd3acb6789ce462b3768e049b671e53eb` |

---

## Per-card verification

### IMPL-2 — replay a cycle's committed closing outcomes and retained accounting for a staged target-IV replan ✅

**Status:** the round-1 partial is repaired: `chain_closing_evidence` admits a retained accounting file only when its rows cover every emitted ref, so the multi-round cumulative case is no longer refused as ambiguous, and the full `resume_machine` caller audit is now recorded.

**DoD checklist:**
- [x] At target — `0 []` at `88e3696c`
- [x] Absent accounting still refused, by name — `1 False True`
- [x] Tampered accounting still refused — `1 False True`
- [x] The new tests — `ProspectiveReplanAfterEffectTests` `OK` (13 test methods in the class, the two new ones included)
- [x] Public resume unchanged — `OK`
- [x] Measurement repair untouched — `6 True []`
- [x] The audit is recorded — implementation report `## Card results` and `## Architectural changes` item 2 name all eight call sites: `round_close.prospective_replan_errors` (`tools/round_close.py:6296`), `inner_redispatch` target-IV first dispatch (`tools/inner_redispatch.py:1529`) and `round_evidence._oracle_dispatch_reading` (`tools/round_evidence.py:3467`), each context-free and using `chain_closing_evidence`; `round_close.observe` (`:1950`), public `resume` (`:8201`), `round_evidence.repair_preflight` (`:3300`) and `terminal_owner._subject` (`tools/terminal_owner.py:582`), each passing its caller's outcomes and accounting; `wave_driver` outcome launch (`tools/wave_driver.py:8470`), `outcomes=[]` with `_effect_pending_only=True`. This verifier's `grep -n "resume_machine(" tools/*.py` finds exactly these eight
- [x] Corpus sweeps over the scope — `tests.test_lightweight_contract` 130, `tests.test_report_content_contract_3` 61, `tests.test_gate_reader_scope_contract` 23, all `ok` in the reused whole-tree run
- [x] Surviving modules green — all eleven named modules `ok` in the reused run (`tests.test_round_close_effect_branch` 43 tests, `tests.test_inner_redispatch` 93, `tests.test_replan_admission_e2e` and `_2`, `tests.test_round_close_2` 141, `tests.test_terminal_effect_branch` 9, `tests.test_effect_attempt_context_chain_e2e` and `_2`, `tests.test_runtime_execution_contract` 323, `tests.test_refusal_route_census` 25, `tests.test_lifecycle_path_census` 8, `tests.test_attempt_identity_census` 11, `tests.test_admission_parity_census` 5)
- [x] Existing tests — 6861/6861
- [x] New tests — admitted chain, three refusals and each changed caller (round 1), plus the cumulative-beside-subset and subset-only cases (this round)
- [x] Lint and types — gates 08 to 10 exit 0
- [x] Local gate block — 11/11

**Inherited case re-measured.** OP-02 requires the discovery to load committed retained accounting "when present, failing closed if required accounting is genuinely absent, malformed or ambiguous"; `references/continuous-mode.md` makes the accounting cumulative (one row per emitted ref; a later attempt does not rewrite an earlier EFF's accounting) and `_outcome_accounting` reads one file. Measured at `88e3696c` over `EffectBranchFixture` with the root-6 closing outcome emitting its own `EFF-01` beside the chain's first (two emitted refs), the target-IV replan staged, `prospective_replan_errors` per retained set: cumulative only, subset (round-1) plus cumulative (round-2), and cumulative (round-1) plus subset (round-2) each return the same one error, the fixture's own `replay does not reconcile the current canonical open set` (the new emission was never observed), so accounting selection passes identically in all three; subset only returns `no committed entering-ref accounting is retained for …`; a superset alone and subset plus superset return `unused entering-ref accounting`; cumulative plus superset returns `ambiguous retained entering-ref accounting`. Round 1 measured the subset-plus-cumulative pair as ambiguous; that counterexample is gone. The new test `test_a_later_cumulative_file_beside_an_earlier_subset_is_admitted` reads the same selection directly through `chain_closing_evidence`.

**Tests:** Unit ✅ 2/2 new, passing; both redden under PROBE-01.

**Edge cases:**
- ✅ No closing outcome: unchanged — `tests.test_replan_admission_e2e` green
- ✅ Outcomes without EFF read no accounting — `if not emitted: return outcomes, None`
- ✅ A row for an unemitted EFF is refused `unused` — `test_a_row_for_an_effect_no_outcome_emitted_is_unused`, pinned by PROBE-02
- ✅ Equal contents are one candidate — `test_two_retained_files_with_equal_contents_are_one_candidate`
- ✅ Untracked or staged accounting never read — `test_an_accounting_file_that_is_untracked_or_staged_is_never_read`
- ✅ A later cumulative file beside an earlier per-round file — admitted (above)

**Architecture:** ✅ One expression and one docstring sentence in `tools/round_close.py`; the three callers and the public `resume` contract are unchanged.

**Notes:** a superset file beside a covering one is refused as ambiguous rather than resolved to the covering one. A superset names an EFF the chain's outcomes did not emit, which resume already refuses on its own (`unused`), so the pair stays fail-closed with a named reason; the forward cycle writes one cumulative file per closing round and never produces that pair for the chain under replan.

---

## Holistic audit

### Consistency across cards — ✅
The repair touches only `tools/round_close.py` and its test module, both IMPL-2's. IMPL-1 (`tools/lifecycle_gate_dispatch.py`), IMPL-3 (`tools/launch_preconditions.py` and its consumers) and IMPL-4 (`impl-guide/SKILL.md`, the plan reader) keep their verified bytes. `chain_closing_evidence` remains the one discovery helper its three context-free callers share.

### Regressions — ✅
Reused whole-tree run at `4d4a0d79`: `Ran 6861 tests in 691.7s across 183 modules (0 failed)` (+2 over round 1's 6,859), layout lane `differential=0 held=0`; the only commit after it is the receipted implementation report. No card an earlier committed report marked `verified` is downgraded, so no `IV-nn` is owed.

### Missed aspects — ✅
B-05 holds: `version.txt`, `CHANGELOG.md` and the `- Version:` line are unchanged, no file under `shortcuts_cheatsheet` or the measurement-repair definitions moved (`6 True []`). OP-02's requested outcome and acceptance are met; OP-01, OP-03 and OP-04 closed in round 1. The owed `CLAUDE.md` narrative update stays with the operator (implementation report Follow-up).

### Implementation cleanliness — ✅
No debug code, TODO or commented-out code in the diff; the docstring states the new selection rule.

### Quality metrics — ✅
Coverage floors met at `4d4a0d79` (gates 01 to 05 exit 0; `tools/round_close.py` 91%, `tools/*` 88% ≥ 83%). `skill_payload_budget.py` exits 0 (gate 07). No mutation tooling is configured; this verifier's two probes stand in.

### Security & performance of new code — ✅
`chain_closing_evidence` still reads HEAD bytes only; the new predicate builds one set per retained JSON file, bounded by the committed evidence files. No new network, shell or unbounded loop.

---

## Findings (sorted by severity)

No new target `IV-nn` finding and no earlier target IV to carry (none was ever emitted on this chain).

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"pass","evidence":"The writer reconciled the card's exact-set wording with its unused-row edge case by one subset rule (emitted <= row refs) and named it as a deviation. Measured by this verifier at 88e3696c over EffectBranchFixture: an earlier subset file beside a later cumulative one now gives the same prospective result as the cumulative file alone, a subset-only file is refused as absent, and a superset file still reaches resume's unused entering-ref accounting refusal.","rule":"Think Before Coding","subject":"tools/round_close.py chain_closing_evidence accounting candidate predicate"},{"decision":"pass","evidence":"The production change replaces one any(...) expression with one set comparison and extends the docstring by one sentence; no helper, parameter, caller or table was added, and the three callers of chain_closing_evidence are untouched.","rule":"Simplicity First","subject":"tools/round_close.py chain_closing_evidence (8 insertions, 6 deletions)"},{"decision":"pass","evidence":"The attempt changes exactly the two paths both terminal receipts name; the measurement-repair definitions and references/measurement-corrections.md read unchanged (6 True []), and no existing test or refusal string was edited.","rule":"Surgical Changes","subject":"git diff 8f066369..4d4a0d79: tools/round_close.py and tests/test_round_close_effect_branch.py"},{"decision":"pass","evidence":"The round-1 counterexample became test_a_later_cumulative_file_beside_an_earlier_subset_is_admitted and its neighbour test_a_file_naming_only_some_emitted_refs_is_not_a_candidate; this verifier's PROBE-01 (<= to &) reddened exactly both, and PROBE-02 (<= to ==) reddened test_a_row_for_an_effect_no_outcome_emitted_is_unused, so both sides of the new predicate are pinned.","rule":"Goal-Driven Execution","subject":"tests/test_round_close_effect_branch.py ProspectiveReplanAfterEffectTests two new tests"}],"measurement":{"base":"8f066369d9d113f38f108f0a5bd0437e75922225","changed_paths":[{"base":null,"head":{"blob_oid":"56150457c84557eb280656ae459c2dc8b40d7b5c","bytes":63679,"sha256":"824052019233f51c4c056b01d4c2865830c72c34ae02189aef18b70c8cbbe4fc"},"old_path":null,"path":"docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-impl-report-20261208-1026.md","status":"A"},{"base":{"blob_oid":"258dab6225fb40cf5697a0e9d8e544a1cf2a22eb","bytes":67582,"sha256":"dc5e11c17902487d480b90e790b63b62f2fdb6bfb4e05018124f48c3367486eb"},"head":{"blob_oid":"2e0daab9df40bd3189aabaddca9fbed99adc63d2","bytes":69516,"sha256":"fb3ddd966efd3e43a44be7e9151a892e20d5bdcd703c2f230114ade79a6dfb00"},"old_path":"tests/test_round_close_effect_branch.py","path":"tests/test_round_close_effect_branch.py","status":"M"},{"base":{"blob_oid":"e6e049236f6a4358e92b9bd14a0e1eaccdf668c9","bytes":428520,"sha256":"b0d5bf7bb8fc2b5b775e21831bd4b54353d372cd8dce18ad71b1d0ef1712d5a1"},"head":{"blob_oid":"7f6796c27ad4ffc73d31669fc377c4ade32db438","bytes":428659,"sha256":"4947088a6bfa0b7c4cd0faaaa0f3f7d1e4357472331422382751b0b21215d7ca"},"old_path":"tools/round_close.py","path":"tools/round_close.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"2e0daab9df40bd3189aabaddca9fbed99adc63d2","bytes":69516,"sha256":"fb3ddd966efd3e43a44be7e9151a892e20d5bdcd703c2f230114ade79a6dfb00"},"metrics":{"code_lines":1666,"comment_lines":3,"comment_to_code":"3/1666","longest_comment_block":{"end":57,"lines":2,"start":56},"parser":"python-tokenize"},"path":"tests/test_round_close_effect_branch.py","status":"M"},{"head":{"blob_oid":"7f6796c27ad4ffc73d31669fc377c4ade32db438","bytes":428659,"sha256":"4947088a6bfa0b7c4cd0faaaa0f3f7d1e4357472331422382751b0b21215d7ca"},"metrics":{"code_lines":9806,"comment_lines":222,"comment_to_code":"222/9806","longest_comment_block":{"end":8220,"lines":9,"start":8212},"parser":"python-tokenize"},"path":"tools/round_close.py","status":"M"}],"head":"88e3696cd3acb6789ce462b3768e049b671e53eb","repository_distribution":{"longest_comment_block":{"count":273,"max":142,"median":"2/1","p90":11},"ratio":{"count":273,"max":"175/188","median":"4/369","p90":"87/1427"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Recommendation

Probe results: 2 of 2 verifier mutations match. Card outcomes: IMPL-2 `verified` here; IMPL-1, IMPL-3 and IMPL-4 `not checked` (unchanged scope) and verified in `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md`. Formally open refs: none of this guide's sources; `docs/audits/operator-findings-20261208-0317-gate-routing-wave-speedup.md#OP-02` closes with this report, OP-01, OP-03 and OP-04 closed with `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md`. Product effect read at target here: OP-02 (`## Effect readings`).

- ✅ **Implementation complete** — cumulative closure covers every target card, no target IV is open, and all global checks are green.

## Suggested CLAUDE.md Updates

### New Patterns to Document
- Effect-chain accounting discovery: `round_close.chain_closing_evidence` is the one helper context-free `resume_machine` callers use; a retained `outcome-entering-ref-accounting-v1` file is a candidate only when its rows cover every emitted ref (IMPL-2).

## Handoff
- Source: `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md`, `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-impl-report-20261208-1026.md`, `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811-verify-report-20261208-0953.md`
- Scope: `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-1`, `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-2`, `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-3`, `docs/impl-guides/operator-findings-20261208-0317-gate-routing-wave-speedup-impl-guide-20261208-0811.md#IMPL-4`
- State: `verified`
- Evidence: `88e3696cd3acb6789ce462b3768e049b671e53eb`; `python3 tools/concurrent_test_run.py` reused from `4d4a0d79` per gate-reuse v3 (6861/6861), 6 Definition-of-Done readings re-run, 2 managed mutation probes, and the seven-variant accounting-selection reading for IMPL-2
- Next: `none`
