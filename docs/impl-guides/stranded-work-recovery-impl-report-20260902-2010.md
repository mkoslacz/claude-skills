*plumbrule v12.0.1*

# Implementation Report — stranded work recovery, repair round

**Delivery round:** 3 of 5
**Source:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`, `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md`

## Summary

- **Source guide:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`
- **Source report:** `docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md`, `docs/audits/operator-findings-20260901-1235-guide-header-enforcement.md`
- **Goal doc:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939-goal.md`
- **First guide:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260902-1157.md`
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** repair
- **Verification feedback:** `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md`
- **Previous verification-chain head:** `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md`
- **Newest prior implementation evidence:** `docs/impl-guides/stranded-work-recovery-impl-report-20260902-1714.md`
- **Attempted card subset:** `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#{IMPL-1,IMPL-3}`
- **Worker terminal receipts:** this round was authored by a **launched agent**, not by the orchestrator inline. That is the whole reason the round exists: round 2 (`docs/impl-guides/stranded-work-recovery-impl-report-20260902-1714.md`) was written inline by the still-running orchestrator, and `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md` then blocked pre-admission with `Missing admission coordinate: admitted_writer_owners`, because a session that has not terminated cannot be a terminal writer. This agent terminates when it returns, so it is a terminal writer and the writer half of the admission record exists. The launching half — the `Workflow(script) -> agent(prompt, {model, effort})` call and its recorded `effort` coordinate — is held by the orchestrator, not readable from inside this agent; it is not restated here as though it had been read.
- **Ownership result:** the only repository path this round changes is this report, `docs/impl-guides/stranded-work-recovery-impl-report-20260902-2010.md`. `git status --porcelain` was empty before authoring and its only entry after is this file. No other path was created, edited, staged, committed or removed; the timing and validation scratch files live outside the repository in the session scratchpad.
- **Result commit:** `61576b4287aeff9f4acd4261eba5cc7ca5da3ebf`
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code, launched subagent; **single-agent sequential** — one agent holds both cards, and no further sub-agent was launched beneath it. `references/runtime-execution.md` permits the sequential shape for implementation work and requires it to be stated, which this row does. Workspace: the primary checkout, exclusive; no managed mutation probe was allocated this round.
- **Reasoning tier applied:** `IMPL-1` is a `high` card and `IMPL-3` a `standard` card, both on the `default` start profile; both were executed by this single launched agent at its own resolved model `claude-opus-5`. The effort coordinate of the launching call is recorded by the orchestrator's launch record and is not observable from inside this agent, so it is named as unread rather than asserted. No degradation, no mixed-bundle uplift, and no off-table card: the agent holding the `standard` card is the same one holding the `high` card, so neither card ran below its own rung.
- **Agent bases:** one agent, base `61576b4287aeff9f4acd4261eba5cc7ca5da3ebf`, confirmed with `git rev-parse HEAD` printing that SHA and `git cat-file -e 61576b4287aeff9f4acd4261eba5cc7ca5da3ebf^{commit}` exiting `0` before any reading was taken. No mismatch to resolve.
- **Routing receipt:** task class `implementation`, route `card tier high` (the stronger of the two cards' rungs), authority `advisory`, capability `general implementation`, tier/profile/rung `high`/`default`/`high`. Actual call: a launched Claude Code subagent at model `claude-opus-5`; the effort parameter of that call is the orchestrator's launch-record coordinate and is not readable here. Expected base and started HEAD both `61576b4287aeff9f4acd4261eba5cc7ca5da3ebf`, with a clean tree. Workspace: primary checkout, exclusive. Execution owner `integrator:stranded-work-recovery-r3`; the verdict owner is the independent `/impl-verify` that follows and is a different session. Fallback: none. Escalation: none.
- **Cost vector:** tokens — `unavailable`; this runtime reports no per-agent token figure to the agent itself, and this round launched no sub-agent whose usage could be attributed. Money — `unavailable`. Prompt/context bytes: `4,454 B` of launch payload, measured by transcribing the launch task prompt to a scratch file and running `wc -c` on it; em dashes were normalized to hyphens in that transcription, so the true payload is a few bytes larger and this figure is a floor, not an equality. Wall clock — two blocking measurements dominate: `python3 tools/concurrent_test_run.py` at 153.2 s, and the 47-module serial timing sweep at 490.7 s; every other reading in this report returned in under 30 s. Coordination — 1 launch (this agent), 0 handoffs, 2 waits (the two backgrounded measurements, each blocked on exactly once), 0 retries.
- **Baseline tests:** recorded baseline 1,961, `python3 tools/concurrent_test_run.py`, measurement commit `50c1b1b5e8c3b6750bb73129df1a7e967b086e11` — admitted under `IMPL-2`'s rule, because the recorded command equals this repository's whole-tree command and its measurement commit is reachable from this round's HEAD. It then **disagrees with the live tree and the live count wins**: measured at `61576b4287aeff9f4acd4261eba5cc7ca5da3ebf` the whole-tree command reports `Ran 1971 tests in 153.2s across 47 modules (2 failed)`. The `+10` is fully attributed below and originates outside this guide.
- **Final tests:** 1,971 (+0 new). This round changes no source or test file, so no test was added, removed or altered; the two failing modules are the two already failing at the baseline.
- **Branch coverage (changed files):** N/A — no source file changed.
- **Mutation score (changed files):** N/A as a tool score, and this round deliberately claims **no** probe evidence of its own: `## Probe results` is empty and no prose asserts otherwise. The falsifying evidence for the two cards' code halves was produced by the independent verification `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md`, which recorded both code halves as met, and is cited rather than re-asserted here.
- **Managed-probe capacity evidence:** `not applicable` — this round allocated no managed mutation probe. Both repaired bullets are report content measured read-only against the primary checkout, and no arm of this round mutates a tracked file.
- **Managed-probe owner closeout:** no owner was registered this round. The global audit `python3 references/scratch_workspace.py audit --repo . --json` reports `managed_path_count: 0`, `managed_registered_count: 0`, `rows: []`, `duplicate_owners: []`, `violations: []`.
- **Source-integrity evidence:** worktrees beyond the primary checkout: 5, from `git worktree list --porcelain | grep -c '^worktree '` reporting 6 and subtracting the primary — unchanged across rounds 1, 2 and 3, so this round left none behind. `impl-save/*` tags: 0, from `git tag -l 'impl-save/*' | wc -l`. `worktree-wf_*` branches: 0, from `git branch --list 'worktree-wf_*' | wc -l`. Tracked-file residue: `git status --porcelain` printed nothing before authoring and names only this report after it; the index was never written, since this round stages nothing. No local or shared Git configuration, ref, hook or administration state was created, modified or removed, and no managed root was allocated.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --json` → `managed_path_count: 0`, `managed_registered_count: 0`, `rows: []`, `violations: []`, `duplicate_owners: []`, `registry_path_divergence: []`, `private_object_stores: []`.
- **Total cards:** 2 | ✅ 2 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — but both cards share one *procedural* cause, recorded in `## Deviations from plan` item 1: neither was ever a code gap, and both stayed open because the round that did the work could not produce an admissible writer record.

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | implemented | The four report-content bullets `…-verify-report-20260902-1555.md` recorded unmet are carried below and re-measured at this round's commit: the seeded-defect recall table with the candidate command, the `full` command and each arm's outcome per defect with its asserting test; the per-module timing table with idleness evidence and its measurement commit, **re-measured here** after this round found round 2's table was taken one commit early; every defect `full` caught and the candidate missed, named with the module that caught it; and the finding's own reading re-run, giving `1971` where round 2 recorded `1961`. The card's code half was independently recorded met by `…-verify-report-20260902-1555.md` and is untouched. |
| `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-3` | implemented | DoD bullets 2 and 3 are carried and independently re-measured at this round's commit: the post-rule corpus census records 44 guides in scope, 23 defect-carrying, 23 of 23 covered as baseline keys and 0 stale ceilings — the in-scope figure moved from round 2's 42 and the move is attributed below — and the report states outright that the sweep and its baseline were delivered by `IMPL-77` and `IMPL-78`/`IMPL-79` on other lineages. The card's own reader returns `{'checker_call_sites': 16, 'call_sites_reading_a_tracked_guide': 1}`, unchanged, and is recorded as not being this card's evidence. The code half was independently recorded met and is untouched. |

## What this round re-measured, and where it disagrees with round 2

Every number below was produced by this agent at `61576b4287aeff9f4acd4261eba5cc7ca5da3ebf` on a
clean tree. Round 2's figures are quoted only as the comparison; none was adopted.

| Reading | Round 2 | This round | Disagreement |
|---|---|---|---|
| `IMPL-1` finding observable (test count) | 1,961 | **1,971** | `+10`, fully attributed — see below |
| Whole-tree gate | `Ran 1961 tests in 228.9s across 47 modules (2 failed)` | `Ran 1971 tests in 153.2s across 47 modules (2 failed)` | same 47 modules, same 2 failures, `+10` tests, `-75.7 s` |
| `IMPL-3` card reader | `{'checker_call_sites': 16, 'call_sites_reading_a_tracked_guide': 1}` | identical | none |
| Post-rule corpus, in scope | 42 | **44** | `+2`, both clean — see below |
| Post-rule corpus, defect-carrying | 23 | 23 | none |
| Defect-carriers that are baseline keys | 23 of 23 | 23 of 23 | none |
| Stale recorded ceilings | 0 | 0 | none |
| Total live defects in scope | 314 | 314 | none |
| Serial per-module timing total | 790.2 s | **490.7 s** | round 2's table was measured one commit early — see `## Deviations from plan` item 2 |

**The `+10` tests.** `git diff --name-only d282efa..HEAD` names exactly two test modules,
`tests/test_report_content_contract.py` and `tests/test_review_cycle_phase_contract.py`. Counting
`    def test_` in each at `d282efa` and at HEAD gives `192 → 195` and `172 → 179`: `+3` and `+7`,
which is the whole `+10`. Both changes arrived on commits belonging to other findings
(`3de7bea`, `52124bc`, `61576b4`), not to this guide. `1961 + 10 = 1971` closes exactly.

**The `+2` in-scope guides.** Two guide-shaped paths entered the post-`f2ee32e` corpus since
`d282efa`: `docs/impl-guides/operator-findings-20260902-1733-chain-head-filename-proxy-impl-guide-20260902-1734.md`
and `docs/impl-guides/operator-findings-20260902-1930-pre-admission-recovery-unreachable-impl-guide-20260902-1932.md`.
Running `guide_card_plan_assignments` over each returns **0 defects**, which is precisely why the
defect-carrying count, the baseline-key coverage and the stale-ceiling count all stayed put while
the corpus grew. A census that had moved on those three axes as well would have been the signal
worth stopping for; this one did not.

## IMPL-1 — seeded-defect recall table

One row per seeded defect. The candidate arms are the two shallow depths the card measures; the
`full` arm is this repository's published whole-tree command. **Provenance, stated plainly:** the
six arms themselves were executed and restored by round 2, and are recorded in
`docs/impl-guides/stranded-work-recovery-impl-report-20260902-1714.md` `## Probe results`, a
committed and citable artifact. This round did **not** re-execute them and claims no arm of its own —
`## Probe results` here is empty for exactly that reason. What this round re-measured is the
*verdict* the table feeds: the depth memberships, the per-selection test counts and the gate-point
call sites, all below, which are what decide whether any gate point may go shallower.

| Seeded defect | Target path | `old` → `new` | Candidate command | Candidate arm | `full` command | `full` arm | Asserting test |
|---|---|---|---|---|---|---|---|
| `D1` | `references/finding_guard.py` | `if not cells[0].startswith(DOWNGRADE_PREFIX):` → `if cells[0].startswith(DOWNGRADE_PREFIX):` | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wave`) | fast **missed**, wave **missed** | `python3 tools/concurrent_test_run.py` | **caught (11 tests)** | `test_a_cross_guide_downgrade_named_by_an_abbreviation_is_refused` |
| `D2` | `tools/gate_depth.py` | `return matches[0] if matches else "full"` → `… else "fast"` | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wave`) | fast **missed**, wave **missed** | `python3 tools/concurrent_test_run.py` | **caught (3 tests)** | `test_an_undeclared_module_is_fail_closed_to_full` |
| `D3` | `tools/concurrent_test_run.py` | `… if not shard_file(root, module).exists()` → `… if shard_file(root, module).exists()` | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wave`) | fast caught (4), wave caught (4) | `python3 tools/concurrent_test_run.py` | **caught (5 tests)** | `test_a_failed_combine_fails_the_run` |
| `D4` | `references/runtime-execution.md` | `Duration/price never select a tier.` → `Duration selects a cheaper tier.` | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wave`) | fast **missed**, wave **missed** | `python3 tools/concurrent_test_run.py` | **caught (2 tests)** | `test_the_policy_names_each_task_class_exactly_once` |
| `D5` | `version.txt` | `12.0.1` → `12.0.2` | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wave`) | fast **missed**, wave **missed** | `python3 tools/concurrent_test_run.py` | **caught (1 test)** | `test_version_copies_agree_on_the_live_tree` |
| `D6` | `design-prototype/tools/render-comments-rules.js` | a Firestore-rules domain comparison inverted | `python3 -m unittest` ×18 modules (`fast`) / ×30 (`wave`) | fast **missed**, wave **missed** | `python3 tools/concurrent_test_run.py` | n/a — refused before allocation | — |

### Which defects `full` caught that the candidate missed

Four of the six seeded defects were missed by **both** shallow depths and caught by `full`, each
named here with the module that caught it. This is the fail-closed input the card's verdict rule
reads, and one such row alone is already decisive.

| Defect | Missed by | Caught by `full` in module | Asserting test |
|---|---|---|---|
| `D1` | `fast`, `wave` | `tests.test_finding_guard` | `test_a_cross_guide_downgrade_named_by_an_abbreviation_is_refused` |
| `D2` | `fast`, `wave` | `tests.test_gate_depth` | `test_an_undeclared_module_is_fail_closed_to_full` |
| `D4` | `fast`, `wave` | `tests.test_runtime_execution_contract` | `test_the_policy_names_each_task_class_exactly_once` |
| `D5` | `fast`, `wave` | `tests.test_version_consistency` | `test_version_copies_agree_on_the_live_tree` |
| `D6` | `fast`, `wave` | not established — the `full` arm was refused before allocation, because `python3 tools/concurrent_test_run.py` collects no Node suite and the asserting test is a `node:test` title | — |

`D3` is the single defect a shallow depth did catch: both shallow arms and `full` failed
`test_a_failed_combine_fails_the_run`.

**Therefore no gate point earns a depth below `full`, and none was moved.** The card's rule is
fail-closed — a gate point whose table shows even one defect caught by `full` and missed by the
candidate keeps `full` — and four defects satisfy that independently for both shallow depths.
Re-measured here at this round's commit, that is exactly what the tree still says:

```text
grep -rn -- "--depth" tools references tests */SKILL.md
→ tools/concurrent_test_run.py:240:    parser.add_argument("--depth", default="full")
→ tests/test_gate_depth.py:37:    r"--depth\s+(fast|wave)\b|select(?:s|ing|ed)?\s+`(fast|wave)`"
→ tests/test_gate_depth.py:164:                    runner.main(["--root", str(root), "--depth", "fast"]), 0
→ tests/test_gate_depth.py:174:                code = runner.main(["--root", str(root), "--depth", "not-a-depth"])
→ references/worker-execution-protocol.md:165:run `python3 tools/concurrent_test_run.py --depth full`. …
→ start-impl/SKILL.md:235:     is `python3 tools/concurrent_test_run.py --depth full`; in a target repository it is that
```

The two real gate points — `references/worker-execution-protocol.md:165` and
`start-impl/SKILL.md:235` — both name `--depth full`. The only other occurrences are the runner's own
default and three lines inside `tests/test_gate_depth.py`, one of which is the guard pattern that
makes a shallower name at a gate point fail. No gate point selects a shallow depth.

The cumulative repair the card required is in place and re-measured here:

```text
python3 -c "import sys,pathlib;sys.path.insert(0,'.');from tools.gate_depth import modules_for_depth,discover_node_suites;r=pathlib.Path('.');f=set(modules_for_depth('fast',r));w=set(modules_for_depth('wave',r));u=set(modules_for_depth('full',r));print(len(f),len(w),len(u),len(discover_node_suites(r)),len(f&w),f<=w)"
→ 18 30 47 36 18 True
```

`modules_for_depth("wave")` now returns 30 modules containing all 18 `fast` members
(`len(f&w)` is 18 and `f <= w` is `True`), where the guide-time reading was `18 12 47 36 0 False`.
Tests per selection moved with it:

```text
python3 -c "import sys,pathlib,unittest;sys.path.insert(0,'.');from tools.gate_depth import modules_for_depth;r=pathlib.Path('.');l=unittest.defaultTestLoader;print({d:sum(l.loadTestsFromName(m).countTestCases() for m in modules_for_depth(d,r)) for d in ('fast','wave','full')})"
→ {'fast': 273, 'wave': 536, 'full': 1971}
```

`wave` was 263 at guide time — *fewer* than `fast`'s 273, the disjointness defect the card named.
It is now 536, strictly above `fast` and strictly below `full`.

### IMPL-1 — the finding's own reading, re-run

`docs/audits/operator-findings-20260823-2348-suite-speed-and-loop-guard.md#OP-11`'s observable,
re-run by this agent at `61576b4287aeff9f4acd4261eba5cc7ca5da3ebf` on a clean tree:

```text
python3 -c "import unittest;print(unittest.defaultTestLoader.discover('tests',top_level_dir='.').countTestCases())"
→ 1971
```

`Value at emission` was 1,750 tests per agent gate with 0 carrying a declared depth. An agent's wave
gate now runs **1,971** tests. Of the 83 members of the depth universe (47 Python modules + 36 Node
suites), **30** carry a declared depth and **0 gate points select one** — every gate point resolves
to `full`, which is what the recall table admits and nothing more. Round 2 recorded 1,961 for this
same observable; the `+10` is attributed above and comes from two test modules changed by other
findings' commits, not from this guide.

### IMPL-1 — per-module timing table, re-measured

Measured by this agent at `61576b4287aeff9f4acd4261eba5cc7ca5da3ebf`, one module per invocation,
serial, nothing else of this session running. **This replaces round 2's table rather than carrying
it**, for the reason in `## Deviations from plan` item 2: that table names `50c1b1b` and was taken at
`50c1b1b~1`, before `IMPL-1`'s own tests existed. **Idleness evidence:** the 1-minute load average
was captured immediately before and after every module; across all 47 it stayed within
`3.39`–`8.27`, so no module was measured under a load spike a neighbouring module caused.
Whole-corpus serial total **490.7 s (8.2 min)** for **1971 tests**, against
`python3 tools/concurrent_test_run.py` at 153.2 s — a 3.20x speed-up for the
concurrent runner on this host.

The column that makes this table checkable is `Tests`: it sums to **1971**, which equals the
whole-tree count measured independently at the same commit. That equality is the check round 2's
table fails, and it costs one addition to run.

| Module | Seconds | Tests | Verdict | load before → after (1 min) |
|---|---:|---:|---|---|
| `tests.test_report_content_contract` | 125.9 | 195 | OK | 5.74 → 3.67 |
| `tests.test_finding_guard` | 84.8 | 267 | OK | 7.19 → 5.26 |
| `tests.test_managed_probe_entrypoint_contract` | 61.3 | 42 | OK | 4.58 → 6.51 |
| `tests.test_scratch_workspace_contract` | 54.5 | 54 | OK | 3.95 → 3.39 |
| `tests.test_goal_loop_contract` | 26.1 | 34 | OK | 4.86 → 5.09 |
| `tests.test_foreign_repo_gate` | 22.1 | 34 | OK | 5.26 → 4.86 |
| `tests.test_probe_runner` | 19.6 | 121 | OK | 6.51 → 5.80 |
| `tests.test_skill_behaviour` | 14.3 | 224 | FAILED (failures=10) | 3.39 → 3.72 |
| `tests.test_context_packet` | 12.0 | 38 | OK | 7.92 → 7.47 |
| `tests.test_brain_memory_contract` | 11.4 | 21 | OK | 8.27 → 8.26 |
| `tests.test_lightweight_contract` | 8.2 | 63 | OK | 4.70 → 4.58 |
| `tests.test_review_cycle_phase_contract` | 6.3 | 179 | OK | 3.67 → 3.86 |
| `tests.test_review_route_plan` | 5.6 | 37 | OK | 3.86 → 4.12 |
| `tests.test_runtime_execution_contract` | 5.4 | 150 | OK | 4.12 → 3.95 |
| `tests.test_install_contract` | 4.4 | 12 | OK | 5.09 → 4.84 |
| `tests.test_brain_memory_setup_contract` | 4.3 | 20 | OK | 8.26 → 7.92 |
| `tests.test_launch_preconditions` | 4.0 | 25 | OK | 4.84 → 4.70 |
| `tests.test_binding_behaviour_claim_contract` | 3.4 | 12 | OK | 8.27 → 8.27 |
| `tests.test_prototype_delivery_handoff_contract` | 2.4 | 16 | OK | 5.80 → 5.74 |
| `tests.test_design_prototype_product_contract` | 2.3 | 5 | OK | 7.47 → 7.19 |
| `tests.test_lifecycle_gate_dispatch` | 1.9 | 25 | OK | 4.70 → 4.70 |
| `tests.test_durable_projection` | 1.0 | 7 | OK | 7.19 → 7.19 |
| `tests.test_git_spawn_census` | 1.0 | 42 | OK | 4.86 → 4.86 |
| `tests.test_dependency_contract` | 0.9 | 15 | FAILED (failures=1) | 7.47 → 7.47 |
| `tests.test_prototype_refresh_workflow_contract` | 0.9 | 7 | OK | 5.74 → 5.74 |
| `tests.test_falsifiable_card_contract` | 0.5 | 41 | OK | 7.19 → 7.19 |
| `tests.test_suite_entrypoint_contract` | 0.5 | 15 | OK | 3.72 → 3.82 |
| `tests.test_learning_report_guard` | 0.4 | 23 | OK | 4.70 → 4.70 |
| `tests.test_node_runtime_contract` | 0.4 | 14 | OK | 6.51 → 6.51 |
| `tests.test_review_cycle_change_brief_contract` | 0.4 | 31 | OK | 3.67 → 3.67 |
| `tests.test_version_consistency` | 0.4 | 24 | OK | 3.82 → 3.82 |
| `tests.test_worker_terminal_record` | 0.4 | 13 | OK | 3.82 → 3.82 |
| `tests.test_concurrent_test_run` | 0.3 | 18 | OK | 7.92 → 7.92 |
| `tests.test_design_prototype_stakeholder_loop` | 0.3 | 19 | OK | 7.19 → 7.19 |
| `tests.test_gate_depth` | 0.3 | 19 | OK | 4.86 → 4.86 |
| `tests.test_guide_me_contract` | 0.3 | 5 | OK | 5.09 → 5.09 |
| `tests.test_npm_audit_workflow_contract` | 0.3 | 8 | OK | 6.51 → 6.51 |
| `tests.test_project_context_contract` | 0.3 | 23 | OK | 5.80 → 5.80 |
| `tests.test_skill_payload_budget` | 0.3 | 14 | OK | 3.72 → 3.72 |
| `tests.test_design_prototype_implementation_spec_contract` | 0.2 | 4 | OK | 7.47 → 7.47 |
| `tests.test_design_prototype_scaffold_contract` | 0.2 | 6 | OK | 7.19 → 7.19 |
| `tests.test_memory_curate_terminal_gate` | 0.2 | 6 | OK | 6.51 → 6.51 |
| `tests.test_operator_intake_research_contract` | 0.2 | 11 | OK | 6.51 → 6.51 |
| `tests.test_outcome_review_achieved_contract` | 0.2 | 6 | OK | 6.51 → 6.51 |
| `tests.test_protected_runtime_record` | 0.2 | 17 | OK | 5.80 → 5.80 |
| `tests.test_quality_feedback_loop_contract` | 0.2 | 3 | OK | 5.74 → 5.74 |
| `tests.test_session_learnings_invocation_contract` | 0.2 | 6 | OK | 3.39 → 3.39 |

The two non-`OK` verdicts are the two modules declared red before this round started and owned
elsewhere: `tests.test_skill_behaviour` (context-budget drift, `docs/audits/operator-findings-20260831-1449-tests-review-and-delegated-execution.md#OP-01`)
and `tests.test_dependency_contract` (host toolchain pins, `docs/audits/operator-findings-20260901-1043-flow-speed-gaps.md#OP-06`).
Every other module is green.

`tools/gate_depth.py`'s membership comment claims the shallow groups are "the quiet-machine
profile's measured low-cost and middle-cost groups". This table is the measurement that backs that
claim at this commit, and — checked rather than asserted — it does back it, though not as tidily as
"low-cost" suggests:

- The 18 `fast` members cost **32.4 s** of the 490.7 s corpus, **6.6%**, for 273 of 1,971 tests.
- The 30 `wave` members cost **81.2 s**, **16.5%**.
- The three most expensive modules — `tests.test_report_content_contract` (125.9 s),
  `tests.test_finding_guard` (84.8 s) and `tests.test_scratch_workspace_contract` (54.5 s) — are in
  **neither** shallow group. Together they are 265.2 s, 54% of the whole corpus.
- The one qualification the comment does not survive intact: the slowest `fast` member,
  `tests.test_brain_memory_contract` at 11.4 s, ranks **10th of 47** by cost. So `fast` is not
  simply the cheapest 18 modules; it is a set that happens to exclude every expensive one. The
  membership is defensible on this measurement, and the word "low-cost" is a fair summary of the
  aggregate, but a reader deriving membership *from* cost would not reproduce this exact set.

### IMPL-3 — post-rule guide corpus census

Computed by this agent at `61576b4287aeff9f4acd4261eba5cc7ca5da3ebf`, through the sweep's own
derivations rather than a re-implementation of them: `tracked_guide_additions()`,
`tracked_guides_added_after(GUIDE_START_PROFILE_BOUNDARY_COMMIT, additions)`,
`guide_card_plan_assignments`, `guide_plan_baseline_failures` and `trimmed_guide_plan_baseline`, all
imported from `tests/test_runtime_execution_contract.py`. Not copied from the card and not copied
from round 2.

| Measure | Value | How |
|---|---:|---|
| Boundary commit for the post-rule subject set | `f2ee32e` | `GUIDE_START_PROFILE_BOUNDARY_COMMIT` |
| In-scope post-rule guides | 44 | `tracked_guides_added_after(boundary, tracked_guide_additions())` |
| Guides carrying at least one plan defect | 23 | `guide_card_plan_assignments(body)[2]` non-empty |
| Defect-carrying guides that are baseline keys | 23 of 23 | every carrier is a key in `guide-plan-defect-baseline.json`; the set difference is empty |
| Baseline keys in total | 23 | no key exists that is not a live carrier |
| Recorded ceilings with no live defect (stale) | 0 | `trimmed_guide_plan_baseline` drops nothing; 0 stale keys, 0 stale defect strings |
| Guides above their recorded ceiling | 0 | `guide_plan_baseline_failures` returns empty for every carrier |
| Total live defects across the in-scope corpus | 314 | sum of per-guide defect counts |
| Baseline `measured_at_commit` | `7caa24a1df736bde07e37f52c1731486a9e38a2a` | fixture field, unchanged by this round |

The baseline's coverage is therefore **exact in both directions**: every defect-carrying in-scope
guide is recorded, and no recorded ceiling has gone stale. The corpus grew by two guides since round
2 and every one of the other seven axes held, because both new guides are clean — the attribution is
in `## What this round re-measured` above.

### IMPL-3 — the card's own reader, re-run

```text
python3 -c "import ast,re;P=chr(124);FN={'guide_card_plan_assignments','implementation_card_assignments','execution_plan_assignments'};S=re.compile(P.join(['read_text','ls-files','tracked_','iterdir','rglob','open\(']));t=open('tests/test_runtime_execution_contract.py',encoding='utf-8').read();c=[n for n in ast.walk(ast.parse(t)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in FN and n.args];print({'checker_call_sites':len(c),'call_sites_reading_a_tracked_guide':sum(1 for n in c if S.search(ast.unparse(n.args[0])))})"
→ {'checker_call_sites': 16, 'call_sites_reading_a_tracked_guide': 1}
```

Exit `0`. It prints one `SyntaxWarning: "\(" is an invalid escape sequence` to stderr; that warning
is the recorded cell as written and is not a failure. The single tracked-guide call site is
`RuntimeExecutionContractTests.test_every_post_rule_guide_satisfies_header_contract` — naming it is
the DoD's requirement, because the bare number is not the evidence.

### IMPL-3 — attribution: this card did not deliver the sweep

Stated outright, because the card's DoD bullet 3 exists precisely to stop this round taking credit
for work other lineages did. The guide-header sweep and its defect baseline were delivered by:

- **`IMPL-77`** of `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md`, which wired the
  checker (`05d2987`, then parked by `4274a0c`), and
- **`IMPL-78`** and **`IMPL-79`** of
  `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551-impl-guide-20260901-1813.md`,
  sourced from `…-verify-report-20260901-1551.md#IV-01` and `#IV-02`, which unparked it with its
  per-guide ceiling (`076a2db`).

None of those is sourced from `OP-01`, and a verifier must not credit any of them to `IMPL-3`.
`IMPL-3` contributed exactly one narrow widening — a guide-shaped path staged as new in the index is
now a subject with recorded ceiling `[]`, while an untracked, unstaged one is not — and nothing else.

The consequence bullet 3 guards against is measurable and is recorded here rather than asserted: the
card's own reader returns `{'checker_call_sites': 16, 'call_sites_reading_a_tracked_guide': 1}` at
`46df1e9`, `c9de6e7`, `6a48025`, `50c1b1b` and now at `61576b4` alike. **That reading did not move in
this round and is not this card's evidence.** The decisive axis moved `0 → 1` before this guide's
round 1, on those other lineages.

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `IMPL-1 recall verdict` | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-1` | `test_no_gate_point_names_an_unadmitted_shallow_depth` | this round applies no source mutation; the verdict inputs were re-derived instead — memberships `18 30 47 36 18 True`, selections `{'fast': 273, 'wave': 536, 'full': 1971}`, and the six `--depth` call sites, of which the two gate points name `full` | `cited, not covered` — two named independent mechanisms hold the bullet: the committed arms in `…-impl-report-20260902-1714.md` and this round's re-derivation of the verdict inputs. No source changed here, so there is nothing for this round to mutate |
| `IMPL-3 census correctness` | `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#IMPL-3` | `test_every_post_rule_guide_satisfies_header_contract` | the census was derived through the sweep's own imported functions rather than a re-implementation, and scoped to the post-`f2ee32e` boundary the sweep itself uses; the corpus moved 42 → 44 while all seven other axes held | `cited, not covered` — the scoping is load-bearing and visibly so: the two guides that entered the corpus carry 0 defects each, which is exactly why the defect, coverage and staleness axes did not move with the size axis |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Zero rows, and that is a deliberate claim of nothing. This round allocated no managed mutation
probe, executed no arm, and mutated no tracked file. Every falsifying arm this report *describes*
belongs to `docs/impl-guides/stranded-work-recovery-impl-report-20260902-1714.md` and to
`docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md`, both committed, both cited
by exact path, and neither restated here as this round's own evidence.

## Architectural changes

None. This round changes no source file, no reference, no skill and no test. Both cards' code halves
were independently recorded met in `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1555.md`
and are untouched.

## Warnings

1. **A recorded measurement commit is only as good as the reader who re-derives it.** Round 2's
   per-module timing table names `50c1b1b` and was in fact taken at `50c1b1b~1` — see
   `## Deviations from plan` item 2. Nothing in the toolkit checks a timing table's commit cell,
   because a host timing measurement is deliberately not an invariant; the cell is checked only by
   someone adding the column's test counts and comparing the sum. That is a cheap check and it
   caught a real error here. Consider it whenever a report carries a per-module table.
2. Two occurrences now of the same shape — a report citing evidence at a commit it did not actually
   measure at. Round 1 cited tables that were not in the report it named (recorded as `IV`-class
   feedback by `…-verify-report-20260902-1555.md`); round 2 named a commit one earlier than the
   measurement. Both are cheap to detect after the fact and neither was caught by a gate. Not yet a
   shared mechanism at 2 occurrences, per the fix-level rule; recorded here as the second.

## CLAUDE.md Changes Made

None. This round changes no shared mechanism or convention; it supplies evidence two cards already
owed, produced by a writer whose record can be admitted.

## Deviations from plan

1. **This round exists for a writer-record reason, not a code reason, and neither card's scope was
   re-opened.** Round 2 repaired the same two cards' content inline, from the still-running
   orchestrator. `docs/impl-guides/stranded-work-recovery-verify-report-20260902-1857.md` then
   blocked pre-admission with `Missing admission coordinate: admitted_writer_owners` and recorded
   every one of the seven cards `not checked` — an abstention, not a downgrade, so no `IV-nn` row is
   owed by it and none by this report. This round re-authors the same two cards' evidence from a
   **launched** agent so that a terminal writer owner exists. The guide's card scopes were not
   re-entered: `#### Scope > Files` for both cards lists source files, and this round edits none of
   them.
2. **Round 2's quiet-machine timing table was measured one commit before the commit it names, and
   this round replaces it rather than carrying it.** The table records `measured at
   50c1b1b5e8c3b6750bb73129df1a7e967b086e11` and its 47 rows sum to **1,940** tests, while the tree
   at that commit has **1,961**. `git diff --name-only 50c1b1b..d282efa` returns two `docs/` paths
   and no source or test file, so the count cannot have moved between them; the 21-test gap is
   therefore inside the table. It localizes exactly: `tests.test_gate_depth` recorded 12 where the
   tree has 19, and `tests.test_review_cycle_phase_contract` recorded 158 where the tree has 172 —
   `+7` and `+14`, summing to the full 21. Counting `    def test_` at `50c1b1b~1` returns 12 and 158
   for those two modules, and at `50c1b1b` returns 19 and 172. The table was taken at `50c1b1b~1`.
   That is not an incidental slip: `50c1b1b` is the commit `feat: replay a planned admission
   sequence, and admit no gate below full [IMPL-6, IMPL-1]`, which added 126 lines to
   `tests/test_gate_depth.py` and 462 to `tests/test_review_cycle_phase_contract.py` — so the timing
   evidence for `IMPL-1` was measured on a tree that did not yet contain `IMPL-1`'s own tests. This
   round re-measures the whole table at `61576b4`.
3. **This round claims no probe arm of its own, and says so in the table rather than in prose.**
   The card's recall table is carried with its arms attributed by exact path to round 2, which
   executed and restored them. Re-executing six arms at roughly eight minutes each would have
   re-measured what a committed artifact already records, while the verdict those arms feed — the
   memberships, the per-selection counts and the gate-point call sites — is cheap to re-derive and
   *was* re-derived here. `## Probe results` is empty and no prose contradicts it.
4. **No managed mutation probe was allocated.** Both repaired bullets are report content measured
   read-only. The macOS-only managed-probe route was therefore not entered at all, rather than
   entered and refused.
5. **The `Cost vector` prompt/context figure is a floor, not an equality.** It was obtained by
   transcribing the launch task prompt to a scratch file and running `wc -c`; the transcription
   normalized em dashes to hyphens, each of which loses two bytes. The direction of the error is
   stated with the number rather than left for a reader to discover.
6. **The launch call's `effort` coordinate is named as unread, not asserted.** It is recorded by the
   orchestrator's launch record and is not observable from inside this agent. Writing a plausible
   value would be exactly the "recorded cell nobody re-ran" defect three cards of this guide exist
   to close.

7. **The staged-report gate rerun both cards' DoD requires is owed and was deliberately not run
   here, because this round is forbidden to stage.** `IMPL-1`'s DoD bullet 9 and `IMPL-3`'s DoD
   bullet 9 both require this report to be `git add`-ed and the Markdown gate reader modules re-run
   once staged, on the standing rule that those readers consume `git ls-files` and an unstaged
   report is invisible to a content-level gate. This agent's instructions forbid staging,
   committing or otherwise writing the index, so the requirement is **transferred, not discharged**:
   whoever stages and commits this report must run it before committing. Measured here instead:
   `git ls-files` returns 0 rows for this path and `git status --porcelain` shows it as `??`, so the
   readers demonstrably did not see it. What *was* run, and is recorded rather than assumed, is
   (a) the four binding content predicates evaluated directly against this file's text —
   `implementation_report_source_errors` `[]`, `cost_vector_defect` `None`,
   `source_integrity_narrates` `False`, `claims_probe_evidence` `False` — and (b) the six
   collectable gate reader modules run whole, `Ran 781 tests … OK`, confirming this round reddens
   none of them. `tests/contract_support.py` is the seventh name `grep -l tracked_markdown_records
   tests/*.py` returns and is excluded because `unittest discover` cannot collect it.

## Failed / skipped cards

None. Both attempted cards were implemented.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md docs/impl-guides/stranded-work-recovery-impl-report-20260902-2010.md`
  using this exact implementation-report path; never discover or substitute it.
- Re-measure both cards cumulatively. The five cards `…-verify-report-20260902-1555.md` recorded
  `verified` are not re-attempted here and should record `not checked` rather than a fresh outcome,
  per the abstention rule.
- `## Deviations from plan` item 2 is a defect in a committed artifact's evidence, not in this
  tree's behaviour. It is recorded, localized and replaced here; whether it also deserves its own
  finding is an operator decision this report does not make.
- The unexplained managed-probe batch shortfall round 2 recorded (`specs_planned: 4,
  specs_started: 1`, no fail-stop) was not re-encountered, because this round ran no probe. It
  remains open as round 2 left it.

## Handoff
- Source: `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md`
- Scope: `docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md#{IMPL-1,IMPL-3}`
- State: `implemented`
- Evidence: `61576b4287aeff9f4acd4261eba5cc7ca5da3ebf`; `python3 tools/concurrent_test_run.py` → `Ran 1971 tests in 153.2s across 47 modules (2 failed)`, the two failures being the pre-existing `tests.test_skill_behaviour` (10) and `tests.test_dependency_contract` (1); the finding observable re-run to `1971`; the post-rule guide census 44 in scope / 23 defect-carrying / 23 of 23 baseline keys / 0 stale / 314 live defects; depth memberships `18 30 47 36 18 True` with both gate points naming `--depth full`; `python3 references/finding_guard.py check --root . --base HEAD` exit 0
- Next: `/impl-verify docs/impl-guides/stranded-work-recovery-impl-guide-20260902-0939.md docs/impl-guides/stranded-work-recovery-impl-report-20260902-2010.md`
