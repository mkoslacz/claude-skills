*plumbrule v12.0.1*

# Implementation Verification Report

**Delivery round:** 3 of 5
**Source:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`, `docs/impl-guides/stranded-work-recovery-impl-report-20260902-2010.md`, `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md`

## Verification moment
- **Date:** 2026-09-02 20:52:00
- **Branch:** main
- **Commit:** `3d94ac9020832d147719c0db507d681f021164ca` — docs: record the stranded-work-recovery repair, round 3 via a launched writer
- **Impl guide:** docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md
- **Implementation report:** docs/impl-guides/stranded-work-recovery-impl-report-20260902-2010.md
- **Goal doc:** docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939-goal.md
- **First guide:** docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md
- **Parent cycle:** docs/impl-guides/review-cycle-delivery-20260902-1157.md
- **Severity floor:** low
- **Start profile:** default
- **Previous verification-chain head:** docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md
- **Attempted cards:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#{IMPL-1,IMPL-3}`
- **Source reports:** docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md, docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md, docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md, docs/audits/operator-findings-20260901-2238-lifecycle-artifact-naming.md, docs/audits/operator-findings-20260902-0734-replan-strands-dirty-cards.md, docs/audits/operator-findings-20260902-0830-plan-dry-run.md
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 12.0.1
- **Reasoning tier applied:** verifier `independent verification` / `final`, start profile `default`, model `claude-opus-5`, effort `high`, both read from this run's own native launch record. The strongest final implementing rung named by the implementation report is `high` (`IMPL-1`); this verifier is at or above it and is never `economy`.
- **Protected admission:** `resolved_model=claude-opus-5`; `resolved_effort=high`; `expected_base=3d94ac9020832d147719c0db507d681f021164ca`; `no_history_run_id=abb820f496ba1fd55`; `execution_owner=verifier:stranded-work-recovery-r3`; `verdict_owner=verifier:stranded-work-recovery-r3`; the code-owned `issued_at` `2026-09-02T18:34:13.163Z` exactly equals `admission_started_at`. Recomputed envelope: task_class independent verification; route promoted; authority final; capability lifecycle verification; reasoning_tier high; required_reasoning_tier high; start_profile default; workspace_mode exclusive primary checkout; expected_base = started_head = recovered_head = head = `3d94ac9020832d147719c0db507d681f021164ca` (no recovery needed, HEAD was already the expected base on a clean tree); head_tree `3be9faf2008573c9909c6a8707e19e481b598e15` = index_tree `3be9faf2008573c9909c6a8707e19e481b598e15`; staged_paths, tracked_worktree_diff and untracked_paths all empty at admission; canonical_cwd `/Users/botmateusz/workspaces/claude/claude-skills`; worktree_git_dir `/Users/botmateusz/workspaces/claude/claude-skills/.git`; no_history_semantic_inputs = the two exact invocation paths above plus the untrusted-content rule and the ban on inheriting implementation reasoning; mechanical_launch_envelope carried by the Workflow `agent()` launch record `wf_2a0ff0d9-d3e/agent-abb820f496ba1fd55.jsonl`; writer_terminal_evidence = the one launched implementation writer `adfb647779ab23fa4`, terminal before admission; fallback none; escalation none. Route admitted by `python3 tools/protected_runtime_record.py --preflight <inventory> --selected-call workflow-agent` → `{"status":"ready"}`, and the record below is the verbatim stdout of `python3 tools/protected_runtime_record.py --runtime claude-code --native <verifier record> --writer-native <writer record> --state <state>`, re-validated by `--validate` → `valid`.
- **Routing receipt:** source/open set `python3 references/finding_guard.py check --root . --base HEAD` → `ok (882 findings, 889 cards, 174 open)`; route promoted, authority final, capability lifecycle verification, rung high; expected base `3d94ac9020832d147719c0db507d681f021164ca`; started HEAD `3d94ac9020832d147719c0db507d681f021164ca`; workspace exclusive primary checkout, no peer writer; execution owner `verifier:stranded-work-recovery-r3`, verdict owner `verifier:stranded-work-recovery-r3`; fallback none; escalation none.
- **Cost vector:** tokens — `unavailable`; this runtime exposes no per-call token figure to the agent itself. Money — `unavailable`; never estimated. Prompt/context bytes: the launch prompt this verifier consumed measures `8053 bytes` (its own transcript's first user record, counted UTF-8 with `len(s.encode())`), plus the installed skill payload `32995 bytes` (`wc -c /Users/botmateusz/.claude/skills/impl-verify/SKILL.md`); no context packet was built, so `0 bytes` of packet are owed. Wall clock — `python3 tools/concurrent_test_run.py` 173.8 s, `npm run test` 39.1 s of test time inside a 90 s job, `npm run test:coverage` under 25 s, the managed probe batch 42.3 s, every other reading under 20 s. Coordination — 1 verifier session, 0 sub-agents launched, 3 background jobs, 2 blocking waits, 1 relaunch of the Node gate script after an `set -e` abort swallowed the audit exit code, 0 retries of any measurement.
- **Managed-probe capacity evidence:** limits `max_live_owners 1`, `max_managed_bytes 4000000000`, `min_free_bytes 5000000000`. Conservative estimate/method: `allocated_bytes 29560832` / `logical_bytes 26509133`, from git ls-tree blob sizes rounded to the 4096-byte allocation unit plus directory/.git overhead, CRLF, `$Id$` and working-tree-encoding worst cases applied to 0 paths, 0 declared checkout filters neutralized, sparse checkout disabled. Observed pre/post: `managed_allocated_bytes_before 0` → `after 29024256`, `free_bytes_before 40648839168` → `after 40618823680`. Live-owner concurrency 1 throughout (`live_owners_before []`). Result: 1 owner batch, `specs_planned 1`, `specs_started 1`, `specs_skipped 0`, 2 probe rows executed, `restorations_verified 2`, no refusal and no fail-stop.
- **Managed-probe owner closeout:** owner `verifier:stranded-work-recovery-r3`; closeout JSON `{"clean": true, "lease_absent": true, "path_absent": true, "proof_error": null, "registration_absent": true}`.
- **Source-integrity evidence:** worktrees beyond the primary checkout: 5, from `git worktree list --porcelain | grep -c '^worktree '` printing 6 before and 6 after the probe batch; `impl-save/*` tags: 0, from `git tag -l 'impl-save/*' | wc -l`; `worktree-wf_*` branches: 0, from `git branch --list 'worktree-wf_*' | wc -l`. Before and after the batch `git status --porcelain` is empty, `git rev-parse HEAD` and `git write-tree` both stay `3d94ac9020832d147719c0db507d681f021164ca` / `3be9faf2008573c9909c6a8707e19e481b598e15`, and `git config --local --list` and `git for-each-ref` hash unchanged (`27d3e06bc3a3e94fd0973382fc8ffc79`, `acaa4fa9a1fc1fcd915cadd6c5d6d7c9`). The only file this verification created inside the repository was the untracked `verify-probe-specs/` spec directory, removed before this report was staged. Staged input set at probe time: empty.
- **Final post-join global audit:** `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → rc 0, `{"managed_path_count":0,"managed_registered_count":0,"allocated_bytes":0,"logical_bytes":0,"rows":[],"violations":[],"duplicate_owners":[],"registry_path_divergence":[],"private_object_stores":[]}`.

## Protected independent admission

```json
{"admission_started_at":"2026-09-02T18:34:13.163Z","admitted_writer_rows":[{"final_head":"3d94ac9020832d147719c0db507d681f021164ca","joined_at":"2026-09-02T17:59:35.633Z","owner":"adfb647779ab23fa4","terminal_state":"blocked","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"high","accepted_model":"claude-opus-5","admitted_writer_owners":["adfb647779ab23fa4"],"execution_owner":"verifier:stranded-work-recovery-r3","expected_base":"3d94ac9020832d147719c0db507d681f021164ca","issued_at":"2026-09-02T18:34:13.163Z","no_history_run_id":"abb820f496ba1fd55","verdict_owner":"verifier:stranded-work-recovery-r3"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"high","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 7 |
| ✅ Implemented | 5 (71%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 0 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 48 (the five walked cards) |
| DoD points met | 48 (100%) |
| Tests required | 0 new this round — both repaired bullets are report content |
| Tests existing | 1972 collected at HEAD (100% of the guide's pinned tests present) |
| Tests passing | 1961 / 1972 |
| Falsifiability samples recorded | 5 of 5 walked cards |
| Branch coverage (changed files) | N/A — this round changed no source file |
| Mutation score (changed files) | N/A — no source file changed; 2 standing-guard probes run instead |
| New findings (holistic audit) | 2 |

## Completion score: 71%

Calculate: (5 * 1.0 + 0 * 0.5) / (7 - 0) * 100 = 71%. Two cards abstain as `not checked`, which the
formula counts against the denominator; the **cumulative** verified set through this head is 7 of 7.

---

## Card verification

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | verified | All 10 DoD bullets met. The four report-content bullets `…-verify-report-20260902-1555.md` recorded unmet are now carried by `…-impl-report-20260902-2010.md` and every reading in it was reproduced here rather than read: its 47-row quiet-machine timing table sums to **1971** tests and **490.7 s**, and module by module it matches this tree exactly — the loader count per module at HEAD differs on one row only, `tests.test_report_content_contract` 195 → 196, which is precisely the single test the delivery commit added after the writer measured at `61576b4`. Recall table: 6 rows, each carrying target path, `old`→`new`, the candidate command, the `full` command, each arm's result and an asserting test; the four defects `full` caught and both shallow arms missed are named with the catching module. Finding reading re-run: `python3 -c "import unittest;print(unittest.defaultTestLoader.discover('tests',top_level_dir='.').countTestCases())"` → `1972` at HEAD (`1971` at the report's own commit; the `+1` is the same added test). Membership `18 30 47 36 18 True`, per-selection `{'fast': 273, 'wave': 536, 'full': 1972}`, and `grep -rn -- "--depth" tools references tests */SKILL.md` returns 6 lines of which the only two gate points both name `--depth full`. `tools/gate_depth.py` performs no `open(`/`read_text`/`json`/`subprocess` I/O, so it stores no gate outcome; its membership comment cites "the implementation report of `…-impl-guide-20260902-0939.md`", which now resolves. `python3 tools/skill_payload_budget.py` rc 0. One fidelity loss recorded, not hidden — see `## Per-card verification`. |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-2` | not checked | Not in the attempted set and no file in its declared scope (`start-impl/SKILL.md`, `references/worker-execution-protocol.md`, `tests/test_runtime_execution_contract.py`) changed since `28b68c5`, the commit the last measuring verification names — `git diff --name-only 28b68c5..HEAD` lists none of them. Abstention, not an outcome; its `verified` closure at `…-verify-report-20260902-1555.md` stands. |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-3` | verified | All 11 DoD bullets met. Every census axis recomputed here through the sweep's own imported derivations, not copied: in-scope post-`f2ee32e` corpus **44**, defect-carrying **23**, baseline keys **23** with the set difference empty in **both** directions, guides above their recorded ceiling **0**, stale keys **0** and stale defect strings **0** from `trimmed_guide_plan_baseline`, total live defects **314**, and `measured_at_commit` unchanged at `7caa24a1df736bde07e37f52c1731486a9e38a2a`. The two guides that moved the corpus 42 → 44 both return **0** defects, which is why the other seven axes held. The card's own `Read how` re-run verbatim → `{'checker_call_sites': 16, 'call_sites_reading_a_tracked_guide': 1}`, exit `0` with the same `SyntaxWarning` on stderr, and the report names the single call site and states outright that the sweep and its baseline were delivered by `IMPL-77` and `IMPL-78`/`IMPL-79` on other lineages. `CLAUDE.md:174-180` names the staged-new scope. `tests.test_runtime_execution_contract` is `ok` (150 tests) at HEAD with the report tracked. |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-4` | verified | Re-measured, not abstained: `references/review-cycle-phase-contract.py` and `tests/test_review_cycle_phase_contract.py` are both in this card's declared scope and both changed at `61576b4`, so the scope-change rule requires the walk. All 8 DoD readings reproduce at HEAD: `{'dirty_gated_iv_guards': 4, 'helper_uses': 6}`; `REPAIRABLE_OUTCOMES` occurs `1` time inside `accept_target_iv_guide`; the ordering regex reads `1` in `impl-verify/SKILL.md` and `1` in `references/review-lifecycle.md`; `wc -c impl-verify/SKILL.md` → `32995` ≤ 32998 and `python3 tools/skill_payload_budget.py` rc 0. `tests.test_review_cycle_phase_contract` runs `179` tests `ok`. Probe `V3-2` emptied `_dirty_target_cards` and reddened 5 of this card's assertions including `test_target_iv_replan_refuses_while_dirty_and_names_every_dirty_card`; restoration byte-verified. |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-5` | verified | Re-measured for the same scope-change reason. The guard stands at `references/review-cycle-phase-contract.py:1566-1581`, raising `EvidenceViolation("a verification chain head requires at least one spent delivery round")` immediately after the shape check; the card's reading is `{'checks_relating_the_seeded_head_to_the_seeded_guide': 1, 'shape_only_checks_on_the_seeded_head': 1}`; `no inherited` occurs exactly once. `python3 -m coverage report --include='references/review-cycle-phase-contract.py' --fail-under=85` rc 0 at 86%. Probe `V3-1` replaced the guard's condition with `if False:` and reddened exactly the predicted pair, `test_seeded_verification_head_requires_a_spent_delivery_round` and `test_machine_constructor_refuses_a_seeded_verification_chain_head`; restoration byte-verified. |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-6` | verified | Re-measured for the same scope-change reason — `references/review-cycle-phase-contract.py` and `references/prototype-delivery-phase-machine.md` both changed at `61576b4`. All 10 DoD readings reproduce: `PlannedStepKind`, `PlannedStep`, `PlanDryRunRefusal` and `dry_run_planned_sequence` all export; the keyword-only parameter set is exactly `(*, machine, steps)`; the module still performs zero I/O (`{'builtin_open_calls': 0, 'os_attribute_uses': 0, 'subprocess_uses': 0}`, imports are `hashlib`, `json`, `re`, `unicodedata`, `PurePosixPath` and typing only); `references/prototype-delivery-phase-machine.md:95` still carries `## Plan dry run`; `wc -c impl-guide/SKILL.md` → `32977`; the source reader returns `{'sites_mandating_the_per_attempt_preflight': 15, 'sites_checking_a_proposed_sequence_before_artifacts_exist': 2}`. |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-7` | not checked | Not in the attempted set and no file in its declared scope (`references/review-lifecycle.md`, four `SKILL.md` files, `README.md`, `tests/test_lightweight_contract.py`) changed since `28b68c5`. Abstention; its `verified` closure stands. |

## Verification chain

- Report under test: `docs/impl-guides/stranded-work-recovery-impl-report-20260902-2010.md`
- Previous verification-chain head: `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md`
- New head: `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md`
- Attempted set: `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#{IMPL-1,IMPL-3}`
- Re-measured set: `#{IMPL-1,IMPL-3}` plus `#{IMPL-4,IMPL-5,IMPL-6}` — the three previously `verified` cards whose declared scope actually changed at `61576b4`
- Cumulative verified set: `#{IMPL-1,IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7}` — 7 of 7; the two `not checked` rows subtract nothing

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `V3-1` | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-5` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgICAgIGlmIEZhbHNlOlxuICAgICAgICAgICAgICAgIHJhaXNlIEV2aWRlbmNlVmlvbGF0aW9uKFxuICAgICAgICAgICAgICAgICAgICBcImEgdmVyaWZpY2F0aW9uIGNoYWluIGhlYWQgcmVxdWlyZXMgYXQgbGVhc3Qgb25lIHNwZW50IGRlbGl2ZXJ5IHJvdW5kXCJcbiAgICAgICAgICAgICAgICApXG4iLCJvbGQiOiIgICAgICAgICAgICBpZiBzZWxmLmRlbGl2ZXJ5X3JvdW5kIDwgMTpcbiAgICAgICAgICAgICAgICByYWlzZSBFdmlkZW5jZVZpb2xhdGlvbihcbiAgICAgICAgICAgICAgICAgICAgXCJhIHZlcmlmaWNhdGlvbiBjaGFpbiBoZWFkIHJlcXVpcmVzIGF0IGxlYXN0IG9uZSBzcGVudCBkZWxpdmVyeSByb3VuZFwiXG4gICAgICAgICAgICAgICAgKVxuIiwidGFyZ2V0IjoicmVmZXJlbmNlcy9yZXZpZXctY3ljbGUtcGhhc2UtY29udHJhY3QucHkifQ` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 3d94ac9020832d147719c0db507d681f021164ca --owner verifier:stranded-work-recovery-r3 --spec verify-probe-specs/r3.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 5000000000 --json` | match | `test_machine_constructor_refuses_a_seeded_verification_chain_head`, `test_seeded_verification_head_requires_a_spent_delivery_round` |
| `V3-2` | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-4` | `references/review-cycle-phase-contract.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgcmV0dXJuIGZyb3plbnNldCgpXG4iLCJvbGQiOiIgICAgICAgIHJldHVybiBmcm96ZW5zZXQoXG4gICAgICAgICAgICBjYXJkXG4gICAgICAgICAgICBmb3IgY2FyZCBpbiBzZWxmLnRhcmdldF9jYXJkc1xuICAgICAgICAgICAgaWYgc2VsZi5jdW11bGF0aXZlX291dGNvbWVzLmdldChjYXJkKSBpbiBSRVBBSVJBQkxFX09VVENPTUVTXG4gICAgICAgIClcbiIsInRhcmdldCI6InJlZmVyZW5jZXMvcmV2aWV3LWN5Y2xlLXBoYXNlLWNvbnRyYWN0LnB5In0` | `python3 /Users/botmateusz/workspaces/claude/claude-skills/references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills --ref 3d94ac9020832d147719c0db507d681f021164ca --owner verifier:stranded-work-recovery-r3 --spec verify-probe-specs/r3.json --max-live-owners 1 --max-managed-bytes 4000000000 --min-free-bytes 5000000000 --json` | mismatch | `test_open_target_iv_admits_the_repair_it_orders_before_the_replan`, `test_repair_before_replan_abandons_no_measured_dirty_card`, `test_repair_verification_must_carry_every_target_iv_open_on_entry`, `test_replan_cannot_discard_a_pending_attempt_or_accept_its_repair_report`, `test_target_iv_replan_refuses_while_dirty_and_names_every_dirty_card` |

`V3-2`'s verdict is the runner's, recorded verbatim: the observed set is a strict **superset** of the
one predicted, so the prediction was too narrow and the guard is more load-bearing than predicted,
not less. It is not a green control, not a neutral mutation and not a fail-stop — the batch ran in
`singleton` mode (`evidence-plan-omitted`), `fail_stop.triggered` is `false`, `groups_skipped` is
`0`, and `restorations_verified` is `2` of `2`. Batch counters: `specs_planned 1`, `specs_started 1`,
`command_actions 3` (1 measured baseline at `Ran 179`, 1 inherited, 2 mutations), `reset_count 1`,
`reset_failures 0`.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | 0 | 0 — the round changed no source or test file; both repaired bullets are report content, so this card has nothing to mutate | — | — | — |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-3` | 0 | 0 — same: report-content bullets only, no assertion added or changed this round | — | — | — |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-4` | 0 | 1 of 1 standing guard — `V3-2`; `S = ceil(sqrt(0))` is 0 and no sample was owed, so this is extra evidence taken because the card's scope file changed at `61576b4` | `references/review-cycle-phase-contract.py` `_dirty_target_cards` body → `return frozenset()` | `test_open_target_iv_admits_the_repair_it_orders_before_the_replan`, `test_repair_before_replan_abandons_no_measured_dirty_card`, `test_repair_verification_must_carry_every_target_iv_open_on_entry`, `test_replan_cannot_discard_a_pending_attempt_or_accept_its_repair_report`, `test_target_iv_replan_refuses_while_dirty_and_names_every_dirty_card` | byte-identical |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-5` | 0 | 1 of 1 standing guard — `V3-1`; same reason, `S = 0` and none was owed | `references/review-cycle-phase-contract.py` `if self.delivery_round < 1:` → `if False:` | `test_machine_constructor_refuses_a_seeded_verification_chain_head`, `test_seeded_verification_head_requires_a_spent_delivery_round` | byte-identical |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-6` | 0 | 0 — no assertion added or changed this round; the card's evidence is structural (exports, keyword-only signature, zero-I/O reading, the `## Plan dry run` section) and each was re-derived at HEAD | — | — | — |

---

## Per-card verification

### IMPL-1 — Run the gate-depth recall admission and make an agent gate select a declared depth ✅

**Status:** The four report-content DoD bullets round 1 recorded unmet are now carried by
`…-impl-report-20260902-2010.md`, and every figure in them survived independent re-derivation here.

**DoD checklist:**
- [x] Recall table, one row per seeded defect with target path, `old`→`new`, candidate command, `full` command, each arm's result and the asserting test — `…-impl-report-20260902-2010.md` `## IMPL-1 — seeded-defect recall table`, 6 rows, all eight columns populated.
- [x] Quiet-machine per-module timing table with idleness evidence and measurement commit — 47 rows, load average before/after each module inside `3.39`–`8.27`, measurement commit `61576b4287aeff9f4acd4261eba5cc7ca5da3ebf`. Re-derived here: the `Tests` column sums to `1971`, and comparing each row against `unittest.defaultTestLoader.loadTestsFromName(m).countTestCases()` at HEAD leaves exactly one difference, `tests.test_report_content_contract` 195 → 196, which is the one test commit `3d94ac9` added after the writer measured. `tools/gate_depth.py:37-45` cites "the implementation report of `…-impl-guide-20260902-0939.md`", and that citation now resolves to a report that carries the table.
- [x] Every gate point whose table shows a miss still defaults to `full`, with each missed defect and its catching module named — `D1`/`tests.test_finding_guard`, `D2`/`tests.test_gate_depth`, `D4`/`tests.test_runtime_execution_contract`, `D5`/`tests.test_version_consistency`.
- [x] No gate point moved shallower — `grep -rn -- "--depth" tools references tests */SKILL.md` returns 6 lines; the two gate points (`references/worker-execution-protocol.md:165`, `start-impl/SKILL.md:235`) both name `--depth full`, and the other four are the runner default and three lines inside `tests/test_gate_depth.py`.
- [x] The finding's own reading re-run and recorded — `1971` at the report's commit, `1972` re-run here at HEAD, with 30 of the 83-member depth universe carrying a declared depth and 0 gate points selecting one.
- [x] `modules_for_depth("wave")` contains every `fast` member — `18 30 47 36 18 True`.
- [x] `tools/gate_depth.py` reads or writes no stored gate outcome — `grep -nE "open\(|read_text|write_text|json\.|\.load|\.dump|subprocess"` returns nothing.
- [x] `python3 tools/skill_payload_budget.py` exits 0, no skill moved `ok` → `over-target` — rc 0, the one exemption (`design-prototype`, 43,942 B) unchanged.
- [x] The round's report is seen by the Markdown gate readers — measured **stronger** than the bullet asks: at HEAD the report is tracked, not merely staged, and all seven reader modules pass in the whole-tree run (`test_report_content_contract` 196 ok, `test_runtime_execution_contract` 150 ok, `test_finding_guard` 267 ok, `test_goal_loop_contract` 34 ok, `test_falsifiable_card_contract` 41 ok, `test_review_cycle_change_brief_contract` 31 ok, `test_lightweight_contract` 63 ok).
- [x] `python3 references/finding_guard.py check --root . --base HEAD` rc 0; existing tests pass; linting passes — rc 0 for `finding_guard`, `ruff format --check`, `ruff check`, `mypy` and `shellcheck`.

**Tests:** no test was added or changed by this round, so `A` is a recorded zero. The card's pinned
assertions are all green: `tests.test_gate_depth` 19 tests `ok`, `tests.test_concurrent_test_run` 18
tests `ok`.

**Architecture:** ✅ nothing outside `docs/impl-guides/` was touched by the writer.

**Notes — one fidelity loss, recorded rather than hidden.** The `D5` row of the round-3 recall table
reads "fast **missed**, wave **missed**", where the source it attributes
(`…-impl-report-20260902-1714.md`) records that arm as `fast missed (green-control), wavepost missed
(refused)`. A `refused` arm is not a measured miss — the card's own edge case says "an unrunnable arm
is a refusal, never an absence of evidence" — so that cell states more than its source supports. It
changes no verdict: `D5`'s fast arm missed independently, and `D1`, `D2` and `D4` miss on both arms,
so the fail-closed rule keeps `full` at every gate point on four independent rows. It is carried into
`IV-02` as one instance of a class, not as a card downgrade.

### IMPL-3 — Confirm the guide-header sweep is wired, and make its corpus see a guide staged for its own commit ✅

**Status:** DoD bullets 2 and 3, the two round 1 recorded unmet, are carried and every census figure
was recomputed here through the sweep's own functions.

**DoD checklist:**
- [x] The finding's `Read how` re-run verbatim at the result commit with its output recorded and the single tracked-guide call site named — `{'checker_call_sites': 16, 'call_sites_reading_a_tracked_guide': 1}`, exit `0`, same `SyntaxWarning` on stderr; the named site is `RuntimeExecutionContractTests.test_every_post_rule_guide_satisfies_header_contract`.
- [x] Corpus size, defect-carrying count, baseline-key coverage and ceiling staleness recorded, computed and not copied — recomputed here: 44 / 23 / 23 of 23 with the difference empty **both** ways / 0 stale keys and 0 stale defect strings / 0 guides above ceiling / 314 live defects.
- [x] The report states outright that `IMPL-77` and `IMPL-78`/`IMPL-79` on other lineages delivered the sweep and its baseline — `## IMPL-3 — attribution: this card did not deliver the sweep`, with the three commits named.
- [x] A staged-new guide-shaped path is a subject with ceiling `[]` — code half, unchanged since round 1's independent measurement; `tests/test_runtime_execution_contract.py` did not change since `28b68c5`.
- [x] An untracked, unstaged guide-shaped path is not a subject and the docstring says why — same, unchanged.
- [x] `newest_tracked_guides` reads the same widened derivation — same, unchanged.
- [x] `guide_plan_baseline_fixture_errors` still reports `has no adding commit` for a staged-only key, and `GUIDE_PLAN_BASELINE_MEASURED_AT_COMMIT` is unchanged — `measured_at_commit` reads `7caa24a1df736bde07e37f52c1731486a9e38a2a`.
- [x] The `CLAUDE.md` sweep sentence names the staged-new scope, restated nowhere else — `CLAUDE.md:174-180`.
- [x] `python3 -m unittest tests.test_runtime_execution_contract` exits 0 with the round's artifacts staged — measured stronger: `ok` at HEAD with the report tracked, 150 tests.
- [x] Whole-tree run shows no module that passed at the baseline now failing — `Ran 1972 tests in 173.8s across 47 modules (2 failed)`, the two being the documented pre-existing `tests.test_skill_behaviour` (10) and `tests.test_dependency_contract` (1).
- [x] `finding_guard check`, `ruff format --check`, `ruff check`, `mypy` all rc 0.

**Tests:** no test added or changed; `tests.test_runtime_execution_contract` 150 tests `ok`.

**Architecture:** ✅ report-only change.

**Notes:** the report is explicit that the card's own reader `{16, 1}` did **not** move in this round
and is therefore not this card's evidence — which is precisely what bullet 3 exists to force, and it
is stated rather than implied.

### IMPL-4 — Refuse a target-IV replan while the parent guide still has dirty cards ✅

**Status:** re-measured because `references/review-cycle-phase-contract.py` and
`tests/test_review_cycle_phase_contract.py`, both in this card's declared scope, changed at
`61576b4` on another lineage. No regression: every DoD reading is identical to round 1's, and the
guard is demonstrably alive.

**DoD checklist:** all 8 met — `{'dirty_gated_iv_guards': 4, 'helper_uses': 6}`; one
`REPAIRABLE_OUTCOMES` inside `accept_target_iv_guide`; the ordering regex reads 1 in each of
`impl-verify/SKILL.md` and `references/review-lifecycle.md`; `wc -c impl-verify/SKILL.md` `32995`;
`skill_payload_budget` rc 0; the dirty-ref refusal, the omitted-IV refusal and both inverted tests
all present and green inside a module that runs 179 tests `ok`.

**Tests:** ✅ probe `V3-2` reddened five of this card's own assertions and restored byte-identically.

**Architecture:** ✅ unchanged by this round.

### IMPL-5 — Refuse a verification-chain head on a machine that has spent no delivery round ✅

**Status:** re-measured for the same scope-change reason. The commit that changed the file edited
`recover_pre_admission_block`, not `PhasePointers.__post_init__`; the guard and its message are
untouched and falsifiable.

**DoD checklist:** all 9 met — the guard raises `EvidenceViolation` at
`references/review-cycle-phase-contract.py:1566-1581` with the spent-round substring; the card's
reading is `{'checks_relating_the_seeded_head_to_the_seeded_guide': 1,
'shape_only_checks_on_the_seeded_head': 1}`; `no inherited` occurs once; coverage floor 85 passes at
86%; `ruff`, `mypy` and `finding_guard` rc 0.

**Tests:** ✅ probe `V3-1` matched its prediction exactly and restored byte-identically.

### IMPL-6 — Replay a proposed multi-admission sequence against the phase machine ✅

**Status:** re-measured for the same scope-change reason; `references/prototype-delivery-phase-machine.md`
also changed at `61576b4`. `## Plan dry run` survives at line 95 and every structural reading holds.

**DoD checklist:** all 10 met — four exports present; `dry_run_planned_sequence(*, machine, steps)`
keyword-only; zero I/O (`builtin_open_calls 0`, `os_attribute_uses 0`, `subprocess_uses 0`);
`impl-guide/SKILL.md` `32977` B; source reader `{'sites_mandating_the_per_attempt_preflight': 15,
'sites_checking_a_proposed_sequence_before_artifacts_exist': 2}`.

---

## Holistic audit

### Consistency across cards — ✅

No cross-card conflict. The round touched one file, `docs/impl-guides/stranded-work-recovery-impl-report-20260902-2010.md`,
and `IMPL-1`'s and `IMPL-3`'s repairs are disjoint sections of it. The three re-measured cards share
one scope file (`references/review-cycle-phase-contract.py`) and the change that landed there closes
a different lineage's `OP-01` without touching any of their guards.

### Regressions — ⚠️

Python: `python3 tools/concurrent_test_run.py` → `Ran 1972 tests in 173.8s across 47 modules
(2 failed)`. The two are exactly the documented pre-existing modules — `tests.test_skill_behaviour`
(10 failures, context-budget drift, owned by
`docs/audits/operator-findings-20260831-1449-tests-review-and-delegated-execution.md#OP-01`) and
`tests.test_dependency_contract` (1 failure, host toolchain pins, owned by
`docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-06`). No module that passed at the
recorded baseline fails now, and no card was downgraded, so no `IV-nn` is owed for a regression.

Node: `npm run test` rc 0 (379 tests, 374 pass, 5 skipped, 0 fail), `npm run test:coverage` rc 0
(`{"status":"passed","tests":379}`), `npm run format:check` rc 0, `npm run lint` rc 0. The **audit**
step is red — see `IV-01`. It is not a regression of this round: `git log -1 -- design-prototype/tools/package.json
design-prototype/tools/package-lock.json` is `7f50b11` of 2026-08-31, and the same policy check read
rc 0 five hours earlier at `28b68c5`; `npm audit` queries the live registry, so the advisory data
moved, not the tree.

### Missed aspects — ✅

Both source findings behind the walked cards are addressed at their own bar.
`operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11` keeps `full` at every gate
point, which is what its own fail-closed rule requires on the measured recall table, and the card
says so rather than claiming a speed-up it did not earn.
`operator-findings-20260901-1235-guide-header-enforcement.md#OP-01` is credited only for the narrow
staged-new widening, with the rest attributed to `IMPL-77`/`IMPL-78`/`IMPL-79`.

### Implementation cleanliness — ⚠️

No debug code, no WIP, no commented-out code, no untracked residue: `git status --porcelain` is empty
before and after this verification. Two observations:

1. **The delivery commit carries an unplanned source change.** `git show --stat 3d94ac9` lists
   `tests/test_report_content_contract.py` (+38 −1) beside the implementation report, while the
   report's own `Ownership result` states "the only repository path this round changes is this
   report". Both are true of their own author — the launched writer changed only the report, and the
   orchestrator added the chain-head predicate widening when committing — but the commit and the
   report disagree about what landed. The change itself is sound and its own tests are green; it
   belongs to the `operator-findings-20260902-1733-chain-head-filename-proxy` lineage, not to any
   card of this guide. Recorded, not made a finding: it changed no card's scope file and no card's
   outcome.
2. **The Claude writer-terminal adapter can never read `complete` for a workflow agent that returns
   through `StructuredOutput`.** `_claude_transcript_writers` requires the last record to be an
   `assistant` record carrying a `text` block; a structured-output agent's last record is the
   `tool_result` `user` record, so `adfb647779ab23fa4` — which did return, with
   `status: "complete"` — is admitted as `blocked`. Both states are admissible, so nothing is
   blocked by this and no outcome changes; recorded because the conservative reading is now
   systematic for this launch shape rather than incidental.

### Quality metrics — ✅

One whole-suite run, not two: `python3 tools/concurrent_test_run.py` writes the per-module coverage
shards the floors read, so no second identical command was run. All four published floors pass from
that combined dataset — `references/finding_guard.py` 92% ≥ 91, `tools/*` 85% ≥ 83,
`references/scratch_workspace.py` 83% ≥ 83, `references/review-cycle-phase-contract.py` 86% ≥ 85 —
plus `references/learning_report_guard.py` 98% ≥ 95. Branch coverage on changed files is N/A because
this round changed no source file. No mutation tool is configured for the Python side; the
falsifiability evidence is the two managed probes above.

### Security & performance of new code — ✅ for this round, ⚠️ for the tree

This round added no input, endpoint, query or loop, so it introduces no new surface. The tree's own
dependency surface moved underneath it: `npm audit` now reports a high-severity `fast-uri` set
(advisories 1158521, 1158524, 1158527, 1158530) and moderate `qs`, `body-parser` and `express`
advisories, all transitive through `firebase-tools@15.26.0`, all with `fixAvailable: true`, and all
in developer tooling rather than shipped product. Carried as `IV-01`.

---

## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|----|------|----------|--------|----------|---------|----------------|
| IV-01 | Gate red | ⚠️ med. | holistic | `design-prototype/tools/package-lock.json` | The published quality-gate block's `npm audit` policy step exits 1: `UNAPPROVED_ADVISORY: advisory 1158506 in package qs`, and behind it a high-severity `fast-uri` set (1158521, 1158524, 1158527, 1158530) plus `body-parser` and `express`, all transitive through `firebase-tools@15.26.0` with `fixAvailable: true`. `quality/npm-audit-policy.json` has `"exceptions": []`, so the gate stays red until the tree moves or an exception is reviewed in. Nothing in the repository changed — the same check read rc 0 at `28b68c5` five hours earlier. | Refresh the lockfile to the fixed transitive versions and re-run the policy check; where a fix is unavailable, record a reviewed, dated exception in `quality/npm-audit-policy.json` naming the advisory and why it does not reach shipped product. |
| IV-02 | Unchecked evidence cell | 💡 low | IMPL-1 | `docs/impl-guides/stranded-work-recovery-impl-report-20260902-2010.md` | A report cell that misstates the evidence it cites passes every gate, and this lineage has now produced three in three rounds. Round 1 cited tables absent from the report it named; round 2's timing table names `50c1b1b` but was measured at `50c1b1b~1` (its `Tests` column sums to 1940 where that tree has 1961, localising exactly to `tests.test_gate_depth` 12 vs 19 and `tests.test_review_cycle_phase_contract` 158 vs 172); round 3 names "the three most expensive modules" as 125.9 s + 84.8 s + 54.5 s = 265.2 s when its own table ranks `tests.test_managed_probe_entrypoint_contract` at 61.3 s third, and flattens `D5`'s `refused` wave arm into "missed". None changed a verdict; all three were found only by a reader re-adding a column. | Add one mechanical check to the Markdown gate readers: where a tracked report carries a per-module table with a `Tests` column and names a measurement commit, its column must sum to the whole-tree count at that commit. That check alone would have caught round 2 and is cheap; a superlative-versus-table check is the same shape if the class recurs. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-01` | the exit status of the published `npm audit` policy step of the `CLAUDE.md` quality-gate block | `cd design-prototype/tools && PATH=/usr/local/Cellar/node@22/22.22.3/bin:$PATH npm ci && d=$(mktemp -d) && npm audit --json > "$d/a.json" 2> "$d/a.err"; printf '%d\n' $? > "$d/a.st"; node quality/check-npm-audit.js "$d/a.json" --stderr "$d/a.err" --exit-status "$d/a.st" --normalized-output "$d/a.norm.json"; echo "policy_rc=$?"` | `policy_rc=1` with `UNAPPROVED_ADVISORY: advisory 1158506 in package qs at node_modules/qs (severity: moderate, range: >=6.14.2 <=6.15.3)` |
| `docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-02` | whether any Markdown gate reader fails a tracked report whose per-module `Tests` column disagrees with the whole-tree count at the measurement commit that report names | From the repository root run `python3 -m unittest tests.test_report_content_contract tests.test_runtime_execution_contract tests.test_finding_guard tests.test_goal_loop_contract tests.test_falsifiable_card_contract tests.test_review_cycle_change_brief_contract tests.test_lightweight_contract` — the seven readers `grep -l tracked_markdown_records tests/*.py` names, minus the uncollectable `tests/contract_support.py` — on the tree as committed; then edit one `Tests` cell of the 47-row table in `docs/impl-guides/stranded-work-recovery-impl-report-20260902-2010.md` by plus one, run the same command again, restore the byte byte-identically and run it a third time. Record all three results. | all three runs report `OK` — no reader reads a timing table's `Tests` column, so the two committed instances (`…-impl-report-20260902-1714.md` summing to 1940 against 1961, and the superlative in `…-impl-report-20260902-2010.md`) are invisible to every gate |

## Recommendation

⚠️ **New target IV planning required** — emits `{IV-01, IV-02}`; run
`/impl-guide docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md low default`
in-package. No card of this guide is dirty — the cumulative verified set is 7 of 7 — so the
repair-before-replan ordering `IMPL-4` enforces is satisfied and the replan is reachable. Neither
finding is a card downgrade, and neither reopens a closed outcome.

## Suggested CLAUDE.md Updates

### Known Issues
- ADD: the published Node gate's `npm audit` policy step is red on advisories in `firebase-tools`' transitive tree (`docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md#IV-01`); the local gate block therefore does not exit 0 end to end until the lockfile moves or a reviewed exception is recorded.

### Pattern Clarifications
- `## Lifecycle`: a previously `verified` card whose declared scope file is changed by **another lineage's** commit must be re-measured by the next verification, not abstained as `not checked`. Measured here: `61576b4` closed a different `OP-01` inside `references/review-cycle-phase-contract.py`, which is the declared scope of `IMPL-4`, `IMPL-5` and `IMPL-6` of this guide; the scope-change rule turned three abstentions into three re-measurements.

### New Patterns to Document
- The Claude writer-terminal adapter reads a workflow agent that returns through `StructuredOutput` as `blocked`, because such a transcript's last record is a `tool_result` `user` record rather than an assistant text record. `blocked` is admissible, so the admission still succeeds; do not read it as a refusal.

## Suggested Memory Updates

- A per-module timing table is checkable in one addition: its `Tests` column must sum to the whole-tree count at the commit it names. Two committed reports in this lineage failed that check and no gate noticed.

## Handoff
- Source: `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`, `docs/impl-guides/stranded-work-recovery-impl-report-20260902-2010.md`, `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md`
- Scope: `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1`, `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-2`, `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-3`, `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-4`, `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-5`, `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-6`, `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-7`, IV-01, IV-02
- State: `verified`
- Evidence: `3d94ac9020832d147719c0db507d681f021164ca`; `python3 tools/concurrent_test_run.py` → `Ran 1972 tests in 173.8s across 47 modules (2 failed)`, both pre-existing and owned elsewhere; `python3 references/scratch_workspace.py run-probes … --owner verifier:stranded-work-recovery-r3` → 2 rows, 2 of 2 restorations byte-verified; `python3 references/finding_guard.py check --root . --base HEAD` rc 0
- Next: `/impl-guide docs/impl-guides/stranded-work-recovery-verify-report-20260902-2052.md low default`
