*plumbrule v12.0.1*

# Implementation Verification Report

**Delivery round:** 9 of 50
**Source:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-impl-report-20260906-1051.md`, `none`

## Verification moment
- **Date:** 2026-09-06 11:18:00
- **Branch:** main
- **Commit:** `eb605be6bc3c3a8b492a59a11abaae251c27c691` — chore: stage table records round 9 (the target-IV replan) as delivered and its verification as owed
- **Impl guide:** docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md
- **Implementation report:** docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-impl-report-20260906-1051.md
- **Goal doc:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20260904-2115-session-close-impl-guide-20260904-2155.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260904-2130.md`
- **Severity floor:** medium
- **Start profile:** default
- **Previous verification-chain head:** none
- **Attempted cards:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2`
- **Source reports:** `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 12.0.1
- **Reasoning tier applied:** this verifier is `final` / `promoted`, `claude-opus-5` at `xhigh`, read from its own native record (`~/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills/f748a809-216c-47b0-9c7b-f3949655d274/subagents/workflows/wf_9bc2ebbd-80a/agent-a56788943ad2fc949.jsonl`, `message.model` and top-level `effort` on its first `assistant` record). The final implementing rung was `standard` → `claude-sonnet-5`/`xhigh` for Agent 1 carrying both cards; `python3 tools/tier_honouring.py report --runtime claude --guide docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md --records <wave1c/records> --wave 1` re-run here prints one row, `Agent 1  1  IMPL-1,IMPL-2  standard  default  claude-sonnet-5  xhigh  agree`, `agents=1 agree=1 mismatch=0`. Opus at `xhigh` is strictly above Sonnet at `xhigh`, and no rung here is `economy`.
- **Protected admission:** `resolved_model=claude-opus-5`, `resolved_effort=xhigh`, `expected_base=eb605be6bc3c3a8b492a59a11abaae251c27c691`, `no_history_run_id=a56788943ad2fc949`, `execution_owner=verifier:a56788943ad2fc949`, `verdict_owner=verifier:a56788943ad2fc949` — each value exactly equal to the record below; its code-owned `issued_at` `2026-09-06T08:52:35.897Z` exactly equals `admission_started_at`. `started_head` = `recovered_head` = `head` = `expected_base` = `eb605be6…`; `head_tree` = `index_tree` = `89e56fd8eb1ac14333adc9bf4f741b39a08b6051`; `staged_paths`, `tracked_worktree_diff` and `untracked_paths` were all empty at admission; `canonical_cwd` and `worktree_git_dir` are `/Users/botmateusz/workspaces/claude/claude-skills` and its `.git`. Both writers are terminal and duplicate-free.
- **Round evidence collection:** `python3 tools/round_evidence.py collect --root . --guide docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md --wave 1 --capture <round9/wave1c/a1/capture-writer.json> --capture <round9/report/capture-integration-head.json> --admitted-head eb605be6bc3c3a8b492a59a11abaae251c27c691` — re-run by this verifier, exit 0, and its output is byte-equal to the round's own `round9/report/collected-head.json`. Against the same collection `python3 tools/round_evidence.py admitted-state --probe --root . --head eb605be6… --collected <collected-head.json>` exits 0. The verifier's own state came from `python3 tools/round_evidence.py admitted-state --root . --collected <collected-head.json> --runtime claude --native <this run's agent-a56788943ad2fc949.jsonl> --execution-owner verifier:a56788943ad2fc949 --verdict-owner verifier:a56788943ad2fc949 --output <state.json>` (exit 0), passed unchanged to `python3 tools/protected_runtime_record.py --runtime claude --native <same record> --state <state.json>` (exit 0). No coordinate was hand-typed.
- **Routing receipt:** source `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-impl-report-20260906-1051.md` and the open set `python3 references/finding_guard.py open`; task class `independent verification`, route direct fresh protected verifier on the Claude harness, authority final, capability `claude-opus-5`/`xhigh` accepted by the launch call and retained in its own transcript, rung `final`/`promoted` (≥ `standard`/`promoted` and ≥ the implementing `standard`). Expected base `eb605be6…`; started HEAD `eb605be6…` (equal, no fast-forward needed); workspace shared primary checkout for reading plus one detached managed probe worktree for the mutation batch; execution owner and verdict owner both `verifier:a56788943ad2fc949` (a direct fresh protected verifier may execute); no fallback and no escalation fired.
- **Cost vector:** tokens and money `unavailable` — this runtime exposes no per-session token or spend total to the running agent. Wall clock 26 min from this run's first record (`2026-09-06T08:52:33.711Z`) to this report. Coordination: 0 sub-agent launches, 0 handoffs, 0 retries; 2 backgrounded local commands (the whole-tree suite and the Node gate block), each waited on exactly once through an `until` loop on its own done marker. Local counts: 1 whole-tree suite run (2,976 tests), 5 coverage-floor reads, 7 repository gate commands, 6 Node gate commands, 2 card readings, 2 declared negative controls re-executed, 2 per-card unittest commands, 3 probe measurements in 1 batch, 2 new-finding readings with their controls, 1 pre-probe and 1 post-probe managed audit. **Prompt/context bytes:** the launch brief for this verifier is 6,177 B; this run's own native record measured 959,005 B at the time this line was written.
- **Managed-probe capacity evidence:** limits `--max-live-owners 1`, `--max-managed-bytes 4000000000`, `--min-free-bytes 2000000000`. Conservative estimate before allocation: `allocated_bytes` 36,859,904 and `logical_bytes` 33,324,838 by the recorded method — git ls-tree blob sizes rounded to the 4,096 B allocation unit plus directory/`.git` overhead, `expands=False`, CRLF worst case applied to 0 paths, `$Id$` worst case to 0 paths, working-tree-encoding worst case to 0 paths, 0 declared checkout filters neutralized, `sparse checkout enabled=False`, 0 submodule entries. Observed managed bytes 0 → 36,257,792 allocated and 0 → 33,380,679 logical; free bytes 5,471,924,224 → 5,434,929,152. Live owners `[]` → `["verifier:impl-verify-20260906-1112"]`, so concurrency was 1 against the cap of 1. `admitted: true`, `refusal_reason: null`, `success: true`, `error: null`; 1 spec planned, 1 started, 0 skipped, 3 groups planned/started/matched, 0 fail-stops, 3 restorations verified, 1 reset with 0 failures. Host is macOS (Darwin 24.6.0), so the macOS-only managed-child boundary admits rather than refusing.
- **Managed-probe owner closeout:** owner `verifier:impl-verify-20260906-1112`; closeout JSON `{"clean": true, "lease_absent": true, "owner": "verifier:impl-verify-20260906-1112", "path": "<managed root>/verifier-ca2c40bc43c2217519238c07028b7dc1", "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** before the batch `git status --porcelain -uall` carried exactly one line — this verifier's own untracked probe spec `.verify-probe-specs/verify-20260906-1112.json`, which it wrote and then removed by that exact name, leaving the directory's two tracked siblings (`verify-1818-impl23-control.json`, `verify-1818-round2.json`) untouched. After the batch, both gate blocks and every reading, `git status --porcelain -uall` is empty; `git ls-files` reads 1,408; HEAD is `eb605be6bc3c3a8b492a59a11abaae251c27c691` unchanged; tracked bytes total 33,322,050 unchanged; `git config --list --local` (12 lines), `git show-ref` (173 refs), the HEAD tree `89e56fd8…` and the index tree `89e56fd8…` are byte-identical before and after. No commit, stage, stash, branch, reset or checkout of any other path was made; the probe child ran in a detached managed worktree outside the source, and the Node gate wrote only `design-prototype/tools/node_modules` and temporary evidence directories, both ignored. Staging this report by its exact path is the only index change this verifier makes.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` → exit 0 with `managed_path_count: 0`, `managed_registered_count: 0`, `logical_bytes: 0`, `allocated_bytes: 0`, `duplicate_owners: []`, `private_object_stores: []`, `registry_path_divergence: []`, `violations: []`, `rows: []`, `unique_common_directory_count: 0`.

## Protected independent admission

```json
{"admission_started_at":"2026-09-06T08:52:35.897Z","admitted_writer_rows":[{"final_head":"a899ae58815968dd1e48577a7921f4efeb0187f5","joined_at":"2026-09-06T08:38:28.785004+00:00","owner":"ae2adc194552e4504","terminal_receipt":{"actual_changed_paths":["impl-guide/SKILL.md","tests/test_falsifiable_card_contract.py","tests/test_skill_behaviour.py"],"cards":["IMPL-1","IMPL-2"],"collector_status":"normal","expected_base":"4759a90c7dc72718d315b46c7554d9c1d52d31ac","final_head":"a899ae58815968dd1e48577a7921f4efeb0187f5","owner":"ae2adc194552e4504","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"},{"final_head":"eb605be6bc3c3a8b492a59a11abaae251c27c691","joined_at":"2026-09-06T08:52:26.500738+00:00","owner":"orchestrator:integration","terminal_receipt":{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20260904-2130-stages-20260904-2130.md","docs/cycle-state/worker-reports/round9-wave1-agent1-workstream-A.md","docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-impl-report-20260906-1051.md","tests/fixtures/skill-behaviour/context-budget.json"],"cards":[],"collector_status":"normal","expected_base":"8b741ec126718309ead9a09450b5a5c6b9ea71dd","final_head":"eb605be6bc3c3a8b492a59a11abaae251c27c691","owner":"orchestrator:integration","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},"terminal_state":"complete","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["ae2adc194552e4504","orchestrator:integration"],"execution_owner":"verifier:a56788943ad2fc949","expected_base":"eb605be6bc3c3a8b492a59a11abaae251c27c691","issued_at":"2026-09-06T08:52:35.897Z","no_history_run_id":"a56788943ad2fc949","verdict_owner":"verifier:a56788943ad2fc949"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 2 |
| ✅ Implemented | 2 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 11 |
| DoD points met | 11 (100%) |
| Tests required | 6 |
| Tests existing | 6 (100%) |
| Tests passing | 2964 / 2976 |
| Falsifiability samples recorded | 2 of 2 walked cards |
| Branch coverage (changed files) | N/A — no changed file lies inside any configured coverage floor's include set; the five whole-tree floors are recorded in the holistic audit |
| Mutation score (changed files) | N/A — no mutation tool is configured; three managed revert probes are this round's falsifiability evidence |
| New findings (holistic audit) | 2 |

## Completion score: 100%

Calculate: (2 * 1.0 + 0 * 0.5) / (2 - 0) * 100

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1` | verified | Delivered in writer commit `a899ae5` / `W1` `8b741ec`. The card's own reading re-run here from the repository root returns `{'sweep_admits_a_single_selection_lifecycle_glob': False, 'live_single_selection_sites': 0}`. `python3 -m unittest tests.test_falsifiable_card_contract tests.test_skill_behaviour` exits 0 — `Ran 398 tests`, `OK` — with no exception owed, the context-budget figures having been re-recorded by the integration writer at `I1`. All six named test scenarios exist and are alive: `VPROBE-01` inverted the shipped gate and reddened 9 of the class's 11 tests, including all four sampled assertions' own tests. The DoD clause "the declared negative control unchanged" does **not** hold — the source finding's declared control moved from `{'sweep_…': True, 'live_single_selection_sites': 0}` to `{'sweep_…': False, 'live_single_selection_sites': 0}` — but that is a defect of `IV-01`'s expected-effect row, not of this implementation (`references/review-lifecycle.md`), and is carried forward as `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-01` rather than as a downgrade. DoD 5/5 on the implementation. |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2` | verified | Delivered in the same writer commit. The card's own reading re-run here returns `{'impl_guide_requires_a_control_key_the_repair_cannot_move': True, 'a_reader_flags_a_control_key_the_repair_moves': True}`, and its declared negative control re-executed here still reads `{False, False}` — unchanged. `python3 tools/skill_payload_budget.py` exit 0 (`impl-guide` 41,229 B against the 43,900 B target); `python3 -m unittest tests.test_falsifiable_card_contract` exit 0, `Ran 128 tests`, `OK`. `control_key_scope_defects` run here over the committed round-8 guide returns exactly `['IMPL-2:control_alias_pair_today', 'IMPL-5:control_glob_present_today']` and over this guide's own two cells returns `[]`; `impl-guide/SKILL.md:430-436` carries the rule. `VPROBE-02` and `VPROBE-03` reddened one test each, exactly as predicted. DoD 6/6. The card's instruction 2 also named "every card of a staged or committed post-rule guide" as the reader's subject; the delivered reader is applied only to two guides pinned by exact path, which no DoD line required and which is carried forward as `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-02`. |

## Verification chain

- Report under test: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-impl-report-20260906-1051.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md`
- Attempted set: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2`
- Re-measured set: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2` — the attempted set; there is no earlier committed verification report for this guide, so no previously verified card exists to add
- Cumulative verified set: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2`

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `VPROBE-01` | `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1` | `tests/test_falsifiable_card_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIF9pc19zaW5nbGVfc2VsZWN0aW9uX2NvbnN1bXB0aW9uKG5vZGUsIHBhcmVudHMpOlxuICAgICAgICAgICAgICAgIGNvbnRpbnVlXG4iLCJvbGQiOiIgICAgICAgICAgICBpZiBub3QgX2lzX3NpbmdsZV9zZWxlY3Rpb25fY29uc3VtcHRpb24obm9kZSwgcGFyZW50cyk6XG4gICAgICAgICAgICAgICAgY29udGludWVcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfZmFsc2lmaWFibGVfY2FyZF9jb250cmFjdC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref eb605be6bc3c3a8b492a59a11abaae251c27c691 --owner verifier:impl-verify-20260906-1112 --spec .verify-probe-specs/verify-20260906-1112.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_a_glob_naming_neither_suffix_is_a_corpus_sweep_not_a_selector`, `test_a_one_element_unpacking_is_an_offender`, `test_a_plain_assignment_with_no_further_narrowing_is_not_flagged`, `test_a_selector_naming_neither_suffix_at_all_is_now_an_offender`, `test_a_slice_is_not_a_single_selection`, `test_an_index_selection_is_an_offender_the_same_way_next_is`, `test_excluding_both_suffixes_no_longer_exempts_a_single_selection`, `test_no_tracked_test_module_offends`, `test_the_lifecycle_selector_glob_sweep_names_the_round_seven_fixture` |
| `VPROBE-02` | `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2` | `tests/test_falsifiable_card_contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgICAgICAgICAgICAgIGFuZCBrZXkudmFsdWUuc3BsaXQoXCJfXCIpWzBdID09IFwiY29udHJvbHhcIlxuIiwib2xkIjoiICAgICAgICAgICAgICAgICAgICAgICAgYW5kIGtleS52YWx1ZS5zcGxpdChcIl9cIilbMF0gPT0gXCJjb250cm9sXCJcbiIsInRhcmdldCI6InRlc3RzL3Rlc3RfZmFsc2lmaWFibGVfY2FyZF9jb250cmFjdC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref eb605be6bc3c3a8b492a59a11abaae251c27c691 --owner verifier:impl-verify-20260906-1112 --spec .verify-probe-specs/verify-20260906-1112.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_the_round_8_fixture_cells_are_flagged` |
| `VPROBE-03` | `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2` | `impl-guide/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkEgcmVhZGluZyBrZXkgbmFtZWQgYGNvbnRyb2xgIG11c3QgcmVhZCBzb21ldGhpbmdcbmluc2lkZSB0aGUgY2FyZCdzIG93biBzY29wZSBvZiBjaGFuZ2VzLCBzbyB0aGUgcmVwYWlyIGNhbiBtb3ZlIGl0Iiwib2xkIjoiQSByZWFkaW5nIGtleSBuYW1lZCBgY29udHJvbGAgbXVzdCByZWFkIHNvbWV0aGluZ1xub3V0c2lkZSB0aGUgY2FyZCdzIG93biBzY29wZSBvZiBjaGFuZ2VzLCBzbyB0aGUgcmVwYWlyIGNhbm5vdCBtb3ZlIGl0IiwidGFyZ2V0IjoiaW1wbC1ndWlkZS9TS0lMTC5tZCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref eb605be6bc3c3a8b492a59a11abaae251c27c691 --owner verifier:impl-verify-20260906-1112 --spec .verify-probe-specs/verify-20260906-1112.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 2000000000 --timeout 1800 --json` | match | `test_impl_guide_documents_the_control_key_scope_rule` |

Every `Reddened` cell above is this run's own measured baseline set difference, never the spec's
`predicted_reddened_tests`; on all three the observed set equalled the predicted set exactly, so no
prediction was amended and no probe was re-run. The spec declared no `evidence_plan`, so each probe
was measured singly: 3 baselines measured, 0 inherited, 6 command actions, `G=3`, `C=3`, `F=0`,
1 reset with 0 failures, 3 restorations verified byte-identical, no fail-stop and nothing skipped.
The one spec file this verifier wrote was removed by name afterwards.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1` | 11 | 4 of 11 at stride indices 0, 3, 7, 10 — `test_falsifiable_card_contract::test_the_lifecycle_selector_glob_sweep_names_the_round_seven_fixture#1`, `test_falsifiable_card_contract::test_a_selector_naming_neither_suffix_at_all_is_now_an_offender#1`, `test_falsifiable_card_contract::test_a_slice_is_not_a_single_selection#1`, `test_falsifiable_card_contract::test_a_plain_assignment_with_no_further_narrowing_is_not_flagged#1` | `tests/test_falsifiable_card_contract.py` `if not _is_single_selection_consumption(node, parents):` → `if _is_single_selection_consumption(node, parents):` inside `lifecycle_glob_selector_offenders` (`VPROBE-01`) | `test_a_glob_naming_neither_suffix_is_a_corpus_sweep_not_a_selector`, `test_a_one_element_unpacking_is_an_offender`, `test_a_plain_assignment_with_no_further_narrowing_is_not_flagged`, `test_a_selector_naming_neither_suffix_at_all_is_now_an_offender`, `test_a_slice_is_not_a_single_selection`, `test_an_index_selection_is_an_offender_the_same_way_next_is`, `test_excluding_both_suffixes_no_longer_exempts_a_single_selection`, `test_no_tracked_test_module_offends`, `test_the_lifecycle_selector_glob_sweep_names_the_round_seven_fixture` | byte-identical, `restore_verified` true |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2` | 4 | 2 of 4 at stride indices 0, 3 — `test_falsifiable_card_contract::test_the_round_8_fixture_cells_are_flagged#1`, `test_falsifiable_card_contract::test_impl_guide_documents_the_control_key_scope_rule#1` | two byte-exact product mutations, one per sampled assertion's own product because the two products are different files: `tests/test_falsifiable_card_contract.py` `key.value.split("_")[0] == "control"` → `… == "controlx"` inside `control_key_scope_defects` (`VPROBE-02`), and `impl-guide/SKILL.md` `outside the card's own scope of changes, so the repair cannot move it` → `inside the card's own scope of changes, so the repair can move it` (`VPROBE-03`) | `test_the_round_8_fixture_cells_are_flagged` (VPROBE-02), `test_impl_guide_documents_the_control_key_scope_rule` (VPROBE-03) — measured union of the two runs | byte-identical, `restore_verified` true on both |

`A` is the count of new or changed assertion lines this round introduced, derived per card by
attributing every added `self.assert*` / `self.fail` / bare `assert` line of the producing commit
`8b741ec` to its enclosing function through the post-image AST: the 11 additions inside
`LifecycleGlobSelectorSweepTests` belong to `IMPL-1` and the 4 inside `ControlKeyScopeTests` to
`IMPL-2`. `tests/test_skill_behaviour.py` contributes 0 to either card — its two changed lines are
subject setup, not assertions. `S = ceil(sqrt(A))` and the sample is taken at even stride over the
ordered identity list, so the choice is mechanical rather than chosen to succeed. No card recorded
`A = 0`.

---

## Per-card verification

### IMPL-1 — The sweep flags a single-selection lifecycle glob whatever it filters by ✅

**Status:** The rule's third arm now reads the glob call's consumption shape instead of its suffix filter, and both live call sites read an exact path; every DoD line about the implementation holds, and the one clause that does not is a defect of the source finding's own control declaration.

**DoD checklist:**
- [x] The card's own reading returns `sweep_admits_a_single_selection_lifecycle_glob: False` and `live_single_selection_sites: 0` — re-run here from the repository root, exit 0, both values as required
- [~] "the declared negative control unchanged" — **not satisfiable as written.** The control `IV-01` declared substitutes `tests/test_goal_loop_contract.py` for the module, an input only the second key reads; the first key is computed from a hard-coded source string and the shipped reader, so the substitution cannot move it and the repair does. Recorded at emission as `{'sweep_admits_a_single_selection_lifecycle_glob': True, 'live_single_selection_sites': 0}`; measured here as `{'sweep_admits_a_single_selection_lifecycle_glob': False, 'live_single_selection_sites': 0}`. Its discriminating half, `live_single_selection_sites: 0`, is unchanged. Carried as `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-01`
- [x] `python3 -m unittest tests.test_falsifiable_card_contract tests.test_skill_behaviour` exits 0 — `Ran 398 tests in 31.652s`, `OK`; the guide's escape clause for the context-budget figures was not needed
- [x] Existing tests pass — whole tree `Ran 2976 tests in 522.8s across 59 modules (2 failed)`, and the `Failing records:` block is byte-identical to round 8's `I2` block and to round 9's own `I1` block
- [x] New tests cover the change — 5 new tests plus one rewritten (`test_excluding_both_suffixes_is_admitted` → `…_no_longer_exempts_a_single_selection`) and one updated assertion message
- [x] Linting / CI passes — `ruff format --check` (209 files), `ruff check`, `mypy` (23 source files), `shellcheck --severity=error` all exit 0

**Tests:**
- Unit: ✅ all three named scenarios exist — the round-8 verifier's exact source line is an offender (`test_a_selector_naming_neither_suffix_at_all_is_now_an_offender`), a `for` over every match is not (`test_a_glob_naming_neither_suffix_is_a_corpus_sweep_not_a_selector`), and the edited tree offends nowhere (`test_no_tracked_test_module_offends`)
- Integration / E2E: N/A (not required by the card)
- Falsifiability: ✅ `VPROBE-01` reddened 9 of the class's 11 tests, including all four sampled assertions' own tests; `test_an_exact_path_is_admitted_even_with_no_filter_at_all` and `test_a_module_with_a_syntax_error_is_skipped_not_raised` stayed green, correctly — neither reaches the mutated branch

**Edge cases:**
- ✅ A single selection over a non-lifecycle directory is not flagged — the `docs/impl-guides` / `docs/audits` marker gate runs before the consumption reading
- ✅ The sweep never imports a test module — it parses source text with `ast.parse`, as the pre-existing docstring already promised and `test_a_module_with_a_syntax_error_is_skipped_not_raised` still proves
- ✅ An exact path with no wildcard is still admitted whatever else the call does

**Architecture:** ✅ Changes are confined to the card's two declared files.

**Notes:** the implementation report's warning 2 — that an unrecognized consumption idiom stays a corpus sweep by design — is honest and I measured its live cost: a sweep for the two-step shape (a lifecycle glob assigned to a name, then that name consumed by `next(`, a single index or a one-element unpacking within the same scope) over every tracked `.py` file returns **0** sites, so the documented gap has no live residue today. That is why it is recorded here and not emitted as a finding.

---

### IMPL-2 — A guide-time reading's control key reads outside the card's own scope ✅

**Status:** `impl-guide/SKILL.md` states the rule and `control_key_scope_defects` names the two round-8 defects exactly; the detection shape is the writer's recorded deviation from the card's literal wording, and it is the better rule.

**DoD checklist:**
- [x] The card's own reading returns `impl_guide_requires_a_control_key_the_repair_cannot_move: True` and `a_reader_flags_a_control_key_the_repair_moves: True` — re-run here, both `True`
- [x] the declared negative control unchanged — re-executed here with `references/version-display.md` in place of the skill and `tests/test_goal_loop_contract.py` alone in place of the corpus: `{False, False}`, exactly its value at emission
- [x] `python3 tools/skill_payload_budget.py` exits 0 — `impl-guide` 41,229 B, 2,671 B under the 43,900 B target
- [x] `python3 -m unittest tests.test_falsifiable_card_contract` exits 0 — `Ran 128 tests in 7.665s`, `OK`
- [x] Existing tests pass — same whole-tree reading as above
- [x] New tests cover the change — 4 new tests in `ControlKeyScopeTests`
- [x] Linting / CI passes — same gate block as above

**Tests:**
- Unit: ✅ all three named scenarios exist — the two round-8 cells are flagged, this guide's cells are clean, the skill sentence is read
- Falsifiability: ✅ `VPROBE-02` (the reader) and `VPROBE-03` (the skill sentence) each reddened exactly the one test that owns the sampled assertion

**Edge cases:**
- ✅ The rule is prospective and the round-8 guide is read as an immutable fixture by exact committed path, never edited — `git status` is clean over it throughout
- ✅ A `control`-named key that reads a genuinely different fact about a file the card also changes is not flagged: the writer measured the card's literal path-based rule first and it indicted all five round-8 cards, three of them soundly written, so the echo/negation rule replaced it. I re-ran the delivered reader over the round-8 guide and it returns exactly the two defective keys and nothing else — the deviation is the correct one and it is recorded in the implementation report's `## Deviations from plan`
- ⚠️ `test_this_guides_own_cells_are_clean` passes **vacuously**: this guide's two reading cells carry no `control`-prefixed key at all (measured here — `IMPL-2`'s reading contains the word `control` only inside `a_reader_flags_a_control_key_the_repair_moves`, whose first `_`-separated token is `a`). The guide's own claim that these cells "read a different module in place of the subject" is therefore not what makes them clean. The real negative control for the rule is `test_a_control_key_reading_an_unrelated_reference_file_is_not_flagged`, which does carry a `control_`-prefixed key and is therefore the test that would catch an over-broad rule; only that one test proves less than its name suggests

**Architecture:** ✅ The reader sits beside `card_reading_command` in the module the card named, and the rule sentence sits in `impl-guide/SKILL.md`'s `#### Reading at guide time` template — both the declared files.

**Notes:** the card's instruction 2 scoped the reader to "every card of a staged or committed post-rule guide". The delivered reader is applied at three call sites, all with subjects pinned in the module's own text — the round-8 guide, this guide, and one synthetic card — so no guide written after this round is read by it. No DoD line encoded that scope, and `DoDBulletScopeTests` set a deliberate fixture-only precedent one round earlier, so the card stays `verified`; the gap is carried as `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-02`.

---

## Holistic audit

### Consistency across cards — ✅
Both cards were delivered by one agent in one commit and touch three files between them, sharing
`tests/test_falsifiable_card_contract.py`. The two additions do not overlap: `IMPL-1` rewrote the
third arm of `lifecycle_glob_selector_offenders` and `IMPL-2` added `control_key_scope_defects`
beside `card_reading_command`, in a different region of the module. No duplication was introduced —
`_polarity_normalized_dump` and `_echoes_another_expression` are new and unique, and the retired
`_REPORT_SUFFIX_MARKERS` and the old `_enclosing_statement` body left no dead symbol behind (`ruff
check` exit 0 over the whole tree). The one cross-card hazard the guide named — the mandatory-path
growth of `impl-guide/SKILL.md` — was handled by the integration writer at `I1` and not by either
card, exactly as the guide instructed.

### Regressions — ✅
Whole-tree, this verifier's own reading at HEAD `eb605be6…`, Node v22.22.3 from
`/usr/local/opt/node@22/bin` on `PATH`: `python3 tools/concurrent_test_run.py` →
`Ran 2976 tests in 522.8s across 59 modules (2 failed)`, exit 1. The implementation report records
`Ran 2976 tests in 587.7s across 59 modules (2 failed)` at `d385ed7`; the count agrees exactly, and
the `Failing records:` block this run printed **diffs empty** against both the round's own `I1`
block and round 8's `I2` block — a reading, not a count. The two failing modules are the
operator-reserved `tests.test_report_content_contract` (11 records) and
`tests.test_gate_reader_scope_contract` (1 record), whose disposition is an open operator decision;
nothing here widens or baselines either. The guide's recorded baseline was 2,967 at `3afe70d`, and
2,967 + 9 new tests = 2,976, which is what both the round and this verifier measured.

Five coverage floors read from this run's own combined whole-tree dataset:
`references/finding_guard.py` 93% (floor 91), `tools/*` 85% (83),
`references/scratch_workspace.py` 88% (83), `references/review-cycle-phase-contract.py` 87% (85),
`references/learning_report_guard.py` 98% (95) — every one exit 0, and each equals the figure the
implementation report records at `d385ed7`.

Repository gates, all re-run here: `python3 references/finding_guard.py check --root . --base HEAD`
exit 0 (`1049 findings, 994 cards, 175 open; 925 artifacts in scope, 925 Git-visible, 0 changed
since the base`; the report's 924 was measured at `I1`, before its own report artifact existed),
`python3 tools/skill_payload_budget.py` exit 0, `python3 tools/context_budget_rerecord.py check` →
`check OK; 0 files changed`, `ruff format --check` (209 files), `ruff check`, `mypy` (23 source
files) and `shellcheck --severity=error` all clean. Installation re-read rather than re-run: 31
skill directories each carry `references -> ../references`, 0 missing or wrong, matching the
report's `tracked 31; agent 31`.

Node gates rerun whole under Node v22.22.3: `npm ci` exit 0; `npm audit` captured to raw/stderr/
status files and `node quality/check-npm-audit.js` exit 0 printing `npm audit policy accepted 1
advisory paths with 1 approved exceptions.`; `npm run test` exit 0 (`# tests 379 # pass 374 # fail 0
# skipped 5`); `npm run test:coverage` exit 0 with the receipt
`{"schema":"design-prototype/node-coverage-receipt/v1","status":"passed","tests":379,…}`;
`npm run format:check` and `npm run lint` exit 0. The implementation report records no Node block at
all, which is the one global-check line it owes and does not carry; I ran it, it is green, and the
round's tree is unaffected, so this is recorded here rather than emitted.

No card that an earlier committed report marked `verified` was downgraded — there is no earlier
committed verification report for this guide — so no `IV-nn` is owed under the downgrade rule.

### Missed aspects — ✅
The source report emitted exactly two findings, `IV-01` and `IV-02`, both `medium`, both at or above
the package's `medium` floor, and both became cards. Nothing in it was skipped, no product proposal
was left unexplained, and the recurrence note (`attempted = 0` for both identities) matches the
lineage I read. The source report's own `Suggested CLAUDE.md Updates` proposed a Known Issue and a
Pattern Clarification for exactly these two subjects; both are now stale in the direction of
resolution, which `## Suggested CLAUDE.md Updates` below records.

### Implementation cleanliness — ⚠️
No debug code, commented-out code, `TODO`, `FIXME`, `pdb` or stray `print(` reached the round's
diff — the single `print(` in it is inside a fixture card's reading string in a new test. Two
recording defects, neither affecting the delivered tree:

1. `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-impl-report-20260906-1051.md`'s `## Handoff` `Next:` names
   `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-impl-report-20260906-1051.md`
   — a path that does not exist; the report's own path carries the
   `-verify-report-20260906-0948-impl-guide-20260906-1013` segment the `Next:` line drops. Its
   `Source:` and `## Handoff` `Source:` name the guide correctly, so the invocation contract is
   satisfied and the interface fails closed on the wrong path rather than reading the wrong file.
   Measured against the three preceding implementation reports, whose `Next:` paths all resolve, so
   this is a one-off transcription slip and not a template class; the report is immutable and no
   repair can edit it, which is why it is recorded and not emitted.
2. `docs/cycle-state/worker-reports/round9-wave1-agent1-workstream-A.md` is headed
   `# Workstream report — round 7, wave 1, Agent 1, Workstream A` while its path, its content and
   the round are all round 9. The file is outside the lifecycle graph and carries no ref.

### Quality metrics — ✅
`references/quality-feedback-loop.md`'s ladder resolves here to coverage only: the Python side runs
one whole-suite command, `python3 tools/concurrent_test_run.py`, which *is* the coverage run (one
`coverage run --branch` per module, combined), so no identical second command was substituted or
skipped; the Node side ran both `npm run test` and `npm run test:coverage`, which are two distinct
configured commands rather than one command run twice. No mutation tool is configured in either
package. Branch coverage on changed files is not separately reportable: the round's changed files
are two test modules, one `SKILL.md`, one fixture and three documents, none of which lies inside any
of the five floors' `--include` sets. The three managed revert probes above are this round's
falsifiability evidence in place of a mutation score, and each reddened a measured non-empty set.

### Security & performance of new code — ✅
Both readers are pure static analysis over text this repository already tracks: `ast.parse` on
source read with `Path.read_text`, and `shlex.split` on a card's own reading command. Nothing is
imported, executed, or fetched — `control_key_scope_defects` explicitly parses the `-c` payload
rather than running it, and `lifecycle_glob_selector_offenders` keeps the pre-existing promise that
it never imports the module it inspects. No new input, endpoint, credential, query or retry loop is
introduced. `_is_single_selection_consumption` walks a bounded parent map upward and each of its
loop bodies either returns or advances to a strictly higher ancestor, so it terminates; the whole
module's runtime is 7.7 s for 128 tests, unchanged in order of magnitude from before the round.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Unsound reading | ⚠️ med. | IMPL-1 | `references/review-lifecycle.md`, `tests/test_falsifiable_card_contract.py` | A declared negative control can be vacuous in the same way `IV-02` showed a `control_…` key can, and nothing reads for it. `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-01` declares `negative control: tests/test_goal_loop_contract.py in place of the module -> {'sweep_admits_a_single_selection_lifecycle_glob': True, 'live_single_selection_sites': 0}`, but that substituted input reaches only the second key; the first is computed from a hard-coded source string and the shipped reader, so it cannot move with the substitution and moves with the repair instead. Measured here it now reads `False`, and `IMPL-1`'s DoD line "the declared negative control unchanged" was therefore unsatisfiable by construction and had to be adjudicated by hand — the exact cost `IV-02` was emitted to remove, one layer out. Round 9 shipped the rule for a printed `control` key and explicitly placed the declared negative control outside it (`impl-guide/SKILL.md`, "a separate mechanism from this key"), while `proxy_declaration_defect` reads only the declaration's shape — `proxy:` present, an arrow, a named input, a non-empty result — and never whether the named input reaches every key the reading prints | State in `references/review-lifecycle.md`, beside the existing proxy/negative-control rule, that a declared negative control's named input must reach every key the reading prints, and that a DoD line may assert "the declared negative control unchanged" only when it does; add a module-level reader beside `proxy_declaration_defect` that parses a `Read how` cell's command and its declared control input and names a cell whose control cannot reach one of the printed keys |
| IV-02 | Unarmed rule | ⚠️ med. | IMPL-2 | `tests/test_falsifiable_card_contract.py` | The control-key rule now exists in prose and in a reader, but the reader is pointed at nothing the rule governs. `control_key_scope_defects` has exactly three call sites, all inside `ControlKeyScopeTests` and all with subjects pinned in the module's own text: the round-8 guide by exact committed path, this round's guide by exact committed path, and one synthetic fixture card. Measured here, a run of `tests.test_falsifiable_card_contract` feeds the reader 3 subjects against 406 tracked implementation guides, and one of the three — `test_this_guides_own_cells_are_clean` — passes vacuously because this guide carries no `control`-prefixed key at all. So a guide written after this round that repeats round 8's echo shape reddens nothing, which is the failure `IV-02` named ("the next planner writes the same shape and the next verifier must decide case by case"). The card's own instruction 2 asked for "every card of a staged or committed post-rule guide"; no DoD line encoded it, which is why `IMPL-2` stays `verified` | Point the reader at the composed scope this repository already defines for guides — every committed guide addition plus any guide-shaped path staged as new in the index, the scope `guide_plan_reading` and `guide_wave_dependency_reading` in `tests/test_runtime_execution_contract.py` already sweep — and hold known pre-rule defects as a per-guide ceiling there rather than widening the rule. Keep the two pinned fixtures as the reader's own unit tests |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-01` | whether `references/review-lifecycle.md` requires a declared negative control's named input to reach every key the reading prints, and whether `tests/test_falsifiable_card_contract.py` carries a module-level reader for that property | ``python3 -c "import ast,pathlib,re;r=pathlib.Path('references/review-lifecycle.md').read_text();t=ast.parse(pathlib.Path('tests/test_falsifiable_card_contract.py').read_text());fs=[n.name for n in t.body if isinstance(n,ast.FunctionDef) and 'negative_control' in n.name];print({'lifecycle_requires_a_declared_negative_control_to_reach_every_key':bool(re.search(r'negative control[^.]{0,400}every (printed )?key',r,re.I)),'module_level_negative_control_readers':fs})"`` — run from the repository root. proxy: a bounded regular expression over the reference's own text and a module-level function-name match, neither of them a parse of behaviour; negative control: `references/version-display.md` in place of the reference and `tests/test_goal_loop_contract.py` in place of the module, one substituted input per printed key so that every key depends on a substituted input and the control cannot move with the repair → ``{'lifecycle_requires_a_declared_negative_control_to_reach_every_key': False, 'module_level_negative_control_readers': []}``, executed at emission | ``{'lifecycle_requires_a_declared_negative_control_to_reach_every_key': False, 'module_level_negative_control_readers': []}`` |
| `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md#IV-02` | how many subjects `control_key_scope_defects` actually receives during a run of `tests.test_falsifiable_card_contract`, against the number of tracked implementation guides the rule governs | ``python3 -c "import sys,io,unittest,subprocess;sys.path.insert(0,'.');import tests.test_falsifiable_card_contract as m;seen=[];o=m.control_key_scope_defects;m.control_key_scope_defects=lambda b:(seen.append(tuple(c for c,_ in b)),o(b))[1];r=unittest.TextTestRunner(stream=io.StringIO(),verbosity=0).run(unittest.defaultTestLoader.loadTestsFromModule(m));n=len(subprocess.run(['git','ls-files','--','docs/impl-guides/*-impl-guide-*.md'],capture_output=True,text=True).stdout.split());print({'module_run_green':r.wasSuccessful(),'reader_subjects_during_the_run':len(seen),'tracked_implementation_guides':n})"`` — run from the repository root. This is an exact structural reading — it runs the module's real tests and counts the shipped reader's own invocations through a wrapper, and enumerates guides with `git ls-files` — so no proxy declaration is owed | ``{'module_run_green': True, 'reader_subjects_during_the_run': 3, 'tracked_implementation_guides': 406}`` |

## Recommendation

- ⚠️ **New target IV planning required** — emits `IV-01`, `IV-02`; run
  `/impl-guide docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md medium` in-package. Both cards of this guide are
  `verified` and the cumulative closure covers both, so no selective repair is owed and this route is
  not being used for a dirty card row. `IV-01` is one sentence in `references/review-lifecycle.md`
  plus one reader beside `proxy_declaration_defect`; `IV-02` is a scope change to an existing
  reader's subject, reusing the composed staged-plus-committed scope this repository already has.

## Suggested CLAUDE.md Updates

### Known Issues
- **RESOLVED:** "a test selector that globs a lifecycle directory is only safe when the pattern
  cannot match a report *and* the call reads every match" — the sweep's third arm now reads the
  call's consumption shape, and `tests/test_skill_behaviour.py`'s two sites read an exact
  `GUIDE_FILENAME`. Measured at `eb605be6…`: the reading returns
  `{'sweep_admits_a_single_selection_lifecycle_glob': False, 'live_single_selection_sites': 0}`,
  and a sweep for the two-step idiom over every tracked `.py` file returns 0 sites.
- **ADD:** a rule shipped with a reader is not armed until something points the reader at the corpus
  the rule governs. `control_key_scope_defects` exists and is correct, and a run of its module feeds
  it 3 pinned subjects against 406 tracked guides.

### Pattern Clarifications
- `## Conventions`: the negative control a finding declares in its own `Read how` cell is only a
  control for the keys its substituted input reaches. A control whose named input misses a key makes
  any DoD line that says "the declared negative control unchanged" unsatisfiable, and the verifier
  then has to adjudicate by hand which half of the control was load-bearing. Measured on
  `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948.md#IV-01`.

### New Patterns to Document
- The consumption-shape reading (`_is_single_selection_consumption`): a lifecycle glob is judged by
  how many results it keeps — `next(`, a single index, a one-element unpacking — climbing through
  `sorted`/`list`/`tuple`/`set` and a comprehension's `for`, rather than by which report suffix it
  filters on. An unrecognized consumption shape stays a corpus sweep by design.

## Suggested Memory Updates

- Verification preference: when a card's DoD says "the declared negative control unchanged", read
  the control's *inputs* before reading its value. A control whose substituted input reaches only
  some of the reading's printed keys will move with the repair on the others, and the card is not
  the thing at fault — `references/review-lifecycle.md` makes an inadmissible expected effect a
  defect of the finding, so the right outcome is `verified` plus an `IV`, not a downgrade.

## Handoff
- Source: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-impl-report-20260906-1051.md`, `none`
- Scope: `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-1`, `docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013.md#IMPL-2`, IV-01, IV-02
- State: `verified`
- Evidence: `eb605be6bc3c3a8b492a59a11abaae251c27c691`; `python3 tools/concurrent_test_run.py` → `Ran 2976 tests in 522.8s across 59 modules (2 failed)`, exit 1, both failing modules operator-reserved and their record block byte-identical to round 8's `I2`; five coverage floors 93 / 85 / 88 / 87 / 98 all exit 0; the whole published Node block green under Node v22.22.3; three managed revert probes, every one matching its prediction and reddening a measured non-empty set
- Next: `/impl-guide docs/impl-guides/operator-findings-20260906-0828-round-8-boundary-package-impl-guide-20260906-0836-verify-report-20260906-0948-impl-guide-20260906-1013-verify-report-20260906-1118.md medium`
