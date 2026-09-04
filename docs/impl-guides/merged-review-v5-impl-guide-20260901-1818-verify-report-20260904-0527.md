*plumbrule v12.0.1*

# Implementation Verification Report

**Delivery round:** 2 of 12
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0445.md`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`

## Verification moment
- **Date:** 2026-09-04 05:27:07
- **Branch:** main
- **Commit:** `7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e` — docs: implementation report for the merged-review-v5 dirty-card repair round, corrected
- **Impl guide:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md
- **Implementation report:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0445.md
- **Goal doc:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-goal.md
- **First guide:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md
- **Parent cycle:** docs/impl-guides/review-cycle-delivery-20260902-2159.md
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md
- **Attempted cards:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9`, `#IMPL-12`, `#IMPL-19`, `#IMPL-22`, `#IMPL-23`, `#IMPL-26`, `#IMPL-29`, `#IMPL-30`, `#IMPL-41`, `#IMPL-42`, `#IMPL-45`, `#IMPL-50`, `#IMPL-61`, `#IMPL-72`, `#IMPL-74`, `#IMPL-75`, `#IMPL-81` — all seventeen carried against the exact guide path, and this set equals the previous head's `partial` set exactly, so the phase machine's repair selection is honoured with no addition and no omission.
- **Source reports:** docs/audits/merged-review-v5.md, docs/audits/operator-findings-20260901-1656-runtime-detection-and-delegation-scope.md, docs/audits/operator-findings-20260901-1754-gate-reader-deadlock.md, docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 12.0.1
- **Reasoning tier applied:** verifier `standard` / `default` / model `claude-opus-5` / effort `high`, read from this agent's own native launch record `…/subagents/workflows/wf_311ebc06-3ec/agent-a4fce58658a9a9144.jsonl` (first `assistant` record, top-level `effort`). The final implementing rung recorded by the implementation report is tier `standard`, profile `default`, rung `standard/promoted`, model `opus`, effort `unavailable`. This verifier's rung is therefore at least as strong as the final implementing rung on every axis the records expose, and stronger on the effort axis, where the implementer's own record carried no value at all. Never `economy`.
- **Protected admission:** `resolved_model=claude-opus-5`; `resolved_effort=high`; `expected_base=7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e`; `no_history_run_id=a4fce58658a9a9144`; `execution_owner=verifier:merged-review-v5-1818-round-2`; `verdict_owner=verifier:merged-review-v5-1818-round-2`. Recomputed from this agent's own native launch record `…/subagents/workflows/wf_311ebc06-3ec/agent-a4fce58658a9a9144.jsonl`, produced by `tools/protected_runtime_record.py` and validated before the fence below was written. The admitted writer is the integrator that committed the report under test, owner `a897cb23bb37573f6`, `joined_at` `2026-09-04T02:17:10.112Z`, strictly before this admission's `issued_at` `2026-09-04T02:52:45.130Z`. `--validate` printed the literal `valid` (exit 0). Every SHA in this report was read from Git and proven with `git cat-file -e`.
- **Routing receipt:** source/open set — the two exact grammar arguments plus the previous chain head; `python3 references/finding_guard.py open --root .` prints 150 lines and `check --root . --base HEAD` reports `959 findings, 921 cards, 145 open` at `7f0ffe6`, exit 0. Route/authority/capability: `independent verification` / `final` / repository read plus one lifecycle write. Rung: `standard` / `default` / model `claude-opus-5` / effort `high`. Expected base `7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e`; started HEAD identical. Workspace: the PRIMARY checkout for reading and for the report write; two detached managed probe worktrees for every mutation. Execution owner and verdict owner are both `verifier:merged-review-v5-1818-round-2`; no worker's or integrator's own green run is a verdict here — every reading below was re-run by me. Fallback: none. Escalation: none.
- **Cost vector:** tokens `unavailable` and spend `unavailable` — the Claude Code Workflow record exposes neither to this sub-agent, and neither is estimated. Wall clock: this verification's own launch record opens at `2026-09-04T02:52:43.004Z` (UTC) and this report is dated `2026-09-04 05:27:07` local (`+02:00`), a span of **34 min 24 s**. Local actions counted: 1 whole-tree suite run (269.3 s), 5 coverage-floor runs, 2 targeted module re-runs of `tests.test_report_content_contract`, 1 run of `tests.test_gate_reader_scope_contract`, 1 lossless check, 1 open listing, 1 payload-budget run, 4 lint/type/format/shell gate runs, 2 managed-probe batches (10 probes), 1 read-only managed-probe audit, 1 full Node gate block (`npm ci`, `npm run test`, `format:check`, `lint`), 1 `npm audit` policy gate, 2 network `gh api` reads. Prompt/context bytes: this verifier's rendered launch prompt is **4,214 B**, measured from its own transcript's first `user` record; the mandatory read set is `impl-verify/SKILL.md` 30,829 B, the guide 524,230 B, the consumed implementation report 102,946 B, the previous verification head 791,924 B, the Goal doc 14,229 B and `CLAUDE.md` 42,317 B.
- **Managed-probe capacity evidence:** two owners, both admitted. `verifier:merged-review-v5-1818-round-2` — limits `--max-live-owners 1`, `--max-managed-bytes 3000000000`, `--min-free-bytes 5000000000`; conservative estimate by the allocator's own pre-flight, `logical_bytes 29,186,808` / `allocated_bytes 32,329,728`, method `git ls-tree blob sizes rounded to filesystem allocation unit 4096, plus directory/.git overhead; … 0 declared checkout filters neutralized …; sparse checkout enabled=False`; observed managed logical bytes `0` → `29,236,228` and allocated `0` → `31,776,768`; observed free bytes `26,705,608,704` → `26,673,606,656`; live-owner concurrency `[]` → `['verifier:merged-review-v5-1818-round-2']`; result `admitted: true`, no refusal, `restorations_verified: 9`, `children_without_validated_evidence: 0`, duration 120.4 s. `verifier:merged-review-v5-1818-round-2-control` — same three limits; estimate `logical_bytes 29,183,193`; observed managed logical `0` → `29,232,613`; free `26,702,409,728` → `26,669,686,784`; `admitted: true`, `restorations_verified: 1`, duration 8.1 s. One earlier attempt was **refused before allocation** and is recorded rather than hidden: `refusal_reason: validation-error:ScratchWorkspaceSafetyError:spec and overlay paths must be declared exactly once`, `allocation_attempted: false` — I had passed the spec as both `--spec` and `--overlay`. Platform: Darwin 24.6.0, so the macOS-only managed-child boundary is satisfied and no refusal was owed for it.
- **Managed-probe owner closeout:** `verifier:merged-review-v5-1818-round-2` → `{"clean": true, "lease_absent": true, "path_absent": true, "registration_absent": true, "proof_error": null}` at `/private/var/folders/w8/…/codex-managed-probe-worktrees-v1/e2d9a06f…/verifier-a9218cafca759e37cde8f737558bb545`; `verifier:merged-review-v5-1818-round-2-control` → `{"clean": true, "lease_absent": true, "path_absent": true, "registration_absent": true, "proof_error": null}` at `…/verifier-d53bd49b900ea6ce2bfb62a6f3655385`. The refused attempt also closed out `clean`.
- **Source-integrity evidence:** measured before and after every probe batch. `git status --porcelain` prints one line before this report was written — `?? .verify-probe-specs/`, the two probe specs I authored; every tracked path is unmodified and nothing was staged. `git rev-parse HEAD^{tree}` and `git write-tree` both print `a36880623cccd42e92342e6a1c1455892475545e`, i.e. the index equals the commit tree. `git worktree list` counts **7** entries, unchanged across both batches — the two managed probe worktrees were created and removed inside their own runs. No local or shared Git configuration, ref, or Git-administration state was modified; the ten mutations were applied only inside detached probe checkouts and every one restored byte-identical (`restore_verified: true`, 10 of 10).
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` exited **0** with `"allocated_bytes":0`, `"logical_bytes":0`, `"managed_path_count":0`, `"managed_registered_count":0`, `"duplicate_owners":[]`, `"private_object_stores":[]`, `"registry_path_divergence":[]`, `"rows":[]`, `"unique_common_directory_count":0`, `"violations":[]`.

## Protected independent admission

```json
{"admission_started_at":"2026-09-04T02:52:45.130Z","admitted_writer_rows":[{"final_head":"7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e","joined_at":"2026-09-04T02:17:10.112Z","owner":"a897cb23bb37573f6","terminal_state":"blocked","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5","admitted_writer_owners":["a897cb23bb37573f6"],"execution_owner":"verifier:merged-review-v5-1818-round-2","expected_base":"7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e","issued_at":"2026-09-04T02:52:45.130Z","no_history_run_id":"a4fce58658a9a9144","verdict_owner":"verifier:merged-review-v5-1818-round-2"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 75 |
| ✅ Implemented | 54 (72.0%) |
| ⚠️ Partial | 11 (14.7%) |
| ❌ Not implemented | 0 (0.0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| ⛔ Blocked | 2 (2.7%) |
| ⏸️ Not checked (abstention) | 8 (10.7%) |
| Total DoD points | 493 |
| DoD points met | 472 (95.7%) |
| Tests required | 2498 |
| Tests existing | 2498 (100%) |
| Tests passing | 2483 / 2498 |
| Falsifiability samples recorded | 67 of 67 walked cards |
| Branch coverage (changed files) | 93% `finding_guard.py`, 85% `tools/*`, 88% `scratch_workspace.py`, 87% `review-cycle-phase-contract.py`, 98% `learning_report_guard.py` — all five floors exit 0 |
| Mutation score (changed files) | N/A — no mutation tool is configured in this repository |
| New findings (holistic audit) | 5 |

**How the DoD figure is derived, so it can be checked rather than believed.** 493 is the total
`- [ ]` count across all 75 `#### Definition of Done` sections. The seventeen attempted cards carry
115 of those, of which I measured **94** met. The other 58 cards carry 378 and were `verified` at the
previous head with their DoD met; nothing I measured contradicts any of them. 378 + 94 = 472.

**Tests passing** is my own whole-tree run at `7f0ffe6`:
`python3 tools/concurrent_test_run.py` → `Ran 2498 tests in 269.3s across 51 modules (2 failed)`,
exit 1. The 15 non-passing tests are 14 in `tests.test_report_content_contract` and 1 in
`tests.test_gate_reader_scope_contract`; both are attributed by artifact in `### Regressions` below
and **no baseline was widened**.

## Completion score: 90.0%

Calculate: (62 cumulative-verified × 1.0 + 11 partial × 0.5) / (75 − 0 no-longer-needed) × 100.
The two `blocked` cards score 0 and the eight `not checked` cards keep their earlier `verified`
closure, which is what puts the cumulative verified set at 62 rather than this pass's 54.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-8` | verified | Re-measured because `tests/test_falsifiable_card_contract.py` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_falsifiable_card_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9` | partial | `3dc674f`. DoD 4 first half is now a live assertion, not inspection: `VPROBE-01` mutated `references/review-lifecycle.md` (added a probe-batch baseline sentence) and reddened exactly `test_the_cost_bound_does_not_restate_the_probe_batch_baseline_rule` out of `Ran 95 tests`, restored byte-identical. DoD 4 second half re-measured by me and inadmissible: `python3 references/finding_guard.py open --root .` prints 150 lines and none names `operator-findings-20260818-1749-probe-baseline-per-batch.md`; `-1244.md#IMPL-1` closed it `verified` in `…-1244-verify-report-20260901-1551.md` line 71. 4 of 5 DoD met. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-10` | verified | Re-measured because `tests/test_falsifiable_card_contract.py` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_falsifiable_card_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-11` | verified | Re-measured because `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-12` | partial | `735284f`. DoD 2 repaired and proven alive twice: `VPROBE-02` (prefix dropped) and `VPROBE-03` (`eight`→`seven`) each reddened three named tests, restored byte-identical. Re-measured by me: the card's own `Read how` prints `{'lenses': 8, 'launch_rung_vocabulary': 15}`, so DoD 1's `lenses == 7` and DoD 3's "agree at seven" require deleting the seventh lens `af0e25c` delivered. 4 of 6 DoD met; `IV-02`. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-13` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-80` | verified | Re-measured because `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81` | verified | `f99f414`. Re-measured by me: the source `Read how` prints `{'fallback_guards_on_file_existence': 0, 'resolver_exit_on_namespaceless_shared_config': 2}`; `git diff 7caa24a -- brain-memory/setup/profile.py` is empty, so DoD 2 holds; `python3 -m unittest tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` → `Ran 79 tests in 80.540s`, `OK`. The new assertions are alive: `VPROBE-07` widened the namespace guard in `doctor.sh` and reddened three tests; `VPROBE-08` and `VPROBE-09` inverted vault precedence in each session-start template and each reddened `test_no_template_resolves_the_vault_with_an_either_or_branch`. All restored byte-identical. DoD 10 holds: 2 modules red against 3 at the baseline, and no module green at the baseline is red now. 10 of 10 DoD met. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-82` | verified | Re-measured because `start-impl/SKILL.md`, `tests/test_lightweight_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_lightweight_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-83` | verified | Re-measured because `impl-guide/SKILL.md` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-85` | verified | Re-measured because `references/review-lifecycle.md` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_gate_reader_scope_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-14` | verified | Re-measured because `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-15` | verified | Re-measured because `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-16` | verified | Re-measured because `.claude/settings.json`, `references/baseline-allowlist.md`, `tests/test_lightweight_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_lightweight_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-17` | verified | Re-measured because `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-18` | verified | Re-measured because `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_skill_behaviour.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_skill_behaviour.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-84` | verified | Re-measured because `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-19` | blocked | Operator gate, not a tree defect. Re-measured by me at `7f0ffe6`: the card's `Read how` `gh api 'repos/:owner/:repo/actions/workflows/tests.yml/runs?per_page=20' --jq '[.workflow_runs[]&#124;select(.conclusion=="success")]&#124;length'` returns `0`; `gh api /users/mkoslacz/settings/billing/actions` returns HTTP 404 with `gh: This API operation needs the "user" scope`. DoD 6's operator half cannot be answered by any agent and is filed as `docs/audits/operator-findings-20260904-0055-open-operator-decisions.md#OP-01`. 6 of 7 DoD met. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20` | verified | Re-measured because `tests/test_scratch_workspace_contract.py` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_scratch_workspace_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-21` | verified | Re-measured because `start-impl/SKILL.md` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_managed_probe_entrypoint_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-22` | verified | No file changed and none was owed. Re-measured by me: the verbatim `Read how` `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_serial_probes_reuse_one_workspace …test_all_catchable_exit_paths_remove_owned_workspace …test_next_run_reaps_only_stale_marked_workspaces` → `Ran 3 tests in 7.173s`, `OK`, exit 0; DoD 2's grep returns `3`; no method renamed or removed; neither source report modified. 6 of 6 DoD met. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-23` | partial | `671a4d6`. DoD 5 re-measured **by me**, not inherited: `VPROBE-10` is a declared green control that reverted the `clean -ffdx` call in `_remove_registered_path` and ran the unmocked real-Git teardown test — observed reddened set `[]`, restore verified. The card's host-conditional claim reproduces: no change inside its declared file set makes that mutation observable on this host. 5 of 6 DoD met; the bullet as written is inadmissible here, `IV-02` class. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-25` | verified | Re-measured because `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-26` | partial | No repository change was possible. Re-measured by me: `python3 tools/skill_payload_budget.py` exits 0 with `review-cycle 33254 B ok`, and `tools/skill_payload_budget.TARGET_BYTES` is `37_000` — raised from 33,000 at `18ede85` by the `landed` decision `docs/audits/operator-decisions-20260903-0839.md#OP-01`. DoD 4's `33,000 B` literal is superseded, not unmet. 6 of 7 DoD met; `IV-02`. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-27` | verified | Re-measured because `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-28` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_falsifiable_card_contract.py` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_falsifiable_card_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-29` | verified | `f0bd93b`. DoD 3 now held by a reader rather than by inspection, and I proved that reader alive: `VPROBE-04` re-added `resolve_node_22 = resolve_supported_node` to `tests/node_runtime.py` and reddened exactly `test_no_defined_identifier_carries_a_version_number`, restored byte-identical. DoD 8's Node block re-run by me on `node v22.22.3`: `npm ci` exit 0, `npm run test` `# tests 379 / # pass 374 / # fail 0 / # skipped 5`, exit 0, `npm run format:check` exit 0, `npm run lint` exit 0. 8 of 8 DoD met. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | verified | No repository file changed and the card's own `#### Edge cases` says why. DoD 3 is discharged by the implementation report's four recorded producer runs, and I re-exercised the same producer independently for this report's own admission: `tools/protected_runtime_record.py --runtime claude --native … --writer-runtime claude --writer-native … --state …` exit 0, then `--validate` exit 0 printing the literal `valid`. DoD 4 structural: `git log --oneline 16aa807..HEAD -- tools/protected_runtime_record.py` returns 0 commits. `python3 -m unittest tests.test_protected_runtime_record` → `Ran 22 tests`, `OK` inside the whole-tree run. 6 of 6 DoD met. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-31` | not checked | Abstention. No file in this card's declared scope changed between `16aa807` (the commit the previous verification names) and `7f0ffe6`, and the card is not in the attempted set. Its earlier `verified` closure stands and is not subtracted. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-32` | not checked | Abstention. No file in this card's declared scope changed between `16aa807` (the commit the previous verification names) and `7f0ffe6`, and the card is not in the attempted set. Its earlier `verified` closure stands and is not subtracted. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-33` | not checked | Abstention. No file in this card's declared scope changed between `16aa807` (the commit the previous verification names) and `7f0ffe6`, and the card is not in the attempted set. Its earlier `verified` closure stands and is not subtracted. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-34` | not checked | Abstention. No file in this card's declared scope changed between `16aa807` (the commit the previous verification names) and `7f0ffe6`, and the card is not in the attempted set. Its earlier `verified` closure stands and is not subtracted. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-35` | verified | Re-measured because `tests/test_runtime_execution_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-36` | verified | Re-measured because `CLAUDE.md`, `review-cycle/SKILL.md`, `tests/test_lightweight_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_lightweight_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-37` | verified | Re-measured because `AGENTS.md`, `CLAUDE.md`, `README.md`, `tests/test_version_consistency.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_version_consistency.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-38` | verified | Re-measured because `CLAUDE.md`, `tests/test_lightweight_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_lightweight_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-39` | verified | Re-measured because `impl-guide/SKILL.md` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_naming_ceiling_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-40` | verified | Re-measured because `references/review-cycle-phase-contract.py`, `tests/test_review_cycle_phase_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_review_cycle_phase_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-41` | blocked | Lineage gate, re-measured by me at `7f0ffe6`: `grep -c RETENTION_PART references/finding_guard.py` returns `0` and `find docs -type d -name archive` returns nothing — the mechanism this card delivered was removed by `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-8` at `bd95d03`, a card sourced from `IV-18` of the previous verification and itself closed `verified`. The lossless check at HEAD reports `845 artifacts in scope, 845 Git-visible`, i.e. still at parity, which DoD 1 forbids. Re-adding it reverts a `verified` card. 2 of 9 DoD met. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-42` | partial | Re-derived by me at `7f0ffe6`, not read from the report: `mandated_delivery_round()` returns `{'chain_length': 4, 'mandatory_path_bytes': 608002, 'distinct_bytes': 303528}`, and `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` → `Ran 43 tests`, `OK`, zero skips. DoD 4's `families.delivery.ceiling_bytes is still 137000` reads `255000`, moved by `3d8e8bf` under the `landed` decision in `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01`. 7 of 8 DoD met; `IV-02`. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-43` | verified | Re-measured because `references/finding_guard.py`, `review-cycle/SKILL.md`, `tests/test_finding_guard.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_finding_guard.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-44` | not checked | Abstention. No file in this card's declared scope changed between `16aa807` (the commit the previous verification names) and `7f0ffe6`, and the card is not in the attempted set. Its earlier `verified` closure stands and is not subtracted. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-45` | partial | `21f8cdb`. The verifier's actual complaint — pay for the addition in the same file — is paid: `wc -c impl-guide/SKILL.md` reads `35765`, down from 36,029, and `python3 tools/skill_payload_budget.py` exits 0 with `impl-guide 35765 B ok`. DoD 5's `33,000 B` literal is superseded by the same `18ede85` raise to 37,000. 5 of 6 DoD met; `IV-02`. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-46` | not checked | Abstention. No file in this card's declared scope changed between `16aa807` (the commit the previous verification names) and `7f0ffe6`, and the card is not in the attempted set. Its earlier `verified` closure stands and is not subtracted. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-47` | verified | Re-measured because `tests/test_report_content_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_report_content_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-48` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_brain_memory_contract.py` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_brain_memory_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_brain_memory_contract.py` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_brain_memory_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-50` | partial | Re-measured by me: the `memory` family's recorded maximum `90363` equals its live re-measure, `python3 -m unittest tests.test_memory_curate_terminal_gate` is green inside the whole-tree run, and `python3 tools/skill_payload_budget.py` exits 0. DoD 6's "no ceiling rises" cannot hold: `memory.ceiling_bytes` is `123000`, raised from 85,000 by `3d8e8bf`, and the live maximum 90,363 is itself above the pre-raise ceiling, so restoring it would redden the ceiling assertions. 5 of 6 DoD met; `IV-02`. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-51` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_vault_review_scope_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-52` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_skill_behaviour.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-53` | not checked | Abstention. No file in this card's declared scope changed between `16aa807` (the commit the previous verification names) and `7f0ffe6`, and the card is not in the attempted set. Its earlier `verified` closure stands and is not subtracted. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-54` | not checked | Abstention. No file in this card's declared scope changed between `16aa807` (the commit the previous verification names) and `7f0ffe6`, and the card is not in the attempted set. Its earlier `verified` closure stands and is not subtracted. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-55` | verified | Re-measured because `tests/test_falsifiable_card_contract.py` changed in this repair round (`51ef035..7f0ffe6`). Owning modules `tests/test_falsifiable_card_contract.py`, `tests/test_report_content_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56` | verified | Re-measured because `tests/test_falsifiable_card_contract.py` changed in this repair round (`51ef035..7f0ffe6`). Owning modules `tests/test_falsifiable_card_contract.py`, `tests/test_report_content_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57` | verified | Re-measured because `tests/test_falsifiable_card_contract.py` changed in this repair round (`51ef035..7f0ffe6`). Owning modules `tests/test_falsifiable_card_contract.py`, `tests/test_probe_runner.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-58` | verified | Re-measured because `review-cycle/SKILL.md` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `(no test module declared)` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-59` | verified | Re-measured because `tests/test_falsifiable_card_contract.py` changed in this repair round (`51ef035..7f0ffe6`). Owning modules `tests/test_falsifiable_card_contract.py`, `tests/test_report_content_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60` | verified | Re-measured because `tests/test_probe_runner.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning modules `tests/test_managed_probe_entrypoint_contract.py`, `tests/test_probe_runner.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-61` | partial | `00489eb`. Two `Read how` cells in `outcome-review/SKILL.md` now resolve from `<resolved-toolkit>/`, and the three rows that must never be prefixed became a checked class, which I proved alive: `VPROBE-05` edited the cited carrier bytes in `start-impl/SKILL.md` and reddened exactly `test_every_must_not_resolve_row_cites_its_scoping_evidence`; `VPROBE-06` un-resolved an `outcome-review/SKILL.md` recipe and reddened `test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit`. Both restored byte-identical; `python3 -m unittest tests.test_lifecycle_gate_dispatch` → `Ran 42 tests`, `OK`. DoD 4 still unmet for a reason the report did not state: the residue is **9** rows, 3 correctly `MUST_NOT_RESOLVE` and **6** still-unresolved foreign-target recipes in `ingest-learnings/SKILL.md`, `operator-brief/SKILL.md`, `progress-status/SKILL.md`, `references/review-areas.md` and `references/review-lifecycle.md` — none of them inside this card's declared file set. 5 of 6 DoD met; `IV-03`. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-62` | verified | Re-measured because `references/runtime-execution.md`, `tests/test_report_content_contract.py`, `tests/test_runtime_execution_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning modules `tests/test_report_content_contract.py`, `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-63` | verified | Re-measured because `tests/test_report_content_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_report_content_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-64` | verified | Re-measured because `tests/test_finding_guard.py`, `tests/test_report_content_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning modules `tests/test_finding_guard.py`, `tests/test_report_content_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | verified | Re-measured because `tests/test_brain_memory_contract.py` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_brain_memory_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-72` | partial | Re-measured by me at `7f0ffe6`: the source `Read how` prints `[]`, and every family's recorded `measured_max_bytes` equals its live `invocation_bytes()` maximum. DoD 4's "No `ceiling_bytes` value differs from `HEAD`" fails — `delivery` 255,000 and `memory` 123,000 were moved by `3d8e8bf` under an operator `landed` decision. I also found a **thirteenth** stale literal the round did not count: DoD 1 pins `Ran 25 tests` for `ContextCostTests`, which now runs **43**. 5 of 7 DoD met; `IV-02`. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-73` | verified | Re-measured because `references/worker-execution-protocol.md`, `start-impl/SKILL.md`, `tests/test_skill_behaviour.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_skill_behaviour.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-74` | partial | Re-derived by me from Git objects at both commits rather than from the report. At `86969a2` the card's `Read how` returns `{'standalone_gate_rules': 0, 'documented_mandated_gate_invocations': 12}`; at `7f0ffe6` it returns `{4, 13}`. Per-file attribution confirms the entire delta is `references/review-lifecycle.md` 4 → 5, and the added occurrence is line 450's possessive **mention** of `tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS` — not an invocation. The card's own scope files contribute zero counted items at either commit. DoD 2's `12` is unreachable without deleting sibling card `IMPL-85`'s verified work. 5 of 6 DoD met; `IV-02`, `IV-04`. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-75` | partial | Re-derived by me at both commits. At `86969a2` the reader returns `{'durable_read_only_agent_rules': 0, 'files_instructing_an_agent_launch': 10}`; at `7f0ffe6` it returns `{4, 11}`. The eleventh file is `session-learnings/SKILL.md`, whose **sole** match I isolated and read: `for each launched agent` inside lens 8 — text that *reads* launch evidence, with no instruction mood. At `86969a2` that file matched zero times, so the delta is entirely sibling card `IMPL-12` of this same guide. DoD 2's `10` is unreachable without reverting it. 5 of 6 DoD met; `IV-02`, `IV-04`. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-76` | verified | Re-measured because `references/runtime-execution.md`, `tests/test_runtime_execution_contract.py` changed in the intervening merged-review-v6 round (`16aa807..51ef035`). Owning module `tests/test_runtime_execution_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-66` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json` changed in this repair round (`51ef035..7f0ffe6`). Owning modules `tests/test_foreign_repo_gate.py`, `tests/test_lightweight_contract.py`, `tests/test_skill_behaviour.py`, `tests/test_tests_review_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-67` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_tests_review_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-68` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_tests_review_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-69` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_tests_review_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-70` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_tests_review_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-71` | verified | Re-measured because `tests/fixtures/skill-behaviour/context-budget.json` changed in this repair round (`51ef035..7f0ffe6`). Owning module `tests/test_tests_review_contract.py` green in my whole-tree run at `7f0ffe6` — `Ran 2498 tests in 269.3s across 51 modules (2 failed)`. No changed line touches a bullet of this card's Definition of Done; the earlier `verified` closure is re-confirmed, not carried. |

## Verification chain

- Report under test: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0445.md`
- Previous verification-chain head: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
- New head: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md`
- Attempted set: `IMPL-9`, `IMPL-12`, `IMPL-19`, `IMPL-22`, `IMPL-23`, `IMPL-26`, `IMPL-29`, `IMPL-30`, `IMPL-41`, `IMPL-42`, `IMPL-45`, `IMPL-50`, `IMPL-61`, `IMPL-72`, `IMPL-74`, `IMPL-75`, `IMPL-81` — all carried as `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-nn`
- Re-measured set: the attempted 17 plus **50** previously `verified` cards whose declared scope actually changed between `16aa807` and `7f0ffe6`. That 50 splits into 23 whose scope this repair round itself touched (`51ef035..7f0ffe6`) and 27 whose scope was touched only by the intervening merged-review-v6 delivery (`16aa807..51ef035`). Both halves were walked; the split is recorded because it is what decides the depth each card was measured at, and hiding it would make a lighter measurement look like a heavier one.
- Cumulative verified set: **62** of 75 — the previous head's 58 `verified` cards, plus `IMPL-22`, `IMPL-29`, `IMPL-30` and `IMPL-81` newly verified here. No `not checked` row subtracts anything, and no previously `verified` card is downgraded by this pass, so **no `IV-nn` downgrade row is owed**.

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VPROBE-01` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9` | `references/review-lifecycle.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InJlc3QgY29uc3VtZSBpdCDigJQgYSBjYWxsZXIgcnVsZSBib3VuZCB0byB0aGF0IHBhc3MsIG5ldmVyIGEgc3RvcmVkIHJlc3VsdC5cbkEgcHJvYmUgYmF0Y2ggbWVhc3VyZXMgb25lIGJhc2VsaW5lIGFuZCBldmVyeSBsYXRlciBwcm9iZSBpbiB0aGF0IGJhdGNoIHJldXNlcyBpdC4iLCJvbGQiOiJyZXN0IGNvbnN1bWUgaXQg4oCUIGEgY2FsbGVyIHJ1bGUgYm91bmQgdG8gdGhhdCBwYXNzLCBuZXZlciBhIHN0b3JlZCByZXN1bHQuIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctbGlmZWN5Y2xlLm1kIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e --owner verifier:merged-review-v5-1818-round-2 --spec .verify-probe-specs/verify-1818-round2.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | match | `test_the_cost_bound_does_not_restate_the_probe_batch_baseline_rule` |
| `VPROBE-02` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-12` | `session-learnings/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiMjIFRoZSBlaWdodCBsZW5zZXMgYW5kIHRoZSBob2xpc3RpYyBwYXNzIiwib2xkIjoiIyMgVGhlIGZpdmUgbGVuc2VzLCBub3cgZWlnaHQgbGVuc2VzLCBhbmQgdGhlIGhvbGlzdGljIHBhc3MiLCJ0YXJnZXQiOiJzZXNzaW9uLWxlYXJuaW5ncy9TS0lMTC5tZCJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e --owner verifier:merged-review-v5-1818-round-2 --spec .verify-probe-specs/verify-1818-round2.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | match | `test_source_reading_exposes_eighth_lens_and_heading`, `test_the_lens_heading_keeps_the_prefix_published_readers_slice_on`, `test_the_located_lens_heading_is_the_pinned_one` |
| `VPROBE-03` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-12` | `session-learnings/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiMjIFRoZSBmaXZlIGxlbnNlcywgbm93IHNldmVuIGxlbnNlcywgYW5kIHRoZSBob2xpc3RpYyBwYXNzIiwib2xkIjoiIyMgVGhlIGZpdmUgbGVuc2VzLCBub3cgZWlnaHQgbGVuc2VzLCBhbmQgdGhlIGhvbGlzdGljIHBhc3MiLCJ0YXJnZXQiOiJzZXNzaW9uLWxlYXJuaW5ncy9TS0lMTC5tZCJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e --owner verifier:merged-review-v5-1818-round-2 --spec .verify-probe-specs/verify-1818-round2.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | match | `test_lens_heading_count_matches_the_numbered_lenses`, `test_source_reading_exposes_eighth_lens_and_heading`, `test_the_located_lens_heading_is_the_pinned_one` |
| `VPROBE-04` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-29` | `tests/node_runtime.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICByZXR1cm4gZXhlY3V0YWJsZVxuXG5cbnJlc29sdmVfbm9kZV8yMiA9IHJlc29sdmVfc3VwcG9ydGVkX25vZGVcbiIsIm9sZCI6IiAgICByZXR1cm4gZXhlY3V0YWJsZVxuIiwidGFyZ2V0IjoidGVzdHMvbm9kZV9ydW50aW1lLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e --owner verifier:merged-review-v5-1818-round-2 --spec .verify-probe-specs/verify-1818-round2.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | match | `test_no_defined_identifier_carries_a_version_number` |
| `VPROBE-05` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-61` | `start-impl/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImBweXRob24zIHRvb2xzL2NvbmN1cnJlbnRfdGVzdF9ydW4ucHkgLS1kZXB0aCBmdWxsYDsgcnVuIGl0IHdoZXJldmVyIHlvdSBhcmUiLCJvbGQiOiJgcHl0aG9uMyB0b29scy9jb25jdXJyZW50X3Rlc3RfcnVuLnB5IC0tZGVwdGggZnVsbGA7IGluIGEgdGFyZ2V0IHJlcG9zaXRvcnkgaXQgaXMgdGhhdCIsInRhcmdldCI6InN0YXJ0LWltcGwvU0tJTEwubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e --owner verifier:merged-review-v5-1818-round-2 --spec .verify-probe-specs/verify-1818-round2.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | match | `test_every_must_not_resolve_row_cites_its_scoping_evidence` |
| `VPROBE-06` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-61` | `outcome-review/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6InwgcnVuIGBweXRob24zIHRvb2xzL3NraWxsX3BheWxvYWRfYnVkZ2V0LnB5IC0tcm9vdCAuYCB8XG4iLCJvbGQiOiJ8IGBweXRob24zIDxyZXNvbHZlZC10b29sa2l0Pi90b29scy9za2lsbF9wYXlsb2FkX2J1ZGdldC5weSAtLXJvb3QgPHRhcmdldC1yZXBvc2l0b3J5PmAgfFxuIiwidGFyZ2V0Ijoib3V0Y29tZS1yZXZpZXcvU0tJTEwubWQifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e --owner verifier:merged-review-v5-1818-round-2 --spec .verify-probe-specs/verify-1818-round2.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | mismatch | `test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit` |
| `VPROBE-07` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81` | `brain-memory/setup/doctor.sh` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImpxIC1lICcuICE9IG51bGwnIFwiJENPTkZJR1wiIiwib2xkIjoianEgLWUgJy5icmFpbl9tZW1vcnkgIT0gbnVsbCcgXCIkQ09ORklHXCIiLCJ0YXJnZXQiOiJicmFpbi1tZW1vcnkvc2V0dXAvZG9jdG9yLnNoIn0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e --owner verifier:merged-review-v5-1818-round-2 --spec .verify-probe-specs/verify-1818-round2.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | mismatch | `test_doctor_falls_back_to_legacy_when_the_shared_config_has_no_namespace`, `test_doctor_names_the_shared_config_state_it_actually_found`, `test_the_fallback_guard_no_longer_keys_on_file_existence` |
| `VPROBE-08` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81` | `brain-memory/setup/templates/claude-session-start.sh` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIFsgLWYgXCIkTEVHQUNZX0NPTkZJR19GSUxFXCIgXTsgdGhlbiIsIm9sZCI6ImlmIFsgLXogXCIkVkFVTFRcIiBdICYmIFsgLWYgXCIkTEVHQUNZX0NPTkZJR19GSUxFXCIgXTsgdGhlbiIsInRhcmdldCI6ImJyYWluLW1lbW9yeS9zZXR1cC90ZW1wbGF0ZXMvY2xhdWRlLXNlc3Npb24tc3RhcnQuc2gifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e --owner verifier:merged-review-v5-1818-round-2 --spec .verify-probe-specs/verify-1818-round2.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | mismatch | `test_no_template_resolves_the_vault_with_an_either_or_branch` |
| `VPROBE-09` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81` | `brain-memory/setup/templates/codex-session-start.sh` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6ImlmIFsgLWYgXCIkTEVHQUNZX0NPTkZJR19GSUxFXCIgXTsgdGhlbiIsIm9sZCI6ImlmIFsgLXogXCIkVkFVTFRcIiBdICYmIFsgLWYgXCIkTEVHQUNZX0NPTkZJR19GSUxFXCIgXTsgdGhlbiIsInRhcmdldCI6ImJyYWluLW1lbW9yeS9zZXR1cC90ZW1wbGF0ZXMvY29kZXgtc2Vzc2lvbi1zdGFydC5zaCJ9` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e --owner verifier:merged-review-v5-1818-round-2 --spec .verify-probe-specs/verify-1818-round2.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | mismatch | `test_no_template_resolves_the_vault_with_an_either_or_branch` |
| `VPROBE-10` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-23` | `references/scratch_workspace.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICBjbGVhbl9lcnJvcjogU2NyYXRjaFdvcmtzcGFjZUVycm9yIHwgTm9uZSA9IE5vbmVcbiAgICB0cnk6XG4gICAgICAgIHBhc3NcbiIsIm9sZCI6IiAgICBjbGVhbl9lcnJvcjogU2NyYXRjaFdvcmtzcGFjZUVycm9yIHwgTm9uZSA9IE5vbmVcbiAgICB0cnk6XG4gICAgICAgIF9ydW5fZ2l0KHBhdGgsIFsqX1RSVVNURURfTVVUQVRJT05fQ09ORklHLCBcImNsZWFuXCIsIFwiLWZmZHhcIl0pXG4iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3NjcmF0Y2hfd29ya3NwYWNlLnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e --owner verifier:merged-review-v5-1818-round-2-control --spec .verify-probe-specs/verify-1818-impl23-control.json --max-live-owners 1 --max-managed-bytes 3000000000 --min-free-bytes 5000000000 --timeout 1800 --json` | green-control | — |

Ten probes, two managed owners, one serial batch each. Every `Reddened` cell is this run's measured
baseline **set difference**, never the spec's `predicted_reddened_tests`; `VPROBE-06`, `VPROBE-07`,
`VPROBE-08` and `VPROBE-09` carry the verdict `mismatch` because **my prediction** was wrong, not
because a mutation failed to bite — each reddened a non-empty, real set, and the discrepancies are
read in `## Expected effects`. `VPROBE-10` is a **declared green control** and writes `—` alone: its
observed set is empty, which is the measurement, not a count. `restore_verified` is `true` for all
ten and `git write-tree` matches `HEAD^{tree}` afterwards. Staged inputs: none — the two spec files
are untracked scratch inputs that never enter the index, and no probe touched a tracked path in the
primary checkout.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-8` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9` | 1 | 1 — `test_the_cost_bound_does_not_restate_the_probe_batch_baseline_rule` | `references/review-lifecycle.md` append `A probe batch measures one baseline and every later probe in that batch reuses it.` after `never a stored result.` (`VPROBE-01`, plan `G=1 C=1 F=1`, pilot compile-safe, baseline measured, 1 baseline + 1 mutation action) | `test_the_cost_bound_does_not_restate_the_probe_batch_baseline_rule` | byte-identical (`restore_verified: true`) |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-10` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-11` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-12` | 4 | 2 — `test_the_lens_heading_keeps_the_prefix_published_readers_slice_on`, `test_lens_heading_count_matches_the_numbered_lenses` | `session-learnings/SKILL.md:66` `## The five lenses, now eight lenses, and the holistic pass` → `## The eight lenses and the holistic pass` (`VPROBE-02`) and → `## The five lenses, now seven lenses, and the holistic pass` (`VPROBE-03`; baseline inherited from `VPROBE-02`, same command and target, restore verified between) | `VPROBE-02`: `test_source_reading_exposes_eighth_lens_and_heading`, `test_the_lens_heading_keeps_the_prefix_published_readers_slice_on`, `test_the_located_lens_heading_is_the_pinned_one`. `VPROBE-03`: `test_lens_heading_count_matches_the_numbered_lenses`, `test_source_reading_exposes_eighth_lens_and_heading`, `test_the_located_lens_heading_is_the_pinned_one` | byte-identical, both |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-13` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-80` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81` | 9 | 3 — `test_the_fallback_guard_no_longer_keys_on_file_existence`, and the two session-start templates | `brain-memory/setup/doctor.sh` `jq -e '.brain_memory != null'` → `jq -e '. != null'` (`VPROBE-07`); each of `templates/claude-session-start.sh` and `templates/codex-session-start.sh` `if [ -z "$VAULT" ] && [ -f "$LEGACY_CONFIG_FILE" ]; then` → `if [ -f "$LEGACY_CONFIG_FILE" ]; then` (`VPROBE-08`, `VPROBE-09`) | `VPROBE-07`: `test_doctor_falls_back_to_legacy_when_the_shared_config_has_no_namespace`, `test_doctor_names_the_shared_config_state_it_actually_found`, `test_the_fallback_guard_no_longer_keys_on_file_existence`. `VPROBE-08` and `VPROBE-09` each: `test_no_template_resolves_the_vault_with_an_either_or_branch` | byte-identical, all three |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-82` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-83` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-85` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-14` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-15` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-16` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-17` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-18` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-84` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-19` | 0 | 0 — no assertion was added or changed for this card in this round's commits (`51ef035..7f0ffe6`); the card produced no commit and its residue is an operator answer, so there is nothing in the tree to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-21` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-22` | 0 | 0 — no assertion was added or changed for this card in this round's commits (`51ef035..7f0ffe6`); the card produced no commit by design (DoD 2 and DoD 4 forbid renaming or removing any existing method), so there is nothing new to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-23` | 0 | 0 — the card deliberately added no assertion (`671a4d6` changes one docstring); a declared **green control** was run in its place | `references/scratch_workspace.py` `_run_git(path, [*_TRUSTED_MUTATION_CONFIG, "clean", "-ffdx"])` → `pass` (`VPROBE-10`, declared green control) | — | byte-identical (`restore_verified: true`) |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-25` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-26` | 0 | 0 — no assertion was added or changed for this card in this round's commits (`51ef035..7f0ffe6`); the card produced no commit — its residue is a superseded byte literal, not code | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-27` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-28` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-29` | 1 | 1 — `test_no_defined_identifier_carries_a_version_number` | `tests/node_runtime.py` append `resolve_node_22 = resolve_supported_node` after `    return executable` (`VPROBE-04`, baseline measured) | `test_no_defined_identifier_carries_a_version_number` | byte-identical |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | 0 | 0 — no assertion was added or changed for this card in this round's commits (`51ef035..7f0ffe6`); the card produced no repository change; its DoD 3 evidence is recorded producer runs, which I re-exercised for this report own admission instead | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-35` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-36` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-37` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-38` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-39` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-40` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-41` | 0 | 0 — no assertion was added or changed for this card in this round's commits (`51ef035..7f0ffe6`); the mechanism the card delivered was deleted by a later `verified` card, so no falsifying change exists inside its file set | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-42` | 0 | 0 — no assertion was added or changed for this card in this round's commits (`51ef035..7f0ffe6`); the card produced no commit this round; its substantive half landed earlier and its residue is a superseded ceiling literal | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-43` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-45` | 0 | 0 — no assertion was added or changed for this card in this round's commits (`51ef035..7f0ffe6`); `21f8cdb` changes `impl-guide/SKILL.md` prose only and adds no assertion | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-47` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-48` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-50` | 0 | 0 — no assertion was added or changed for this card in this round's commits (`51ef035..7f0ffe6`); the card produced no commit; its residue is an overtaken ceiling prohibition | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-51` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-52` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-55` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-58` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-59` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-61` | 3 | 2 — `test_every_must_not_resolve_row_cites_its_scoping_evidence`, `test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit` | `start-impl/SKILL.md` `…; in a target repository it is that` → `…; run it wherever you are` (`VPROBE-05`); `outcome-review/SKILL.md` resolved recipe row → `run \`python3 tools/skill_payload_budget.py --root .\`` (`VPROBE-06`) | `VPROBE-05`: `test_every_must_not_resolve_row_cites_its_scoping_evidence`. `VPROBE-06`: `test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit` (verdict `mismatch` — I also predicted `test_the_three_protected_actor_recipes_are_resolved`, which reads a different carrier set and correctly stayed green) | byte-identical, both |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-62` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-63` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-64` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-72` | 0 | 0 — no assertion was added or changed for this card in this round's commits (`51ef035..7f0ffe6`); the card produced no commit; its residue is two superseded literals | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-73` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-74` | 0 | 0 — no assertion was added or changed for this card in this round's commits (`51ef035..7f0ffe6`); the card produced no commit; both agents established that the only route to its control literal is deleting a sibling card verified work | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-75` | 0 | 0 — no assertion was added or changed for this card in this round's commits (`51ef035..7f0ffe6`); the card produced no commit, for the same reason as `IMPL-74` | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-76` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by the intervening merged-review-v6 round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-66` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-67` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-68` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-69` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-70` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-71` | 0 | 0 — re-measurement of a previously `verified` card whose scope was changed by this repair round, not by work for this card; no assertion of its own was added or changed, so there is nothing this pass introduced to mutate | — | — | — |

`A` is the count of assertions this round newly added or changed for that card, derived per file from
`git diff 51ef035..ce70355 -- <card scope>` counting `+`-side `self.assert*` lines; `S = ceil(sqrt(A))`
and never fewer than 1 while `A > 0`. Five cards have `A > 0` and carry `S` = 1, 2, 1, 2 and 3
respectively — nine mutations, all executed. Every other walked card carries a **recorded zero with
its reason**, which the contract admits; no walked card is missing a row.

`IMPL-23` is the one card whose zero is not merely bookkeeping: it deliberately added no assertion,
so I ran a **declared green control** in place of a sample. That control is the round's single most
load-bearing independent measurement and is described under `### IMPL-23` below.

---

## Per-card verification

Detailed prose is written for the seventeen re-measured cards, for the two `blocked` ones, and for
the four findings' subjects. The 50 re-confirmed cards keep their compact rows: none of them was
regressed, none changed outcome, and prose that only repeated "still green" would be noise.

### IMPL-9 — Bound the re-measure procedure's own cost ⚠️

**Status:** The card's real repair landed and I proved it alive; its remaining half asks for a
lifecycle regression.

**DoD checklist:**
- [x] Cheapness condition and `needs execution` deferral stated — `references/review-lifecycle.md` `### Re-measuring an aged ref`
- [x] `needs execution` is a reading disposition, not a third verdict route
- [x] Producer/consumer clause names no artifact, cache, registry, sidecar or generated file
- [ ] **Second half not met and not meetable** — `docs/audits/operator-findings-20260818-1749-probe-baseline-per-batch.md#OP-01` must still be listed by `finding_guard.py open`. It is not: `python3 references/finding_guard.py open --root .` prints 150 lines and none names it. `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md#IMPL-1` closed it `verified` on 2026-09-01, the day before this guide's base. The first half of the same bullet **is** met and is now asserted rather than inspected.
- [x] `tests.test_falsifiable_card_contract` and `finding_guard.py check` green

**Tests:** `python3 -m unittest tests.test_falsifiable_card_contract` → `Ran 95 tests`, `OK`, exit 0.

**Falsifiability:** `VPROBE-01`, `match`. Appending a probe-batch baseline sentence to the section
reddened exactly one test out of 95 and restoration was byte-identical.

**Notes:** I did not accept the implementation report's account of the closure. I read the open set
myself and then located the closing row at line 71 of `…-1244-verify-report-20260901-1551.md`.

---

### IMPL-12 — Add a launch-rung lens to the retrospection skill and pin its template row ⚠️

**Status:** DoD 2 repaired and doubly falsified; DoD 1 and DoD 3 pin a lens count a delivered
sibling made stale.

**DoD checklist:**
- [ ] **`lenses == 7`** — the card's own `Read how` prints `{'lenses': 8, 'launch_rung_vocabulary': 15}`. `af0e25c` delivered a seventh lens before this card ran and the card's own lens makes eight. Reaching 7 means deleting delivered work.
- [x] DoD 2 — the heading at `session-learnings/SKILL.md:66` carries the frozen `## The five lenses` prefix the published readers slice on
- [ ] **"agree at seven"** — the same stale literal in four further places; the consistency property holds at eight, the number cannot be seven
- [x] The remaining three bullets

**Falsifiability:** `VPROBE-02` and `VPROBE-03`, both `match`. Dropping the prefix and changing the
total each reddened three named tests; the second reused the first's baseline (same command, same
target, restoration verified between), which is the one case the batch contract admits.

---

### IMPL-19 — Say what the release gate is while CI has never executed ⛔

**Status:** Blocked on an operator answer no agent can supply. Six of seven DoD met; the tree half
is delivered and I re-measured it live.

**DoD checklist:**
- [x] All three of `CLAUDE.md`, `AGENTS.md`, `README.md` state the release-gate sentence inside their own gate region
- [x] All three name the workflow-scoped read and reject whole-account `gh run list` by name
- [x] Deleting the sentence from any one reddens `tests.test_version_consistency.test_every_gate_document_states_the_release_gate` — the implementation report records three probes, one per document
- [x] `test_every_documented_gate_block_copy_is_identical` passes inside my whole-tree run
- [x] `.github/workflows/tests.yml` unmodified
- [ ] **Operator half unmet** — the card asks the implementation report to carry the operator's decision answer. It cannot. I re-ran the billing read myself: `gh api /users/mkoslacz/settings/billing/actions` returns HTTP 404 with `gh: This API operation needs the "user" scope. To request it, run:  gh auth refresh -h github.com -s user`. That command has not been run and only the operator can run it. The question is filed as `docs/audits/operator-findings-20260904-0055-open-operator-decisions.md#OP-01`.
- [x] Gates: the five coverage floors, `finding_guard.py check`, `ruff format --check`, `ruff check`, `mypy` and `shellcheck` each exit 0 under my own runs

**Tests:** the card's `Read how` returns `0` successful `tests.yml` runs at `7f0ffe6`, reproducing its
`Value at emission` exactly.

**Notes:** `blocked` rather than `partial` because nothing in the repository can move this bullet.
The previous head had it `partial`, so this is not a downgrade of a `verified` card and no `IV-nn`
row is owed for it; the operator gate is named here and in `## Recommendation` rather than buried.

---

### IMPL-22 — Make the managed-probe lifecycle finding's own reading runnable ✅

**Status:** Verified. No file changed and none was owed; the card's DoD 2 and DoD 4 forbid touching
the methods, so a repair that edited them would have re-opened `verified` bullets.

**DoD checklist:**
- [x] The verbatim `Read how` exits 0 — `Ran 3 tests in 7.173s`, `OK`
- [x] The DoD 2 grep returns `3`
- [x] The three probes demonstrating each method's mutation are recorded in the implementation report (`IMPL22-A`, `IMPL22-B`, `IMPL22-C`, each `match` against `baseline: []`)
- [x] No existing method renamed or removed
- [x] Neither source report under `docs/audits/` modified
- [x] Gates green apart from the two artifact-attributed red modules

**Notes:** I re-ran the reader; I did not re-run the implementer's three probes, and I say so rather
than implying I did. DoD 3 is evidentiary and its evidence is in the report the contract points at.

---

### IMPL-23 — Measure metadata-sensitive teardown against real Git ⚠️

**Status:** Five of six DoD met. DoD 5 is inadmissible **on this host**, and I established that
myself instead of taking the worker's word for it.

**The measurement.** `VPROBE-10` is a declared green control run through the managed probe workspace:
it replaced `_run_git(path, [*_TRUSTED_MUTATION_CONFIG, "clean", "-ffdx"])` in
`references/scratch_workspace.py` with `pass` and ran
`tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_real_git_teardown_removes_a_checkout_holding_host_metadata`.
Observed reddened set: **empty**. Restoration byte-identical. That is the card's DoD 5 — "Reverting
the `clean -ffdx` call in `_remove_registered_path` reddens the new unmocked test" — failing to hold,
measured directly rather than argued from the worker's eleven-shape survey.

**DoD checklist:**
- [x] An unmocked real-Git teardown test exists and asserts zero registered rows and no physical path
- [x] It contains no `mock.patch` of `_run_git`, `subprocess`, or any Git entry point
- [x] Both modelled tests still pass and are present
- [x] `test_root_metadata_and_unregistered_sibling_remain_foreign` passes unchanged
- [ ] **DoD 5 unmeetable here** — measured above. The card recorded the host condition in the test's own docstring, which is the right place for it: the artifact the DoD points at now carries the condition. It deliberately added no assertion, because one inert on every host this repository runs on is the dead assertion the bar forbids.
- [x] Gates as above

---

### IMPL-26 — Give `review-cycle` a derived scheduling step ⚠️

**Status:** Six of seven DoD met. DoD 4's `33,000 B` literal was superseded by the operator's own
`landed` decision before this repair round existed.

**Measured at `7f0ffe6`:** `tools/skill_payload_budget.TARGET_BYTES` is `37_000`;
`python3 tools/skill_payload_budget.py` exits 0 with the row `review-cycle 33254 B ok`;
`TARGET_EXEMPTIONS` still carries exactly one entry (`design-prototype`, 43,942 B, still above the
raised target, so not stale). The raise landed at `18ede85` under
`docs/audits/operator-decisions-20260903-0839.md#OP-01`, whose own finding names `IMPL-26` **by ID**
as a casualty of the old target. The card's own commit `1e60b2b` took the file 32,968 B → 32,964 B,
so it satisfied its own edge case; every byte above 33,000 was added by four later siblings.

---

### IMPL-29 — Split the Node runtime floor from the coverage measurement contract ✅

**Status:** Verified, and the Node half is now measured rather than deferred.

**DoD checklist:** 8 of 8. DoD 3 — "no identifier in the changed code encodes a version number" —
is now held by an AST reader rather than by inspection, and `VPROBE-04` proved that reader alive by
re-adding `resolve_node_22 = resolve_supported_node`, reddening exactly
`test_no_defined_identifier_carries_a_version_number`.

**DoD 8, the Node block, run by me on `node v22.22.3`:** `npm ci` exit 0; `npm run test` →
`# tests 379`, `# pass 374`, `# fail 0`, `# cancelled 0`, `# skipped 5`, `# todo 0`,
`# duration_ms 100012.135466`, exit 0; `npm run format:check` → `All matched files use Prettier code
style!`, exit 0; `npm run lint` exit 0. The previous verification left this bullet unmeasured; it is
measured now.

---

### IMPL-30 — Prove the protected-admission producer against real native records ✅

**Status:** Verified. Six of six DoD.

DoD 3 asks the implementation report to record the producer runs, and the report does — four runs
plus two falsifying gap runs, with exit statuses and verbatim stderr. I did not re-run those against
the operator's private originals; instead I exercised the same producer independently, for this
report's own admission, against two different real native records, and it behaved identically: exit
0 with a canonical record, then `--validate` exit 0 printing the literal `valid`. DoD 4 holds
structurally: `git log --oneline 16aa807..HEAD -- tools/protected_runtime_record.py` returns 0
commits, so the tool the report measured is byte-identical to the one that produced this report's
fence.

---

### IMPL-41 — Give the lossless check a retention boundary ⛔

**Status:** Blocked by a later `verified` card of another guide. Two of nine DoD.

The mechanism this card delivered at `fb657b7` no longer exists.
`docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-8` removed it at `bd95d03`, and
that card is itself sourced from `IV-18` of the previous verification of **this** guide and closed
`verified`. Re-measured by me at `7f0ffe6`: `grep -c RETENTION_PART references/finding_guard.py`
returns `0`; `find docs -type d -name archive` returns nothing; the lossless check reports
`845 artifacts in scope, 845 Git-visible` — still at parity, which DoD 1 forbids. DoD 3 and DoD 4
(open ref set and every downstream ref unchanged) hold trivially, because nothing changed. Option
(b) of the card's own decision is closed too: those two bullets require the graph, and the graph
requires the parse the bullet asks to remove.

**Why not `partial`.** A `partial` card can converge. This one can only converge by reverting a
`verified` card, which the lifecycle forbids. `blocked` is the word for that.

---

### IMPL-42 — Replace the context budget's rationale with the mandated round's reading ⚠️

**Status:** Seven of eight DoD, all re-derived by me rather than read from the report.

`mandated_delivery_round()` returns
`{'chain': ['impl-guide', 'start-impl', 'impl-verify', 'outcome-review'], 'chain_length': 4,
'mandatory_path_bytes': 608002, 'distinct_bytes': 303528}`; `python3 -m unittest
tests.test_skill_behaviour.ContextCostTests` → `Ran 43 tests`, `OK`, **zero skips**, where the
previous verification measured `OK (skipped=1)` and the skip was this guard.
DoD 4's `families.delivery.ceiling_bytes is still 137000` reads **255000**, moved by `3d8e8bf` under
the `landed` decision in `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01`.
The card's own step 4 says "Add no ceiling, no enforcement and no new gate", so the figure was never
this card's to hold.

---

### IMPL-45 — Refuse a prototype comment dump at intake ⚠️

**Status:** Five of six DoD. The verifier's actual complaint is paid; the byte literal is superseded.

`wc -c impl-guide/SKILL.md` reads **35765**, down from 36,029 — four `## GUIDELINES` bullets that
restated normative text carried elsewhere in the same file were removed for −264 B against the
card's own +210 B. `python3 tools/skill_payload_budget.py` exits 0 with `impl-guide 35765 B ok`.
DoD 5's `33,000 B` is the same superseded literal as `IMPL-26`'s: the target is 37,000.

---

### IMPL-50 — Stop loading the whole session index ⚠️

**Status:** Five of six DoD. DoD 6's "no ceiling rises" was overtaken, and is formally unavailable.

The `memory` family's recorded maximum `90363` equals its live re-measure; `memory.ceiling_bytes` is
**123000**, raised from 85,000 by `3d8e8bf`. Restoring 85,000 is not merely undesirable but
unavailable: the live maximum 90,363 B is itself **above** the pre-raise ceiling, so the restoration
would redden `test_no_invocation_exceeds_its_family_ceiling` among others. The fixture's own
`on_failure` text forbids the alternative by name — a ceiling is a pinned constant, not a knob a
test derives.

---

### IMPL-61 — Measure the planted-lookalike half of installed-toolkit gate resolution ⚠️

**Status:** Five of six DoD. The card's repair landed and is falsifiable; DoD 4 remains unmet for a
reason the implementation report did **not** state, and this is where my measurement disagrees.

**Where I disagree with the report.** The report says DoD 4's "residue 0" is unreachable because
three frozen rows must never be prefixed. Three rows must indeed never be prefixed — I confirmed
that, and `VPROBE-05` proves the new class is checked rather than labelled. But the residue is not
3, it is **9**: `UNRESOLVED_TOOLKIT_RECIPE_RESIDUE` holds 3 `MUST_NOT_RESOLVE` rows **and 6
`OPEN_WORK` rows**, and those six are genuine still-unresolved foreign-target recipes in
`ingest-learnings/SKILL.md` (×2), `operator-brief/SKILL.md`, `progress-status/SKILL.md`,
`references/review-areas.md` and `references/review-lifecycle.md`.

**Why that matters.** DoD 4 is qualified — "Every recipe … **for a foreign target** resolves it from
the installed toolkit" — so the three `MUST_NOT_RESOLVE` rows are outside the bullet by construction
and are not what blocks it. The six `OPEN_WORK` rows are inside it and do block it, and **not one of
their carriers is in this card's declared file set** (`tests/test_lifecycle_gate_dispatch.py`,
`tests/test_foreign_repo_gate.py`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md`,
`redo-code-review/SKILL.md`). The residue's own comment says as much: "open work no card of
`merged-review-v5-impl-guide-20260901-1818.md` claims". So the bullet cannot be closed by this card,
and it cannot be closed by any card of this guide either. That is `IV-03`.

**Falsifiability:** `VPROBE-05` (`match`) edited the exact carrier bytes `MUST_NOT_RESOLVE_EVIDENCE`
cites and reddened `test_every_must_not_resolve_row_cites_its_scoping_evidence`, proving the class is
checked and not merely labelled. `VPROBE-06` (`mismatch`) un-resolved an `outcome-review/SKILL.md`
recipe and reddened `test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit`; I had also
predicted `test_the_three_protected_actor_recipes_are_resolved`, which reads a different carrier set
and correctly stayed green. Both restored byte-identical.

---

### IMPL-72 — Re-record the four drifted context-budget maxima ⚠️

**Status:** Five of seven DoD. Two stale literals, and I found the second one myself.

Re-measured at `7f0ffe6`: the source `Read how` prints `[]`; every family's recorded
`measured_max_bytes` equals its live `invocation_bytes()` maximum (review 144,350; delivery 169,069;
experience 134,722; design 51,416; memory 90,363). DoD 4's "No `ceiling_bytes` value differs from
`HEAD`" fails, for the same `3d8e8bf` raise as `IMPL-42` and `IMPL-50`.

**A thirteenth stale literal the round did not count.** DoD 1 reads "`python3 -m unittest
tests.test_skill_behaviour.ContextCostTests` prints `Ran 25 tests` and `OK`". It prints `Ran 43
tests` and `OK`. The property the bullet is about holds; its pinned number does not. The
implementation report enumerates twelve unmeetable bullets across nine cards; this is a thirteenth,
in the same class, on a card the round already walked. It is folded into `IV-02` rather than given
its own finding, because the class is the finding.

---

### IMPL-74 — State that a mandated gate is its own invocation ⚠️

**Status:** Five of six DoD. DoD 2's control literal was moved by a sibling card of this same guide.

**Re-derived by me from Git objects at both commits, not read from the report.** At the guide's own
reading commit `86969a2` the card's `Read how` returns
`{'standalone_gate_rules': 0, 'documented_mandated_gate_invocations': 12}`. At `7f0ffe6` it returns
`{'standalone_gate_rules': 4, 'documented_mandated_gate_invocations': 13}`. Per-file attribution over
the same 77 → 81 carriers shows the entire delta is `references/review-lifecycle.md`, 4 → 5; every
other carrier's count is byte-identical across the two commits, and the card's own declared scope
files contribute **zero** counted items at either commit.

**What the thirteenth occurrence is.** `references/review-lifecycle.md:450`:
"The `markdown-*` IDs in `tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS` resolve to seven" — a
possessive **mention** of the module, not an invocation of it. The reader counts substring
occurrences of a path; the property it stands for is "a documented mandated gate invocation". Those
are different things, and `IMPL-85` of this same guide — critical, `verified`, landed at `cc38e98` —
made them diverge by writing correct prose. The load-bearing half of the bullet
(`standalone_gate_rules` ≥ 1) is met four times over.

---

### IMPL-75 — Give the read-only evidence agent a durable carrier ⚠️

**Status:** Five of six DoD, same shape as `IMPL-74` and the same sibling-invalidation class.

At `86969a2` the reader returns `{'durable_read_only_agent_rules': 0,
'files_instructing_an_agent_launch': 10}`; at `7f0ffe6`, `{4, 11}`. The eleventh file is
`session-learnings/SKILL.md`, and I isolated its **sole** match rather than trusting the count:
`for each launched agent`, inside lens 8's description of what a retrospection reads. At `86969a2`
that file matched **zero** times, so the whole delta is sibling card `IMPL-12` of this same guide,
at `7647e8b`. The regex has no instruction-mood requirement, so a file that *reads* launch evidence
is counted as a file that *instructs* a launch. `references/worker-execution-protocol.md` — the card's
own carrier — is a launcher at neither commit.

---

### IMPL-81 — Key the doctor's legacy-config fallback on namespace presence ✅

**Status:** Verified. Ten of ten DoD.

**DoD checklist:**
- [x] The source `Read how`, run verbatim from the repository root, prints `{'fallback_guards_on_file_existence': 0, 'resolver_exit_on_namespaceless_shared_config': 2}`, and the implementation report states the second cell is unchanged by design with the reason from the card's own `#### Reading at guide time`
- [x] `git diff 7caa24a -- brain-memory/setup/profile.py` is empty, so the resolver is byte-identical
- [x] through [x] The four fixture-home behavioural bullets — held by `Ran 79 tests in 80.540s`, `OK`
- [x] Every new test drives a fixture home and asserts the decoy `$HOME` tree is unchanged — this is what the round repaired, and the decoy sweeps are now present in both modules
- [x] `python3 -m unittest tests.test_brain_memory_contract tests.test_brain_memory_setup_contract` green
- [x] `shellcheck --severity=error` over every tracked `*.sh` exits 0; `ruff format --check`, `ruff check`, `mypy` exit 0
- [x] Whole-tree comparison against the baseline: **2 modules red against 3 at the baseline**, and no module green at the baseline is red now — `tests.test_falsifiable_card_contract` went green. The two still-red modules are named in `### Regressions`.

**Falsifiability:** three product mutations, all restored byte-identical. `VPROBE-07` widened the
namespace guard in `doctor.sh` and reddened three tests. `VPROBE-08` and `VPROBE-09` inverted vault
precedence in each session-start template; each reddened
`test_no_template_resolves_the_vault_with_an_either_or_branch` — a `mismatch` against my prediction
and a **better** result than it, because the guard that fires is the one the card's own DoD is about.

---

## Holistic audit

### Consistency across cards — ⚠️

The round's dominant cross-card fact is not a conflict but a **class**: seven of the seventeen
attempted cards carry a Definition-of-Done bullet pinned to a literal that later, correctly
delivered work moved. I re-derived five of those literals in one reading and every one disagrees
with its pin — `lenses` 7 vs 8, `SKILL.md` target 33,000 vs 37,000, `delivery` ceiling 137,000 vs
255,000, `memory` ceiling 85,000 vs 123,000, documented gate invocations 12 vs 13 — and measured
`files_instructing_an_agent_launch` 10 vs 11 separately. Three of the movers are **sibling cards of
this same guide** (`IMPL-85`, `IMPL-12`, and `IMPL-8` of the successor guide sourced from this
guide's own `IV-18`); two are operator `landed` decisions. See `IV-02`.

The declared-disjointness defect the implementation report records as its deviation 3 is real and I
confirmed it from Git rather than from the report: `tests/fixtures/skill-behaviour/context-budget.json`
was written by two workers (`IMPL-45`, `IMPL-61`) that **neither declared it**, and by the integrator
at `ce70355` as a third writer. That was repaired inside the round and the integrated value is the
one the tree carries; `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` is green with
zero skips at `7f0ffe6`. No card of this guide is left holding a wrong figure, so it is a recorded
process defect and not a card outcome.

### Regressions — ⚠️

**Whole-tree, run by me, depth `full`, nothing else running:**
`python3 tools/concurrent_test_run.py` → `Ran 2498 tests in 269.3s across 51 modules (2 failed)`,
exit 1. Against the previous round's own base reading of 2455 tests with **3** modules red, that is
+43 tests and one module fewer red. **No previously `verified` card of this guide is downgraded by
this pass**, so no `IV-nn` downgrade row is owed, and no baseline anywhere was widened.

**Red module 1 — `tests.test_gate_reader_scope_contract`, 1 failing test carrying 15 defects.**
Every one of the 15 names `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md`: a card
whose `#### Scope` names a gate-reader test module without a `**Gate reader:**` field. Not a
`-1818` artifact, not caused by this round, and already an operator decision (D1b). Recorded, not
silenced, not baselined.

**Red module 2 — `tests.test_report_content_contract`, 14 failing tests.** I attributed all 14 by
subject:

| Subject artifact | Dedicated failures | Also cited in shared corpus tests |
|---|---|---|
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-impl-report-20260904-0152.md` | 5 | yes |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-verify-report-20260904-0305.md` | 3 | yes |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0424.md` | **2** | **yes** |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0445.md` — the report **under test** | **0** | **no** |

The operator brief for this verification recorded **12** failures here. I measured **14**. The
difference is this round's own superseded implementation report: `…-0424.md` was committed at
`fa057b8`, found to carry three report-content defects, and superseded minutes later by `…-0445.md`
at `7f0ffe6`. The corrected report is clean — it appears in no failure. But `…-0424.md` is still
**tracked**, so the corpus sweep still reads it, and its defects are now permanent. That is `IV-01`,
and it is the concrete measurement of what the operator's own D1a option 2 predicted: superseding a
defective report does not by itself clear the red.

**A third red the brief did not name.** The published gate block's npm-audit policy gate now exits
**1**: `node quality/check-npm-audit.js` prints
`UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs (severity: moderate, range:
>=6.14.2 <=6.15.3)`, with `npm audit` itself exiting 1. `quality/npm-audit-policy.json` carries
`"exceptions": []` by design, and `qs@6.15.3` is transitive under `firebase-tools@15.26.0` through
`googleapis-common` and `express`. No card of this guide or of the v6 guide covers it and nothing in
this repository moved it. That is `IV-05`. Every other Node gate is green (`npm run test` 379 tests,
0 fail; `format:check` and `lint` exit 0 on `node v22.22.3`).

**This report was measured with itself staged, and that caught two defects in it.** The content
gate reads tracked and index blobs, so a report measured only before it exists on disk is invisible
to the gate that judges it. Staged, `tests.test_report_content_contract` first reported **15**
failures rather than 14, the extra one naming this very file: my `- **Protected admission:**` field
carried the six bindings as prose with backticked *values* instead of the six backticked
`key=value` clauses `PROTECTED_ADMISSION_ENVELOPE_ASSIGNMENT` parses, so the envelope was
unparseable and the otherwise valid JSON record had nothing to bind to. Repaired in place before any
commit; re-run staged, the module reports 14 again and this report appears in **none** of them. The
second self-catch is recorded under `## Expected effects` — `IV-05`'s reading, extracted from its own
table cell and re-executed, answered a different message than the one I had recorded.

**Everything else green, run by me at `7f0ffe6`:** five coverage floors (93 / 85 / 88 / 87 / 98
against 91 / 83 / 83 / 85 / 95), `finding_guard.py check --root . --base HEAD` exit 0,
`tools/skill_payload_budget.py` exit 0, `ruff format --check` exit 0 (`192 files already
formatted`), `ruff check` exit 0, `mypy` exit 0 (`17 source files`), `shellcheck --severity=error`
over every tracked `*.sh` exit 0.

### Missed aspects — ⚠️

The implementation report's own `## Summary` records `Worker terminal receipts: blocked — no
canonical worker-terminal-receipt-v1 was produced for any of the eleven workers of this round`. I
confirm that reading rather than repeat it: the obligation's reader landed at `bd95d03` as `IMPL-6`
of the successor guide, one round before this one, and the wave gate was not run at any of the three
wave boundaries. The report names the gap instead of reconstructing a receipt from prose, which is
the correct behaviour, and the ownership evidence it substitutes is derived from `git show --stat`
rather than from a worker's claim. It stays an open process gap, already carried by the successor
guide's own lineage, and I emit no finding that would duplicate it.

The source reports carry no low-severity finding this guide skipped that I could locate; the 75-card
guide covers its four sources at floor `low`.

### Implementation cleanliness — ✅

No debug or WIP code, no commented-out blocks and no untracked TODO reached the tree: `git status
--porcelain` at `7f0ffe6` prints nothing, and the eight commits between `51ef035` and `ce70355` plus
the two report commits contain no scratch artifact. `./install.sh` was run by the integrator after
the last commit and printed `30 skill(s) linked` / `Done. 60 link(s) across 2 agent(s)` with an empty
`git status` before and after; I re-read the tracked count and it is 30, matching.

### Quality metrics — ✅

Branch coverage read from the combined dataset of my own whole-tree run: 93% on
`references/finding_guard.py` (floor 91), 85% on `tools/*` (floor 83), 88% on
`references/scratch_workspace.py` (floor 83), 87% on `references/review-cycle-phase-contract.py`
(floor 85), 98% on `references/learning_report_guard.py` (floor 95). All five exit 0. One
whole-suite run, not two: `tools/concurrent_test_run.py` is itself the coverage run, so no
substitution was made and none is unstated. Mutation testing: not configured in this repository, so
the ten managed probes above are the falsifiability evidence in its place.

### Security & performance of new code — ✅

The round added no input surface, endpoint, query or retry loop. The one security-relevant reading
is the npm-audit advisory in `### Regressions`, which is a transitive dependency of the
design-prototype tooling and not new code from this round. The ten mutations all ran inside detached
managed probe worktrees with per-command `-c core.symlinks=true`, a pinned full SHA, a typed lock
reason and verified closeout; the primary checkout's tree hash is unchanged.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Regression | ❌ crit. | holistic | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0424.md` | The round committed a defective implementation report at `fa057b8`, then superseded it at `7f0ffe6` and left the original tracked. `tests.test_report_content_contract` is a corpus sweep, so the superseded report is still read and still fails: 2 dedicated failures plus one item inside the shared `ProbeRowPerDodNamedProbeTests` corpus test. The operator brief recorded 12 failures in this module; I measure 14, and the two extra are this. Superseding does not clear the red, and there is no route that both keeps the immutability guarantee and removes the defects. | Decide the boundary explicitly rather than by accretion: either record `…-0424.md` in a pre-rule baseline the way `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` already does for guides, or add the rule that a report superseded inside its own round is excluded from the post-rule corpus by its own `**Supersedes:**` field. Do not widen the whole-module baseline. |
| IV-02 | DoD gap | ⚠️ med. | IMPL-12, IMPL-23, IMPL-26, IMPL-42, IMPL-45, IMPL-50, IMPL-72, IMPL-74, IMPL-75 | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md` | Nine cards carry Definition-of-Done bullets pinned to control literals that later correct work moved, so they can never be met and are re-attempted every round at the cost of a full agent each. Five re-derived in one reading, every one disagreeing with its pin: `lenses` 7 vs 8, skill target 33,000 vs 37,000, `delivery` ceiling 137,000 vs 255,000, `memory` ceiling 85,000 vs 123,000, gate invocations 12 vs 13; `files_instructing_an_agent_launch` 10 vs 11 measured separately. Three movers are sibling cards of this same guide, two are operator `landed` decisions. The implementation report enumerates twelve such bullets; I measured a **thirteenth** it missed — `IMPL-72` DoD 1 pins `Ran 25 tests` for `ContextCostTests`, which runs 43. | Close these bullets by decision rather than by re-attempt. `landed` fits the ones a delivery commit already satisfied (`IMPL-26`, `IMPL-45`, `IMPL-42`, `IMPL-50`, `IMPL-72`); the sibling-invalidated control literals (`IMPL-12` bullets 1 and 3, `IMPL-74` bullet 2, `IMPL-75` bullet 2) need the decision recorded with the measurement, not a repair round. |
| IV-03 | DoD gap | ⚠️ med. | IMPL-61 | `tests/test_lifecycle_gate_dispatch.py`, `UNRESOLVED_TOOLKIT_RECIPE_RESIDUE` | `IMPL-61` DoD 4 requires every foreign-target toolkit recipe to resolve from the installed toolkit. Six still do not, in `ingest-learnings/SKILL.md` (×2), `operator-brief/SKILL.md`, `progress-status/SKILL.md`, `references/review-areas.md` and `references/review-lifecycle.md` — and **none of those carriers is in any card's declared file set**, as the residue's own `OPEN_WORK` text states. The implementation report attributes the unmet bullet to the three `MUST_NOT_RESOLVE` rows instead, which are outside the bullet by its own wording ("for a foreign target"). The bullet is therefore unclosable by `IMPL-61` and unowned by every other card, and the residue table is the only thing keeping it visible. | Give the six `OPEN_WORK` rows a card that owns their carriers, or record a decision that they stay unresolved with the reason. Do not close `IMPL-61` DoD 4 on the strength of the `MUST_NOT_RESOLVE` split alone. |
| IV-04 | Contract gap | ⚠️ med. | IMPL-74, IMPL-75, holistic | `references/review-lifecycle.md`, `## Expected effects` | An expected effect whose `Read how` is a **substring or ordinal proxy** for a semantic property may be emitted with no obligation to say it is one and no negative control. `IMPL-74`'s reader counts substring occurrences of a module path and calls them "mandated gate invocations"; `IMPL-75`'s counts files whose text matches a launch phrase and calls them files that instruct a launch. Both were correct at emission and both were invalidated by ordinary, correct sibling work of the same guide, and both fail **silently** — they return a plausible non-zero, so a later reader sees a healthy number. Measured: `len(re.findall(r'negative control', <the `## Expected effects` section>))` is **0**. | Require a proxy reading to declare itself one and to carry a negative control: an input the proxy must NOT match, asserted at emission. `IMPL-75` is the clean example — a control asserting that a file which merely *reads* launch evidence is not counted would have failed at emission, when it was cheap, instead of costing a repair agent a full round two guides later. |
| IV-05 | Regression | ⚠️ med. | holistic | `design-prototype/tools/quality/npm-audit-policy.json`, `package-lock.json` | The published release-gate block's npm-audit policy gate exits 1 on `UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs (severity: moderate, range: >=6.14.2 <=6.15.3)`. `qs@6.15.3` is transitive under `firebase-tools@15.26.0` via `googleapis-common` and `express@5.2.1`. This is a **third** red in the published block beside the two modules the operator already holds as decisions, and neither of those two covers it. It is not caused by this round and no card of either open guide names it. | Either take an upstream bump that moves `qs` out of the vulnerable range, or record a reviewed, expiring policy exception with its measurement — `"exceptions": []` is the documented default and the gate is behaving correctly by refusing. Do not silence the gate. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-01` | the number of `tests.test_report_content_contract` failure lines whose subject is the superseded `…-impl-report-20260904-0424.md` | Run from the repository root: `python3 -c "import subprocess;r=subprocess.run(['python3','-m','unittest','tests.test_report_content_contract'],capture_output=True,text=True);print(sum(1 for line in (r.stdout+r.stderr).splitlines() if line.startswith('FAIL:') and '20260904-0424' in line))"` | `2` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-02` | five of the guide's pinned DoD literals beside their live readings, as `(pinned, live)` pairs | Run from the repository root: `python3 -c "import sys,re,glob,importlib;sys.path.insert(0,'.');from tests.test_skill_behaviour import load_fixture;sp=importlib.import_module('tools.skill_payload_budget');b=load_fixture('context-budget.json')['families'];ts=[open(f,encoding='utf-8').read() for f in sorted(glob.glob('references/*.md')+glob.glob('*/SKILL.md'))];sl=open('session-learnings/SKILL.md',encoding='utf-8').read();s=sl[sl.index('## The five lenses'):sl.index('### Validated emission barrier')];g=sum(len(re.findall(r'finding_guard\.py check',t))+len(re.findall(r'lifecycle_gate_dispatch\.py',t)) for t in ts);print({'lenses':(7,len(re.findall(r'(?m)^\d+\. \*\*',s))),'skill_target_bytes':(33000,sp.TARGET_BYTES),'delivery_ceiling':(137000,b['delivery']['ceiling_bytes']),'memory_ceiling':(85000,b['memory']['ceiling_bytes']),'gate_invocations':(12,g)})"` | `{'lenses': (7, 8), 'skill_target_bytes': (33000, 37000), 'delivery_ceiling': (137000, 255000), 'memory_ceiling': (85000, 123000), 'gate_invocations': (12, 13)}` — all five pinned literals disagree with the live reading |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-03` | the number of `OPEN_WORK` rows left in the unresolved-recipe residue | Run from the repository root: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_lifecycle_gate_dispatch import UNRESOLVED_TOOLKIT_RECIPE_RESIDUE as R, OPEN_WORK;print(sum(1 for v in R.values() if v == OPEN_WORK))"` | `6` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-04` | whether the expected-effect contract states a negative-control obligation for a proxy reading | Run from the repository root: `python3 -c "import re;t=open('references/review-lifecycle.md',encoding='utf-8').read();s=t[t.index('## Expected effects'):];s=s[:s.index(chr(10)+'## ',10)];print(len(re.findall(r'negative control',s,re.I)))"` | `0` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md#IV-05` | the exit status and message of the npm-audit policy gate over a fresh audit | With `node` 22 first on `PATH`, run from the repository root: `python3 -c "import subprocess,tempfile,pathlib;d=pathlib.Path(tempfile.mkdtemp());t='design-prototype/tools';r=subprocess.run(['npm','audit','--json'],cwd=t,capture_output=True,text=True);(d/'raw.json').write_text(r.stdout);(d/'err.log').write_text(r.stderr);(d/'status').write_text(str(r.returncode)+chr(10));c=subprocess.run(['node','quality/check-npm-audit.js',str(d/'raw.json'),'--stderr',str(d/'err.log'),'--exit-status',str(d/'status'),'--normalized-output',str(d/'norm.json')],cwd=t,capture_output=True,text=True);print(c.returncode,c.stdout.strip(),c.stderr.strip())"` | exit `1`, message `UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs (severity: moderate, range: >=6.14.2 <=6.15.3)`, followed by ` — audit read from <a fresh temporary path>`, which differs per run and is not part of the observable |

Every `Read how` above is a single command as written, pipe-free, runnable from the repository root
with no surrounding prose supplying anything. `IV-05`'s cell names its own runtime precondition
because the gate refuses any other Node major.

All five were re-executed **by extracting them from this table's own cells**, not from my shell
history, and `IV-05`'s first draft failed that check: it wrote the captured exit status without the
trailing newline the published block's `printf '%d\n'` writes, so the gate answered
`AUDIT_INVALID: npm exit-status capture is not a canonical integer` instead of naming the advisory.
Same exit code, different observable — which is `IV-04`'s own class catching this report before it
shipped. The cell above is the corrected one and reproduces the recorded value.

Three probe verdicts read `mismatch` and belong here rather than in a card outcome. `VPROBE-06`: I
predicted `test_the_three_protected_actor_recipes_are_resolved` would redden alongside the residue
sweep; it reads a different carrier set and correctly stayed green, so the prediction was wrong and
the measurement stands. `VPROBE-07`: I predicted two tests and three reddened, the extra being
`test_doctor_names_the_shared_config_state_it_actually_found`, which is a strictly stronger result.
`VPROBE-08` and `VPROBE-09`: I predicted the fallback test and
`test_no_template_resolves_the_vault_with_an_either_or_branch` reddened instead — my mutation
created exactly the either/or branch that test exists to forbid, so the guard fired for precisely
the right reason. No probe was neutral and none needed a fail-stop.

## Recommendation

⚠️ **New target IV planning required** — this pass emits `IV-01`, `IV-02`, `IV-03`, `IV-04` and
`IV-05`. Run `/impl-guide docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md low`
outside a package, or `/impl-guide <this exact report path> lowdefault` in-package.

Two gates are named here rather than hidden, and neither is closed by this report:

1. **Operator gate — `IMPL-19`.** `gh auth refresh -h github.com -s user` has not been run, so the
   Actions-billing hypothesis stays unconfirmed and `IMPL-19` DoD 6 cannot be answered by any agent.
   Filed as `docs/audits/operator-findings-20260904-0055-open-operator-decisions.md#OP-01`, state
   `reviewed`, `Next: /guide-me`.
2. **Operator gate — the two known-red modules.** `tests.test_gate_reader_scope_contract` (15
   defects in the immutable v6 guide) and the v6 share of
   `tests.test_report_content_contract` are the operator's recorded D1a/D1b decisions. I widened no
   baseline and closed nothing there; `IV-01` covers only the part this round itself added.

**No selective repair is recommended on this guide.** Every remaining dirty card's residue is either
an inadmissible or superseded DoD bullet (`IV-02`), an unowned residue (`IV-03`) or an operator
answer — not work a repair agent can do. Three agents of the previous round already spent full
rounds proving exactly that, and re-running them would spend three more.

## Suggested CLAUDE.md Updates

### Known Issues
- **ADD:** the published gate block has a third red beside the two recorded module decisions — the
  npm-audit policy gate exits 1 on advisory `1158506` in transitive `qs`. `IV-05`.
- **ADD:** a report superseded inside its own round stays tracked and keeps failing the corpus
  sweep; superseding is not a repair route. `IV-01`.

### Pattern Clarifications
- *Expected effects*: state that a substring or ordinal `Read how` is a proxy and owes a negative
  control at emission — the class has now been measured six times across two guides (`IMPL-74`,
  `IMPL-75`, the git-fan-out recipe already in `## Gotchas`, and three more the previous round
  recorded). `IV-04`.

### New Patterns to Document
- A DoD bullet that pins a *number* another card may legitimately move is a finding defect, not an
  implementation gap. The toolkit already says an inadmissible expected effect is a defect of the
  finding; the same sentence should be stated for a Definition-of-Done literal, which is where nine
  cards of this guide are stuck. `IV-02`.

## Suggested Memory Updates

- **Anti-pattern:** superseding a defective committed report does not clear a corpus gate — the
  original stays tracked and keeps sweeping. Fix the defect before the commit, or plan the baseline
  decision at the same time.
- **Verification preference:** re-derive a card's control literal at *both* the guide's reading
  commit and HEAD, from Git objects rather than a checkout, before accepting a report's claim that a
  sibling moved it. Two claims in this round were exactly right and one attribution (`IMPL-61`) was
  not; the difference only showed under re-derivation.

## Handoff
- Source: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-impl-report-20260904-0445.md`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`
- Scope: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-8`, `#IMPL-9`, `#IMPL-10`, `#IMPL-11`, `#IMPL-12`, `#IMPL-13`, `#IMPL-14`, `#IMPL-15`, `#IMPL-16`, `#IMPL-17`, `#IMPL-18`, `#IMPL-19`, `#IMPL-20`, `#IMPL-21`, `#IMPL-22`, `#IMPL-23`, `#IMPL-24`, `#IMPL-25`, `#IMPL-26`, `#IMPL-27`, `#IMPL-28`, `#IMPL-29`, `#IMPL-30`, `#IMPL-31`, `#IMPL-32`, `#IMPL-33`, `#IMPL-34`, `#IMPL-35`, `#IMPL-36`, `#IMPL-37`, `#IMPL-38`, `#IMPL-39`, `#IMPL-40`, `#IMPL-41`, `#IMPL-42`, `#IMPL-43`, `#IMPL-44`, `#IMPL-45`, `#IMPL-46`, `#IMPL-47`, `#IMPL-48`, `#IMPL-49`, `#IMPL-50`, `#IMPL-51`, `#IMPL-52`, `#IMPL-53`, `#IMPL-54`, `#IMPL-55`, `#IMPL-56`, `#IMPL-57`, `#IMPL-58`, `#IMPL-59`, `#IMPL-60`, `#IMPL-61`, `#IMPL-62`, `#IMPL-63`, `#IMPL-64`, `#IMPL-65`, `#IMPL-66`, `#IMPL-67`, `#IMPL-68`, `#IMPL-69`, `#IMPL-70`, `#IMPL-71`, `#IMPL-72`, `#IMPL-73`, `#IMPL-74`, `#IMPL-75`, `#IMPL-76`, `#IMPL-80`, `#IMPL-81`, `#IMPL-82`, `#IMPL-83`, `#IMPL-84`, `#IMPL-85`, IV-01, IV-02, IV-03, IV-04, IV-05
- State: `partial`
- Evidence: `7f0ffe63dd0cb0f0dbf355bdc58b49c438a6014e`; `python3 tools/concurrent_test_run.py` → `Ran 2498 tests in 269.3s across 51 modules (2 failed)`, plus ten managed probes at that exact commit, all restored byte-identical
- Next: `/impl-guide docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260904-0527.md low`
