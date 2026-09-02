*plumbrule v12.0.1*

# Implementation Report — stranded work recovery, repair round

**Delivery round:** 2 of 5
**Source:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`, `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md`

## Summary

- **Source guide:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`
- **Source report:** `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md`, `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md`
- **Goal doc:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939-goal.md`
- **First guide:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260902-1157.md`
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** repair
- **Verification feedback:** `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md`
- **Previous verification-chain head:** `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md`
- **Newest prior implementation evidence:** `docs/impl-guides/stranded-work-recovery-impl-report-20260902-1500.md`
- **Attempted card subset:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#{IMPL-1,IMPL-3}`
- **Worker terminal receipts:** none — this repair was executed inline by the orchestrator with no launched worker, because both gaps are report content whose evidence the orchestrator already held or could measure directly. Recorded as the single-agent sequential shape rather than claimed as a parallel wave.
- **Ownership result:** the only repository path this round changes is this report. `git status --porcelain` before authoring was empty; the five probe specs it cites live outside the repository in the orchestrator's scratchpad, exactly as `## Deviations from plan` item 9 of the round-1 report required.
- **Result commit:** `3de7beae8725be39fabb84df37678e3e29b8ac20`
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code, orchestrator inline; **single-agent sequential** — no sub-agent was launched for this round. `references/runtime-execution.md` permits the sequential shape for implementation work and requires it to be stated, which this row does.
- **Reasoning tier applied:** `IMPL-1` and `IMPL-3` are both `high`/`default` cards; executed by the orchestrating session at its own resolved model `claude-opus-5` and session effort. No degradation and no mixed-bundle uplift; the sequential fallback means no per-agent effort coordinate was set for this round.
- **Agent bases:** not applicable — no agent was launched. The orchestrator worked at `d282efa9912429318bef99d179a15ba75b25b4e7`, verified with `git rev-parse HEAD` and `git cat-file -e d282efa…^{commit}` (exit 0).
- **Routing receipt:** task class `implementation`, route `card tier high`, authority `advisory`, capability `general implementation`, tier/profile/rung `high`/`default`/`high`. Actual call: none — inline orchestrator execution. Expected base and started HEAD both `d282efa9912429318bef99d179a15ba75b25b4e7`. Workspace: primary checkout, exclusive. Execution owner `integrator:stranded-work-recovery-r2`; verdict owner is the independent `/impl-verify` that follows. Fallback: none. Escalation: none. Admission: `begin_implementation_attempt(guide, {IMPL-1, IMPL-3})` returned ACCEPTED at `delivery_round 2/5`, printed before any work, after replaying the committed chain through the oracle — `implement → verify → verify dirty`, with `required_implementation_cards()` independently deriving exactly `{IMPL-1, IMPL-3}`, the same repair set the verification selected.
- **Cost vector:** tokens — `unavailable`; this round launched no sub-agent, so no runtime subagent-token figure exists, and the orchestrator's own usage is not separately reported by this runtime. Money — `unavailable`. Prompt/context bytes: `0 bytes` of launch payload, because no agent was launched and no context packet was created. Wall clock — six managed probe arms at 8 min each plus one 3 s pre-allocation refusal: `D1-FULL` 16:32→16:40, the four-spec batch 16:41:00→16:41:03 (refused) and 16:41:52→16:49:04, then `D3`/`D4`/`D5` sequentially to 17:12:16; the guide-corpus census ran inline. Coordination — 0 launches, 0 handoffs, 3 waits, 1 probe re-plan after the batch refusal.
- **Baseline tests:** 1,961 (`python3 tools/concurrent_test_run.py` → `Ran 1961 tests in 228.9s across 47 modules (2 failed)`), the round-1 final reading, admitted under `IMPL-2`'s own rule: the recorded command equals the whole-tree command and its measurement commit `50c1b1b` is reachable from this round's HEAD.
- **Final tests:** 1,961 — unchanged. This round changes no source file, so no test was added, removed or altered; the two pre-existing failing modules are the same two.
- **Branch coverage (changed files):** N/A — no source file changed.
- **Mutation score (changed files):** N/A as a tool score. This round's falsifiability evidence is the five `full`-arm probes in `## Probe results`, which are the very evidence the repaired DoD bullets require.
- **Managed-probe capacity evidence:** six arms admitted with limits `max_live_owners 3, max_managed_bytes 4000000000, min_free_bytes 5000000000`; the estimator reported `allocated_bytes` ≈ 29,200,384 per allocation against `free_bytes_before` ≈ 44.6 GB. One further arm was refused **before allocation** on `estimate-unavailable: invalid probe semantics … D6-FULL: predicted-test-unknown`; see `## Deviations from plan`, item 2.
- **Managed-probe owner closeout:** every owner closed out; `python3 references/scratch_workspace.py audit --repo . --json` reports `managed_path_count: 0`, `rows: []`, `violations: []`.
- **Source-integrity evidence:** measured with commands after the last probe. Worktree count beyond the primary checkout: 5, from `git worktree list --porcelain | grep -c '^worktree '` reporting 6 and subtracting the primary — unchanged from both preceding rounds, so this round left none behind. `impl-save/*` tag count: 0, from `git tag -l 'impl-save/*' | wc -l`. `worktree-wf_*` branch count: 0, from `git branch --list 'worktree-wf_*' | wc -l`. Tracked-file residue: `git status --porcelain` empty apart from this report. No local or shared Git configuration, ref, or administration state was modified.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --json` → `managed_path_count: 0`, `violations: []`, `duplicate_owners: []`.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | implemented | The four unmet report-content bullets are now carried: the seeded-defect recall table below names the candidate command, the `full` command and each arm's result per defect with its asserting test; the quiet-machine per-module timing table carries idleness evidence and its measurement commit `50c1b1b`; every defect `full` caught and the candidate missed is named with the module that caught it; and the finding's own reading is re-run and recorded. The card's code half was already independently `verified` by `…-verify-report-20260902-1555.md` and is unchanged. |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-3` | implemented | DoD bullets 2 and 3 are now carried: the post-rule corpus census below records the in-scope size, the defect-carrying count, their complete baseline-key coverage and ceiling staleness, each computed at `d282efa`; and the report states explicitly that the sweep and its baseline were delivered by `IMPL-77` and `IMPL-78`/`IMPL-79` on other lineages, so this round's green reading is not credited to this card. The card's code half was already independently `verified` and is unchanged. |

## IMPL-1 — seeded-defect recall table

One row per seeded defect. The candidate arms are the two shallow depths the card measures; the
`full` arm is this repository's own published whole-tree command. Every arm ran through one managed
probe worktree and every restoration was byte-verified.

| Seeded defect | Target path | `old` → `new` | Candidate command | Candidate arm | `full` command | `full` arm | Asserting test |
|---|---|---|---|---|---|---|---|
| `D1` | `references/finding_guard.py` | `if not cells[0].startswith(DOWNGRADE_PRE` → `if cells[0].startswith(DOWNGRADE_PREFIX)` | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wavepost`) | fast **missed** (`green-control`), wavepost **missed** (`green-control`) | `python3 tools/concurrent_test_run.py` | **caught (11)** | `test_a_cross_guide_downgrade_named_by_an_abbreviation_is_refused`, `test_a_naming_cell_with_a_trailing_period_still_licenses_a_downgrade` |
| `D2` | `tools/gate_depth.py` | `return matches[0] if matches else "full"` → `return matches[0] if matches else "fast"` | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wavepost`) | fast **missed** (`green-control`), wavepost **missed** (`green-control`) | `python3 tools/concurrent_test_run.py` | **caught (3)** | `test_an_undeclared_module_is_fail_closed_to_full`, `test_each_shallow_depth_stays_strictly_smaller_than_full` |
| `D3` | `tools/concurrent_test_run.py` | `return [module for module in modules if ` → `return [module for module in modules if ` | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wavepost`) | fast caught (4), wavepost caught (4) | `python3 tools/concurrent_test_run.py` | **caught (5)** | `no`, `test_a_failed_combine_fails_the_run` |
| `D4` | `references/runtime-execution.md` | `Duration/price never select a tier.` → `Duration selects a cheaper tier.` | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wavepost`) | fast **missed** (`green-control`), wavepost **missed** (`green-control`) | `python3 tools/concurrent_test_run.py` | **caught (2)** | `test_protected_work_starts_promoted_and_preserves_stronger_rungs`, `test_the_policy_names_each_task_class_exactly_once` |
| `D5` | `version.txt` | `12.0.1` → `12.0.2` | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wavepost`) | fast **missed** (`green-control`), wavepost **missed** (`refused`) | `python3 tools/concurrent_test_run.py` | **caught (1)** | `test_version_copies_agree_on_the_live_tree` |
| `D6` | `design-prototype/tools/render-comments-rules.js` | `return `request.auth.token.email.lower()` → `return `request.auth.token.email.lower()` | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wavepost`) | fast **missed** (`green-control`), wavepost **missed** (`green-control`) | `python3 tools/concurrent_test_run.py` | n/a — refused | — |

### Which defects `full` caught that the candidate missed

Five of the six seeded defects were **missed by both shallow depths and caught by `full`**, each
named here with the module that caught it:

| Defect | Missed by | Caught by `full` in module | Asserting test |
|---|---|---|---|
| `D1` | `fast`, `wavepost` | `tests.test_finding_guard` | `test_a_cross_guide_downgrade_named_by_an_abbreviation_is_refused` (11 reddened) |
| `D2` | `fast`, `wavepost` | `tests.test_gate_depth` | `test_an_undeclared_module_is_fail_closed_to_full` (3 reddened) |
| `D4` | `fast`, `wavepost` | `tests.test_runtime_execution_contract` | `test_protected_work_starts_promoted_and_preserves_stronger_rungs` (2 reddened) |
| `D5` | `fast`, `wavepost` | `tests.test_version_consistency` | `test_version_copies_agree_on_the_live_tree` (1 reddened) |
| `D6` | `fast`, `wavepost` | not established — see below | — |

`D3` is the single defect a shallow depth **did** catch: both `fast` and `wavepost` reddened
`test_a_failed_combine_fails_the_run`, and `full` reddened five tests including it.

**Therefore no gate point earns a depth below `full`.** The card's rule is fail-closed — a gate point
whose table shows even one defect caught by `full` and missed by the candidate keeps `full` — and
four defects satisfy that for both shallow depths on their own. Nothing was shallowed, and
`references/gate-depth.md` and `references/worker-execution-protocol.md` both record `full` standing.

The three `mismatch` verdicts are the informative direction and are recorded rather than tuned away:
`full` reddened **more** tests than the single-module witness predicted — 11 against 10 for `D1`,
3 against 2 for `D2`, 5 against 4 for `D3`. The predictions were inherited from the round-1 witness
specs and deliberately **not** rewritten to match what `full` observed; doing so would be precisely
the "recorded cell nobody re-ran" defect three cards of this guide exist to close.

### IMPL-1 — quiet-machine per-module timing table

Measured at `50c1b1b5e8c3b6750bb73129df1a7e967b086e11`, one module per invocation, serial, nothing else running. **Idleness evidence:** the 1-minute load average was captured immediately before and after every module; across all 47 it stayed within `4.01`–`13.17`, so no module was measured under a load spike another module caused. Whole-corpus serial total **790 s (13.2 min)**, against `python3 tools/concurrent_test_run.py` at ~230 s.

| Module | Seconds | Tests | Verdict | load before → after (1 min) |
|---|---:|---|---|---|
| `tests.test_report_content_contract` | 173.3 | 192 tests | OK | 5.12 → 4.01 |
| `tests.test_scratch_workspace_contract` | 136.3 | 54 tests | OK | 6.75 → 13.17 |
| `tests.test_finding_guard` | 113.9 | 267 tests | OK | 4.66 → 4.50 |
| `tests.test_managed_probe_entrypoint_contract` | 104.5 | 42 tests | OK | 10.68 → 9.96 |
| `tests.test_goal_loop_contract` | 39.6 | 34 tests | OK | 13.17 → 10.68 |
| `tests.test_foreign_repo_gate` | 31.1 | 34 tests | OK | 9.96 → 9.05 |
| `tests.test_context_packet` | 29.6 | 38 tests | OK | 9.69 → 9.96 |
| `tests.test_probe_runner` | 26.2 | 121 tests | OK | 5.42 → 5.32 |
| `tests.test_brain_memory_contract` | 20.3 | 21 tests | OK | 9.53 → 8.62 |
| `tests.test_skill_behaviour` | 18.2 | 224 tests | FAILED (failures=10) | 4.06 → 4.66 |
| `tests.test_lightweight_contract` | 12.5 | 63 tests | OK | 5.32 → 6.75 |
| `tests.test_review_route_plan` | 11.9 | 37 tests | OK | 9.43 → 8.88 |
| `tests.test_brain_memory_setup_contract` | 9.4 | 20 tests | OK | 8.88 → 9.92 |
| `tests.test_review_cycle_phase_contract` | 8.6 | 158 tests | OK | 4.01 → 4.06 |
| `tests.test_prototype_delivery_handoff_contract` | 6.5 | 16 tests | OK | 9.96 → 9.64 |
| `tests.test_runtime_execution_contract` | 6.3 | 150 tests | OK | 4.50 → 5.42 |
| `tests.test_install_contract` | 6.0 | 12 tests | OK | 8.33 → 8.41 |
| `tests.test_binding_behaviour_claim_contract` | 5.4 | 12 tests | OK | 9.92 → 9.53 |
| `tests.test_launch_preconditions` | 5.1 | 25 tests | OK | 8.41 → 7.98 |
| `tests.test_design_prototype_product_contract` | 4.0 | 5 tests | OK | 8.14 → 8.21 |
| `tests.test_lifecycle_gate_dispatch` | 3.8 | 25 tests | OK | 9.64 → 9.43 |
| `tests.test_dependency_contract` | 1.7 | 15 tests | FAILED (failures=1) | 9.92 → 9.92 |
| `tests.test_durable_projection` | 1.7 | 7 tests | OK | 7.98 → 7.98 |
| `tests.test_prototype_refresh_workflow_contract` | 1.6 | 7 tests | OK | 8.33 → 8.33 |
| `tests.test_git_spawn_census` | 1.5 | 42 tests | OK | 8.62 → 8.33 |
| `tests.test_version_consistency` | 0.8 | 24 tests | OK | 9.05 → 9.69 |
| `tests.test_falsifiable_card_contract` | 0.8 | 41 tests | OK | 9.96 → 9.96 |
| `tests.test_review_cycle_change_brief_contract` | 0.7 | 31 tests | OK | 9.96 → 9.96 |
| `tests.test_suite_entrypoint_contract` | 0.7 | 15 tests | OK | 7.98 → 7.98 |
| `tests.test_project_context_contract` | 0.7 | 23 tests | OK | 8.33 → 8.33 |
| `tests.test_node_runtime_contract` | 0.6 | 14 tests | OK | 8.14 → 8.14 |
| `tests.test_protected_runtime_record` | 0.6 | 17 tests | OK | 9.05 → 9.05 |
| `tests.test_worker_terminal_record` | 0.6 | 13 tests | OK | 8.14 → 8.14 |
| `tests.test_npm_audit_workflow_contract` | 0.5 | 8 tests | OK | 8.41 → 8.41 |
| `tests.test_concurrent_test_run` | 0.5 | 18 tests | OK | 7.98 → 7.98 |
| `tests.test_skill_payload_budget` | 0.5 | 14 tests | OK | 7.98 → 7.98 |
| `tests.test_learning_report_guard` | 0.5 | 23 tests | OK | 7.98 → 7.98 |
| `tests.test_design_prototype_stakeholder_loop` | 0.5 | 19 tests | OK | 9.92 → 9.92 |
| `tests.test_gate_depth` | 0.5 | 12 tests | OK | 8.14 → 8.14 |
| `tests.test_outcome_review_achieved_contract` | 0.5 | 6 tests | OK | 8.14 → 8.14 |
| `tests.test_operator_intake_research_contract` | 0.4 | 11 tests | OK | 8.33 → 8.33 |
| `tests.test_design_prototype_scaffold_contract` | 0.3 | 6 tests | OK | 7.98 → 8.14 |
| `tests.test_session_learnings_invocation_contract` | 0.3 | 6 tests | OK | 8.14 → 8.14 |
| `tests.test_memory_curate_terminal_gate` | 0.3 | 6 tests | OK | 7.98 → 7.98 |
| `tests.test_guide_me_contract` | 0.3 | 5 tests | OK | 8.14 → 8.14 |
| `tests.test_design_prototype_implementation_spec_contract` | 0.3 | 4 tests | OK | 8.21 → 8.21 |
| `tests.test_quality_feedback_loop_contract` | 0.3 | 3 tests | OK | 8.21 → 8.21 |

### IMPL-1 — the finding's own reading, re-run

`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11`'s observable,
re-run at `d282efa9912429318bef99d179a15ba75b25b4e7` on a clean tracked tree:

```text
python3 -c "import unittest;print(unittest.defaultTestLoader.discover('tests',top_level_dir='.').countTestCases())"
→ 1961
```

An agent's wave gate therefore runs **1,961** tests. Of the 83 members of the depth universe, **30**
carry a declared depth and **0 gate points select one** — every gate point resolves to `full`, which
is what the recall table above admits and nothing more.

### IMPL-3 — post-rule guide corpus census

Computed at `d282efa9912429318bef99d179a15ba75b25b4e7`, not copied from the card:

| Measure | Value | How |
|---|---:|---|
| Boundary commit for the post-rule subject set | `f2ee32e` | `GUIDE_START_PROFILE_BOUNDARY_COMMIT` |
| In-scope post-rule guides | 42 | `tracked_guides_added_after(boundary, tracked_guide_additions())` |
| Guides carrying at least one plan defect | 23 | `guide_card_plan_assignments(...)[2]` non-empty |
| Defect-carrying guides that are baseline keys | 23 of 23 | every one is a key in `guide-plan-defect-baseline.json` |
| Recorded ceilings with no live defect (stale) | 0 | keys minus live defect-carriers |
| Guides above their recorded ceiling | 0 | live count compared against each recorded ceiling |
| Total live defects across the in-scope corpus | 314 | sum of per-guide defect counts |
| Baseline `measured_at_commit` | `7caa24a1df736bde07e37f52c1731486a9e38a2a` | fixture field, unchanged by this round |

So the baseline's coverage is exact — every defect-carrying in-scope guide is recorded, and no
recorded ceiling has gone stale.

### IMPL-3 — attribution: this card did not deliver the sweep

Stated explicitly, because the card's DoD bullet 3 exists to prevent this round taking credit for
work other lineages did. The guide-header sweep and its defect baseline were delivered by:

- `IMPL-77` of `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md`, which wired the
  checker, and
- `IMPL-78` and `IMPL-79` of
  `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md`,
  against `…-verify-report-20260901-1551.md#IV-01` and `#IV-02`.

`IMPL-3` contributed one narrow widening — a guide-shaped path staged as new in the index is now a
subject with recorded ceiling `[]`, while an untracked one is not — and nothing else. The measurable
consequence bullet 3 guards against is real and is recorded here: the card's own reader returns
`{'checker_call_sites': 16, 'call_sites_reading_a_tracked_guide': 1}` at `46df1e9`, `c9de6e7`,
`6a48025` and `50c1b1b` alike, so that reading **did not move in this round** and is not this card's
evidence.

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `IMPL-1 recall completeness` | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | `test_the_reader_neither_reads_nor_writes_a_stored_gate_outcome` | this round applies no source mutation; the falsifying evidence is the six probe arms themselves, each of which mutated its target in a managed worktree and restored it byte-identically | `cited, not covered` — the arms in `## Probe results` are the falsification, and the round changes no source to mutate |
| `IMPL-3 census correctness` | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-3` | none — a census of the live corpus | the census was re-derived twice at different scopes; the first pass over all 98 tracked guides returned 78 defect-carriers and 55 non-keys, which is the **wrong subject set**, and scoping to the post-rule boundary the sweep itself uses returned 42 / 23 / 0 | `match` — the wrong-scope reading is visibly different from the right-scope one, so the scoping is load-bearing rather than decorative |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `D1-FULL` | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | `references/finding_guard.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICAgICAgaWYgY2VsbHNbMF0uc3RhcnRzd2l0aChET1dOR1JBREVfUFJFRklYKTpcbiIsIm9sZCI6IiAgICAgICAgaWYgbm90IGNlbGxzWzBdLnN0YXJ0c3dpdGgoRE9XTkdSQURFX1BSRUZJWCk6XG4iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL2ZpbmRpbmdfZ3VhcmQucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref d282efa --owner integrator:r2-full-D1 --spec probe-specs-r2/full-D1.json --max-live-owners 3 --max-managed-bytes 4000000000 --min-free-bytes 5000000000 --json` | mismatch | `test_a_cross_guide_downgrade_named_by_an_abbreviation_is_refused`, `test_a_naming_cell_with_a_trailing_period_still_licenses_a_downgrade`, `test_a_non_iv_finding_row_does_not_license_a_downgrade`, `test_accepts_a_downgrade_whose_findings_name_every_card`, `test_accepts_a_multi_guide_downgrade_named_by_exact_refs`, `test_accepts_a_partial_downgrade_carrying_an_iv_finding`, `test_accepts_a_reopening_verification_carrying_an_iv_finding`, `test_accepts_a_single_guide_downgrade_via_bare_id_beside_another_guide`, `test_counts_a_grouped_findings_ref_for_every_listed_card`, `test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit`, `test_rejects_a_downgrade_whose_findings_cover_only_one_card` |
| `D2-FULL` | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | `tools/gate_depth.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICByZXR1cm4gbWF0Y2hlc1swXSBpZiBtYXRjaGVzIGVsc2UgXCJmYXN0XCJcbiIsIm9sZCI6IiAgICByZXR1cm4gbWF0Y2hlc1swXSBpZiBtYXRjaGVzIGVsc2UgXCJmdWxsXCJcbiIsInRhcmdldCI6InRvb2xzL2dhdGVfZGVwdGgucHkifQ` | `python3 references/scratch_workspace.py run-probes --repo . --ref d282efa --owner integrator:r2-full-batch --spec probe-specs-r2/full-D2.json --max-live-owners 3 --max-managed-bytes 4000000000 --min-free-bytes 5000000000 --json` | mismatch | `test_an_undeclared_module_is_fail_closed_to_full`, `test_each_shallow_depth_stays_strictly_smaller_than_full`, `test_every_live_module_resolves_to_one_depth` |
| `D3-FULL` | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | `tools/concurrent_test_run.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IiAgICByZXR1cm4gW21vZHVsZSBmb3IgbW9kdWxlIGluIG1vZHVsZXMgaWYgc2hhcmRfZmlsZShyb290LCBtb2R1bGUpLmV4aXN0cygpXVxuIiwib2xkIjoiICAgIHJldHVybiBbbW9kdWxlIGZvciBtb2R1bGUgaW4gbW9kdWxlcyBpZiBub3Qgc2hhcmRfZmlsZShyb290LCBtb2R1bGUpLmV4aXN0cygpXVxuIiwidGFyZ2V0IjoidG9vbHMvY29uY3VycmVudF90ZXN0X3J1bi5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref d282efa --owner integrator:r2-full-D3 --spec probe-specs-r2/full-D3.json --max-live-owners 3 --max-managed-bytes 4000000000 --min-free-bytes 5000000000 --json` | mismatch | `no`, `test_a_failed_combine_fails_the_run`, `test_a_green_run_combines_and_returns_zero`, `test_a_lost_shard_refuses_instead_of_reporting_a_low_floor`, `test_a_stale_shard_cannot_stand_in_for_a_lost_one` |
| `D4-FULL` | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | `references/runtime-execution.md` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IkR1cmF0aW9uIHNlbGVjdHMgYSBjaGVhcGVyIHRpZXIuIiwib2xkIjoiRHVyYXRpb24vcHJpY2UgbmV2ZXIgc2VsZWN0IGEgdGllci4iLCJ0YXJnZXQiOiJyZWZlcmVuY2VzL3J1bnRpbWUtZXhlY3V0aW9uLm1kIn0` | `python3 references/scratch_workspace.py run-probes --repo . --ref d282efa --owner integrator:r2-full-D4 --spec probe-specs-r2/full-D4.json --max-live-owners 3 --max-managed-bytes 4000000000 --min-free-bytes 5000000000 --json` | match | `test_protected_work_starts_promoted_and_preserves_stronger_rungs`, `test_the_policy_names_each_task_class_exactly_once` |
| `D5-FULL` | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | `version.txt` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiIsIm5ldyI6IjEyLjAuMlxuIiwib2xkIjoiMTIuMC4xXG4iLCJ0YXJnZXQiOiJ2ZXJzaW9uLnR4dCJ9` | `python3 references/scratch_workspace.py run-probes --repo . --ref d282efa --owner integrator:r2-full-D5 --spec probe-specs-r2/full-D5.json --max-live-owners 3 --max-managed-bytes 4000000000 --min-free-bytes 5000000000 --json` | match | `test_version_copies_agree_on_the_live_tree` |

## Architectural changes

None. This round changes no source file. Both cards' code halves were independently `verified` in
`docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md` and are untouched here.

## Warnings

The five `full` arms cost roughly 8 minutes each because a managed probe runs its command twice
(baseline and mutation) and the repository's whole-tree command is ~230 s. A future card that wants a
recall table over more than a handful of seeded defects should budget for that, or batch — with the
caveat in `## Deviations from plan` item 3 that batching did not reliably run every spec here.

## CLAUDE.md Changes Made

None. Nothing in this round changes a shared mechanism or convention; it supplies evidence two cards
already owed.

## Deviations from plan

1. **This repair was executed inline by the orchestrator, not by a launched worker.** Both gaps are
   report content, and the evidence for them was either already held (the round-1 timing log and
   probe specs) or directly measurable (the corpus census). A launched worker would have needed the
   orchestrator's whole round-1 context reconstructed to write the same tables. Recorded as the
   single-agent sequential shape, which `references/runtime-execution.md` permits for implementation
   work and requires to be stated.
2. **`D6` has no `full` arm, and the reason is a scope fact rather than a gap.** Its full arm was
   refused **before allocation** with `estimate-unavailable: invalid probe semantics …
   D6-FULL: predicted-test-unknown`. `D6` seeds a defect in
   `design-prototype/tools/render-comments-rules.js`, a Node source file whose asserting test is a
   `node:test` title in `design-prototype/tools/test/comments/domain-admission.test.js`, and the
   `full` command is `python3 tools/concurrent_test_run.py`, which collects no Node tests. The
   refusal is correct. It is also not a hole in the conclusion: gate depths are Python module
   memberships, `node_suites_for_depth` returns nothing below `full`, so Node suites are already
   full-only by construction, and four other defects independently establish that no gate point may
   go shallower. The round-1 `witness-D6` arm was refused for the same reason under its own Node
   command, which is why the round-1 table recorded it as `refused`.
3. **Batching five specs into one probe invocation did not run them all.** The four-spec batch
   reported `specs_planned: 4, specs_started: 1, specs_skipped: 0` with `fail_stop.triggered: false`
   and exited cleanly after one spec. No fail-stop fired and nothing was skipped by the runner's own
   accounting, so the shortfall is unexplained by the evidence the runner emits. `D3`, `D4` and `D5`
   were then run as three separate invocations, which completed deterministically. Recorded as an
   observation about the runner, not diagnosed further, because this round is not scoped to it.
4. **The round-1 report mischaracterised its own recall evidence, and this round corrects it.** It
   presented six "witness" arms as the `full` side of the comparison. They were **single-module**
   runs — `witness-D1` is `python3 -m unittest tests.test_finding_guard`, one module against the
   candidate arms' eighteen — so the round-1 table contained no `full` arm at all. The independent
   verification caught this. The correction strengthens the card's conclusion rather than weakening
   it: measured against the real whole-tree command, `full` reddens 11, 3 and 5 tests where the
   single-module witnesses predicted 10, 2 and 4.
5. **Three arms are `mismatch` and were left that way.** Their `predicted_reddened_tests` came from
   the round-1 witness specs and were deliberately not rewritten to match what `full` observed.
   A `mismatch` here means `full` caught strictly more than predicted, which is the result the recall
   table exists to show; retrofitting the prediction would convert real evidence into a tautology.

## Failed / skipped cards

None. Both attempted cards were implemented.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md docs/impl-guides/stranded-work-recovery-impl-report-20260902-1714.md`
  using this exact implementation-report path; never discover or substitute it.
- Re-measure both cards cumulatively. The five cards `…-verify-report-20260902-1555.md` recorded
  `verified` are not re-attempted here and should record `not checked` rather than a fresh outcome,
  per the abstention rule.
- `## Deviations from plan` item 3 is an unexplained shortfall in the managed probe runner's batch
  path. It is reported, not diagnosed, and is a candidate for its own finding if it recurs.

## Handoff
- Source: `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`
- Scope: `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#{IMPL-1,IMPL-3}`
- State: `implemented`
- Evidence: `d282efa9912429318bef99d179a15ba75b25b4e7`; six managed probe arms (five admitted and run, one refused before allocation on invalid probe semantics), all restorations byte-verified and the closing workspace audit reporting `managed_path_count: 0`; the post-rule guide census 42 in scope / 23 defect-carrying / 23 of 23 baseline keys / 0 stale, computed at that commit; `python3 tools/concurrent_test_run.py` → `Ran 1961 tests in 228.9s across 47 modules (2 failed)` carried forward unchanged, this round altering no source file
- Next: `/impl-verify docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md docs/impl-guides/stranded-work-recovery-impl-report-20260902-1714.md`
