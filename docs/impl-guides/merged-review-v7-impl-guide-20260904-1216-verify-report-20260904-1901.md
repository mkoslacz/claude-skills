*plumbrule v12.0.1*

# Implementation Verification Report

**Delivery round:** `none` — re-measured, not copied: `grep -n -i 'goal doc' docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md` returns nothing, so this guide declares no Goal package
**Source:** `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md`, `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-impl-report-20260904-1750.md`, `none`

## Verification moment
- **Date:** 2026-09-04 19:01:00
- **Branch:** worktree-wf_6994720b-b01-1
- **Commit:** `0ff5b5db48b754a31b93b61346ead3f5a61e30be` — report: six of the merged-review-v6 verification findings [IMPL-1..IMPL-6]
- **Impl guide:** docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md
- **Implementation report:** docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-impl-report-20260904-1750.md
- **Source guide:** `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md`
- **Source report:** `docs/audits/merged-review-v7.md`, and through it `docs/audits/operator-findings-20260904-0840-continuous-mode.md`, `docs/audits/operator-findings-20260904-0932-tier-enforced-at-the-wave.md`, `docs/audits/operator-findings-20260904-1133-retrospective-blind-spots.md`
- **Goal doc:** `none`
- **First guide:** `none`
- **Parent cycle:** `none`
- **Severity floor:** `medium` — the guide header's own `**Severity filter:** medium`
- **Start profile:** `default` — the guide header's own `**Start profile:** default`
- **Invocation mode:** initial/full verification of the named implementation report
- **Verification feedback:** `none — first verification of this guide`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-impl-report-20260904-1750.md` — the report under test, and the only implementation report of this guide
- **Attempted card subset:** `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`, `#IMPL-5`, `#IMPL-6`, `#IMPL-7` — 7 refs, matching the implementation report's `## Card results` row for row
- **Worker terminal receipts:** `blocked — the implementation report records none, and I re-measured the absence rather than accepting the claim.` `python3 -c "…wave_gate_record_defects(report, 4, published_wave_gate_field(start_impl_text))"` over the report under test returns **4** refusals, one per guide execution wave, each `the round record carries no wave gate exit status`. `grep -c 'Wave gate exit status'` on that report reads **0**. Carried as `IV-04` below.
- **Ownership result:** not re-derivable by me. This verification allocated no worker and integrated nothing; the round's own per-worker ownership equality is `unavailable` in the report under test for the reason its `Worker terminal receipts` cell names, and I confirmed the same absence independently rather than re-deriving an equality no artifact records. What I could check I did: `git diff --name-only 804ad0c..HEAD` shows the eight commits after the result commit touch none of this round's delivered mechanism files — `tools/tier_honouring.py`, `references/continuous-mode.md`, `add-to-cycle/SKILL.md`, `tools/concurrent_test_run.py`, `references/tests-review-areas.md` and `session-learnings/SKILL.md` are all unchanged since `804ad0c`, so every reading below measures this round's own bytes.
- **Wave gate exit status:** `wave 1: blocked — no wave gate was run by this verification; wave 2: blocked — same; wave 3: blocked — same; wave 4: blocked — same.` This report verifies a completed round and launched no guide execution wave of its own, so no wave gate of mine exists to record. The round's own four absent entries are the subject of `IV-04`, not of this cell.
- **Installation:** `SKIP_CLAUDE=1 SKIP_CODEX=1 ./install.sh` exit **0**, output `Done. 0 link(s) across 0 agent(s).`, with `grep -c 'broken'` on that output reading **0**. Both flags set so nothing outside the repository was written. `ls -d */SKILL.md | wc -l` reads **31** and `add-to-cycle/references` resolves as a symlink to `../references`. Per-machine state, recorded rather than re-derivable elsewhere.
- **Result commit:** `804ad0cd39320b41ff3576ad0b21bfde5f651fba`, proved with `git cat-file -e 804ad0cd39320b41ff3576ad0b21bfde5f651fba^{commit}` (exit 0) and `git merge-base --is-ancestor 804ad0c HEAD` (exit 0), so the delivered tree is reachable from and contained in this verification's own base.
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code sub-agent, launched by the orchestrating session with an explicit model selector. Workspace mode: **isolated workspace** — one detached git worktree at `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_6994720b-b01-1`, fast-forwarded to the admitted base and never advanced. Six sibling verifications ran concurrently at the same base in their own worktrees. Every mutation sample below was an in-worktree apply/run/restore through a bounded harness whose restore runs in `finally`; no managed probe worktree was allocated.
- **Reasoning tier applied:** verifier model `claude-opus-5` and effort `xhigh`, both **read** from this sub-agent's own native launch record through `read_launch_coordinates('claude', <this agent's JSONL>)`, which returns `{'accepted_model': 'claude-opus-5', 'accepted_effort': 'xhigh', 'no_history_run_id': 'a861303e2ea37af0c', 'issued_at': '2026-09-04T16:45:01.516Z'}`. Neither half is assumed and neither is off-scale. Start profile `default`. The final implementing rung the report under test records is tier `high` at `claude-opus-5`/`xhigh` for `IMPL-1`, `IMPL-3` and `IMPL-4`, so this verifier's rung equals the strongest implementing rung on both halves and is never `economy`.
- **Agent bases:** this verification ran as a single agent from one base, `0ff5b5db48b754a31b93b61346ead3f5a61e30be`, re-read with `git rev-parse HEAD` after every mutation batch and unmoved throughout. The round's own four agent bases named in the report under test — `698cf61`, `707cd52`, `94310f2`, `4413076` — each resolve under `git cat-file -e`, re-checked here for `4413076`, which the `context-budget.json` provenance also names.
- **Routing receipt:** task class `independent verification`; route `final` per `references/runtime-execution.md` `## Task-class routing policy`; authority — a freshly launched sub-agent with an explicit model selector; capability floor met (macOS, Python 3.14.5, `markdown_it` and `coverage` resolving from the ambient `PYTHONPATH`). Expected base `0ff5b5db48b754a31b93b61346ead3f5a61e30be`; started HEAD after the mandated fast-forward `0ff5b5db48b754a31b93b61346ead3f5a61e30be`, unmoved. Workspace: isolated detached worktree. Execution owner and verdict owner are both this verifier; no worker's own green run is admitted as a verdict here. Open set at this base **160 / 978** (`python3 references/finding_guard.py check --root . --base HEAD`, exit 0). Sources/assertions/seeded defects: 6 exact source refs across 7 cards; 19 mutations applied to live tracked files and restored; 0 defects left in the tree. No fallback and no escalation were taken.
- **Cost vector:** tokens — `unavailable`; this runtime reports no per-agent token total to a sub-agent. Money — `unavailable`, same reason. Wall clock — 18:45 to 19:01 local, about 16 minutes, dominated by three `tests.test_runtime_execution_contract` runs at 25.9 s, 47.4 s and 33.5 s and by `tests.test_skill_behaviour` at 36.9 s. Coordination — none; this verifier launched no sub-agent and ran alone in its own worktree while six siblings ran in theirs. Local counts: 9 test modules re-run directly, 19 mutations applied and restored, 7 recorded readings re-run verbatim, 6 live invocations of `tools/tier_honouring.py`, 4 live invocations of `tools/concurrent_test_run.py`. Prompt/context bytes read by this session from the repository: guide 69,401 B, implementation report 31,422 B, for 100,823 B of artifact text (`wc -c` on the exact paths).
- **Baseline tests:** the guide's recorded baseline `Ran 2506 tests in 333.4s across 51 modules (2 failed)` at `8528e24c9442c741b95e441cfbc0e20930bab222` is 16 commits behind the guide's own base and the guide itself says it is not a claim about it. This verification does not re-admit it: a verification's before-side is the report under test's own `Final tests` figure, and that figure's measurement commit `804ad0cd39320b41ff3576ad0b21bfde5f651fba` is an ancestor of this base, checked with `git merge-base --is-ancestor`.
- **Final tests:** `Ran 2728 tests in 384.2s across 55 modules (2 failed)` — `python3 tools/concurrent_test_run.py`, measured at `967cded`, which `git cat-file -e` resolves and `git merge-base --is-ancestor 967cded HEAD` proves is an ancestor of this verification's base. The five commits between it and this base are report commits only (`git diff --name-only 967cded..HEAD` touches `docs/impl-guides/` and three context documents, no test module and no `tools/` or `references/` code). This verification deliberately did not re-run the whole tree a second time: the once-per-artifact gate bound makes the orchestrator's integrated run the verdict of record on an unchanged tree, and six sibling verifications were running concurrently on this host, where one unchanged module has spanned 292.3, 158.8, 101.5 and 111.5 seconds. Instead I re-ran, module by module, all eight modules any card of this guide touches, each green at this base: `tests.test_tier_honouring` 55 OK, `tests.test_runtime_execution_contract` 211 OK, `tests.test_continuous_mode_contract` 34 OK, `tests.test_add_to_cycle_contract` 10 OK, `tests.test_concurrent_test_run` 25 OK, `tests.test_tests_review_contract` 71 OK, `tests.test_session_learnings_invocation_contract` 28 OK, `tests.test_skill_behaviour` 261 OK, plus `tests.test_worker_terminal_record` 32 OK. The two failing modules in the whole-tree figure are `tests.test_report_content_contract` and `tests.test_gate_reader_scope_contract`, both operator-reserved, both red over defects of immutable committed artifacts, and neither widened, baselined or touched here.
- **Branch coverage (changed files):** `unavailable` as a percentage. Deriving the five published floors needs a second full combined coverage run over the whole tree, which the once-per-artifact gate bound forbids on an unchanged tree and which the report under test already recorded as exit 0 on all five at the result commit. No floor was lowered, widened or re-recorded by this verification, and none of my mutations survived into the tree, so the delivered coverage surface is byte-identical to the one those floors were read from.
- **Mutation score (changed files):** `N/A` as a tool score — this repository configures no mutation-testing tool. In its place this verification applied **19** mutations to live tracked files: 16 through a harness that refuses a no-op, asserts the file actually changed on disk before running anything, bounds the child at 240 s and restores in `finally` with a sha256 proof on both sides, plus 3 whole-file deletions run inline with the same digest proof. **18 of 19** turned at least one named test red. **1 of 19** turned nothing red at all and is reported as `IV-03` rather than counted as a pass. Two of the eighteen — the two whole-deliverable deletions behind `IV-01` and `IV-02` — turned their real contract modules red while leaving their cards' **recorded observables** at an identical passing value, which is the blindness those two findings measure. Every one of the 19 restored byte-identically, and `git status --porcelain` was empty at the end of every batch.
- **Managed-probe capacity evidence:** `not applicable` — this verification allocated no managed workspace. Its falsifiability evidence is in-worktree apply/run/restore in a worktree that is itself isolated from the primary checkout and from the six concurrent siblings, which is why a managed child added nothing here. `python3 references/scratch_workspace.py audit` was still run, below.
- **Managed-probe owner closeout:** `not applicable` — no owner allocated, so no closeout is owed.
- **Source-integrity evidence:** before — `git rev-parse HEAD` `ad535d725f7b1cf7d554490ba93410717676c511`, then the mandated `git merge --ff-only 0ff5b5db48b754a31b93b61346ead3f5a61e30be` landing at `0ff5b5db48b754a31b93b61346ead3f5a61e30be`; `git status --porcelain` empty; index empty. During — the only working-tree changes were the 14 bounded mutations, each restored inside its own harness call; every scratch file this verification wrote lives outside the repository, under the session scratchpad, so no untracked path ever existed inside the worktree and the staged-role dispatcher's whole-plan refusal was never at risk. After — `git rev-parse HEAD` unchanged at `0ff5b5db48b754a31b93b61346ead3f5a61e30be`, `git status --porcelain` empty except this report, tracked bytes 30,279,188, no Git configuration, ref, hook or administration state modified, no `git worktree prune`, no object store touched, no push, and nothing outside the repository written.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo <this worktree> --assert-clean --json` → exit **0**, `{"allocated_bytes": 0, "logical_bytes": 0, "managed_path_count": 0, "managed_registered_count": 0, "duplicate_owners": [], "private_object_stores": [], "registry_path_divergence": [], "rows": [], "violations": []}`.
- **Total cards:** 7 walked | ✅ 7 verified | ⚠️ 0 partial | ❌ 0 failed | ⏭️ 0 not checked — agreeing row for row with `## Card verification` below.
- **Cards merged (shared root cause):** none. `IMPL-6` and `IMPL-7` share one implementation commit because the guide's own execution plan packed them into one agent; they keep separate identities and separate verdicts here, and each was re-measured against its own Definition of Done.
- **Protected admission:** `resolved_model=claude-opus-5`, `resolved_effort=xhigh`, `expected_base=0ff5b5db48b754a31b93b61346ead3f5a61e30be`, `no_history_run_id=a861303e2ea37af0c`, `execution_owner=execution:a861303e2ea37af0c`, `verdict_owner=verdict:a861303e2ea37af0c` — produced by `python3 tools/protected_runtime_record.py --runtime claude --native <this agent's JSONL> --state <state.json>` and accepted by `python3 tools/protected_runtime_record.py --validate <produced.json>`, which printed the literal `valid` (exit 0) **before** this section was written. The native record is this sub-agent's own, identified structurally rather than assumed: its sibling `.meta.json` names `worktreePath` `/Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_6994720b-b01-1`, which is this session's own working directory, and no other record in that workflow directory names it. Canonical bytes below.

## Protected independent admission

```json
{"admission_started_at":"2026-09-04T16:45:01.516Z","admitted_writer_rows":[{"final_head":"0ff5b5db48b754a31b93b61346ead3f5a61e30be","joined_at":"2026-09-04T16:44:59.211Z","owner":"a861303e2ea37af0c","terminal_state":"blocked","workspace_closeout":"clean"}],"direct_launch_receipt":{"accepted_effort":"xhigh","accepted_model":"claude-opus-5","admitted_writer_owners":["a861303e2ea37af0c"],"execution_owner":"execution:a861303e2ea37af0c","expected_base":"0ff5b5db48b754a31b93b61346ead3f5a61e30be","issued_at":"2026-09-04T16:45:01.516Z","no_history_run_id":"a861303e2ea37af0c","verdict_owner":"verdict:a861303e2ea37af0c"},"schema":"direct-protected-admission-v1","verifier_resolved_effort":"xhigh","verifier_resolved_model":"claude-opus-5"}
```

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 7 |
| ✅ Verified | 7 (100%) |
| ⚠️ Partial | 0 (0%) |
| ❌ Not implemented | 0 (0%) |
| 🔀 Differently than plan | 2 |
| 🗑️ No longer needed | 0 |
| Total DoD points | 41 |
| DoD points met | 41 (100%) |
| Tests required | 7 |
| Tests existing | 7 (100%) |
| Tests passing | 9 / 9 modules re-run directly |
| Falsifiability samples recorded | 19 mutations across 7 cards, 18 turning a named test red |
| Branch coverage (changed files) | `unavailable` — see the Summary cell; no floor moved |
| Mutation score (changed files) | N/A — no mutation tool configured; 19 in-worktree mutations, 18 red, 1 reported as unguarded |
| New findings (holistic audit) | 4 |

## Completion score: 100%

Every card's Definition of Done was re-measured against the tree at this base and every measurable
bullet holds. The four findings below are defects of **findings and cards**, not of the
implementations: two recorded observables cannot see their own deliverables, one delivered sentence
is unguarded, and this round recorded no wave gate exit status for any of its four waves. None of
them downgrades a card, so no card outcome is contradicted and no `IV` row names a downgrade.

## Card verification

| Card | My verdict | Report's claim | Basis |
|---|---|---|---|
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-1` | verified | implemented (report's claim) | Built my own fixture from scratch and ran the shipped tool on it: mismatch shape exit 1 naming all three agents, agreement shape exit 0, cardless agent `unassigned`, declaration-after-launch refused, missing declaration `no declared resolution` exit 2. Smuggled matrix turns 4 tests red. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-2` | verified | implemented (report's claim) | `## Step 2` carries all three clauses; `start-impl` step 6 names the tier gate as its own command with its own exit status; deleting the stop clause and chaining the command each turn the named test red; `ContextCostTests` 43 OK and a staled delivery maximum turns it red. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-3` | verified | implemented (report's claim) | 14 requirements each independently citable — removing `R7` names `requirement='R7'`; the end state names all three stages and the two-stage rewrite turns 2 named tests red; all five operator gates carry a decision and a reason, and stripping one turns 2 named tests red. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-4` | verified | implemented (report's claim) | Reading returns `{'skills_total': 31, 'add_to_cycle_exists': True}`; `install.sh` exit 0 with no broken-references output; three outcomes each with a readable condition, and stripping one turns 3 named tests red; `measured_at_commit` resolves under `git cat-file -e`. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-5` | verified | implemented (report's claim) | Ran the shipped runner four times over a synthetic root: one JSON Lines record per module carrying `seconds` beside five contention fields, a second run appends 2 → 4, an unwritable path warns naming it and returns the same exit status as logging off, `--durations` absent, and a planted real reader turns the read-back guard red. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-6` | verified | implemented (report's claim) | The per-test-economics subject names the default path and the flag and reads duration beside the contention indicator; stripping the path or the absent-record fallback turns 2 named tests red each; `session-learnings`' anti-re-measure clause turns 2 named tests red when inverted. One narrower sentence in that same section is unguarded — `IV-03`. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-7` | verified | implemented (report's claim) | Three classes, residue arm, reach statement and own-round classification all present; removing the residue arm, claiming full reach, deleting the `No census` paragraph and removing the own-round sentence each turn a named test red, three of the four naming the missing element in the message. |

## Verification chain

- Report under test: `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-impl-report-20260904-1750.md`
- Previous verification-chain head: `none`
- New head: `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md`
- Attempted set: `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-1 … #IMPL-7` — 7 refs
- Re-measured set: all 7 guide cards; this is the first pass, so the attempted set is the walked set and no card abstains
- Cumulative verified set: 7 of the guide's 7 cards

---

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No managed probe worktree was allocated by this verification, so this table is deliberately empty
rather than absent. Every falsifiability sample is an in-worktree apply/run/restore recorded in
`## Falsifiability samples` below, each with its own sha256 restore proof.

## Falsifiability samples

| Card | `A` | Sampled | Mutation (old → new) | Reddened (set difference) | Restored |
|------|-----|---------|----------------------|---------------------------|----------|
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-1` | 141 | 2 of S=55 — `M01`, `M02` | `tools/tier_honouring.py` deleted whole; and `_SMUGGLED_MATRIX = {"high": ("claude-opus-5", "xhigh")}` added beside `TIER_WORDS` | deletion: the recorded reading is **unmoved** at `files_checking_assigned_tier_against_launch: 1` while `tests.test_tier_honouring` collapses to an import error (`IV-02`); matrix: `test_no_tier_word_is_a_key_of_any_mapping_in_the_module`, `test_the_module_names_no_vendor_model_string`, `test_the_module_names_no_effort_value`, `test_the_module_names_no_runtime_the_registry_enumerates` | byte-identical |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-2` | 15 | 3 of S=211 — `M03`, `M04`, `M05` | `references/runtime-execution.md` `a difference **stops the wave**, naming the agent, its assigned tier, and both resolved coordinates.` → `a difference is noted.`; `start-impl/SKILL.md` step 6's own-command sentence → a chained `&&` form; `context-budget.json` delivery `measured_max_bytes` `172876` → `100252` | `test_step_two_states_the_record_compare_stop_tier_enforcement_clauses`, `test_recovery_block_proceed_anchor_rejects_the_wrong_iv23_occurrence`; `test_step_six_names_the_tier_gate_separately_with_its_own_exit_status`; `test_the_recorded_family_maximum_matches_a_live_remeasure`, `test_delivery_remeasurement_delta_matches_structured_component_arithmetic`, `test_the_flow_speed_receipt_is_the_fixture_receipt_for_every_family`, `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic`, `test_a_receipt_does_not_pin_its_family_ceiling` | byte-identical |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-3` | 49 | 4 of S=34 — `M06`, `M07`, `M08`, `M09` | `references/continuous-mode.md` deleted whole; the `R7` block removed; `all three stages — impl, then impl-verify, then outcome-review` → `both stages — impl, then impl-verify`; the `non-converging subject` gate's decision and reason cells emptied | deletion: the recorded reading is **unmoved** at `{'continuous_mode': 5, 'decision_register': 2, 'control_terminators_present': True}` while the contract module goes 34 OK → 1 failure and 27 errors (`IV-01`); `test_removing_any_one_requirement_names_that_requirement` with `requirement='R7'` plus `test_hollowing_a_clause_out_names_it_rather_than_counting`; `test_dropping_outcome_review_from_the_defining_clause_alone_reddens`, `test_the_end_state_names_all_three_stages_and_refuses_zero`; `test_every_gate_carries_a_decision_and_a_reason`, `test_exactly_one_gate_stops_and_the_rest_defer` | byte-identical |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-4` | 16 | 1 of S=10 — `M10` | `add-to-cycle/SKILL.md` `**Condition:** \`git diff --cached --name-only\` prints at least one path.` → `Use judgement about whether the tree looks safe.` | `test_a_dropped_section_condition_reddens_under_its_outcome` with `outcome='refuse'`, `test_the_shipped_skill_states_a_condition_for_every_outcome`, `test_each_condition_is_readable_rather_than_a_judgement` | byte-identical |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-5` | 10 | 1 of S=25 — `M11` | a real `with open("gate-timings.jsonl") as handle:` planted in the tracked module `tools/tier_honouring.py` | `test_nothing_in_the_repository_reads_the_timing_log_back` | byte-identical |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-6` | 18 (shared commit with `#IMPL-7`) | 4 of S=99 — `M12`, `M13`, `M14`, `M15` | `references/tests-review-areas.md` default log path stripped; its absent-record fallback stripped; `session-learnings/SKILL.md` opening directive inverted; its closing `never re-run a command` clause inverted | `test_removing_the_persisted_record_guidance_is_caught` with `output="record's exact default path"` and with `output='no named fallback for an absent persisted record'`, `test_the_per_test_economics_subject_is_complete`; the opening-directive inversion turned **nothing** red (`IV-03`); `test_removing_any_one_clause_is_caught_by_name` with `output='refuses to re-run a command'`, `test_the_gate_duplication_timing_section_is_complete` | byte-identical |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-7` | 18 (shared commit with `#IMPL-6`) | 4 of S=28 — `M16`, `M17`, `M18`, `M19` | `session-learnings/SKILL.md` residue arm removed whole; reach statement → a full-coverage claim; the `No census` paragraph removed whole; the own-round classification sentence removed | `test_removing_any_one_of_the_five_is_caught_by_name` with `output='residue arm for an unmatched failure'` and with `output='cannot reach, and why'`, `test_the_classification_section_is_complete`; `test_no_census_over_stated_rules`; `test_the_lens_records_which_class_the_sessions_own_fixes_belong_to` | byte-identical |

`A` is the count of `self.assert*` lines the card's own integrated commit **added**, measured with
`git show <commit> --unified=0 -- '*.py' | grep -c '^+.*self\.assert'`. `S` is the number of test
methods in the card's declared test module at this base, counted with `grep -c '    def test_'`.
`Sampled` is how many of this verification's own mutations landed on that card, by label; every
label resolves in `## Sample-by-sample detail` below. `Restored` is the sha256 comparison this
verification took on both sides of each mutation.

**A stated shortfall, not a silence.** `A` is a diff count over each card's integrated commit and
therefore attributes every added assertion in that commit to that commit's cards; `#IMPL-6` and
`#IMPL-7` share one commit by the guide's own packing, so their 18 is a joint figure and is written
as one rather than split by guesswork. `S` counts test methods, not assertions, so `Sampled` is a
fraction of methods and never claims assertion-level coverage. No managed probe worktree was
allocated, so no `Probe` label appears in either column.

## Sample-by-sample detail

Nineteen mutations, applied to live tracked files at this base. Sixteen ran through a harness that
refuses a no-op, asserts the on-disk digest actually moved before running any command, bounds the
child at 240 s, and restores in `finally` with sha256 compared on both sides; three are inline —
two whole-file deletions and one appended declaration — each with its own `shasum -a 256` taken
before and after and compared. All nineteen restored byte-identically; `git status --porcelain` was
empty after every batch and `git rev-parse HEAD` never moved from
`0ff5b5db48b754a31b93b61346ead3f5a61e30be`.

| # | Card | Target | Change | Result |
|---|---|---|---|---|
| M01 | `#IMPL-1` | `tools/tier_honouring.py` | file deleted whole (996 lines) | **nothing turned red in the recorded reading** — the reading still prints `files_checking_assigned_tier_against_launch: 1`; `tests.test_tier_honouring` collapses to an import error. `IV-02`. |
| M02 | `#IMPL-1` | `tools/tier_honouring.py` | `_SMUGGLED_MATRIX = {"high": ("claude-opus-5", "xhigh")}` added beside `TIER_WORDS` | 4 turned red by name, including `test_no_tier_word_is_a_key_of_any_mapping_in_the_module` |
| M03 | `#IMPL-2` | `references/runtime-execution.md` | the `stops the wave` clause replaced by `a difference is noted.` | 2 turned red, `test_step_two_states_the_record_compare_stop_tier_enforcement_clauses` by name |
| M04 | `#IMPL-2` | `start-impl/SKILL.md` | step 6's tier command chained onto the wave gate with `&&` | 1 turned red, `test_step_six_names_the_tier_gate_separately_with_its_own_exit_status` |
| M05 | `#IMPL-2` | `tests/fixtures/skill-behaviour/context-budget.json` | delivery `measured_max_bytes` 172876 → 100252 | 8 turned red, `test_the_recorded_family_maximum_matches_a_live_remeasure (family='delivery')` by name |
| M06 | `#IMPL-3` | `references/continuous-mode.md` | file deleted whole (18,235 B) | **nothing turned red in the recorded reading** — identical passing value; `tests.test_continuous_mode_contract` goes 34 OK → 1 failure + 27 errors. `IV-01`. |
| M07 | `#IMPL-3` | `references/continuous-mode.md` | the whole `R7` block removed (350 B) | 17 turned red, the hollowing test naming `requirement='R7'` with its exact missing needles |
| M08 | `#IMPL-3` | `references/continuous-mode.md` | end state reworded to name only `impl` and `impl-verify` | 2 turned red, `test_dropping_outcome_review_from_the_defining_clause_alone_reddens` by name |
| M09 | `#IMPL-3` | `references/continuous-mode.md` | the `non-converging subject` gate's decision and reason cells emptied | 2 turned red, `test_every_gate_carries_a_decision_and_a_reason` and `test_exactly_one_gate_stops_and_the_rest_defer` |
| M10 | `#IMPL-4` | `add-to-cycle/SKILL.md` | the `refuse` outcome's `**Condition:**` line replaced by a judgement sentence | 3 turned red, one naming `outcome='refuse'` |
| M11 | `#IMPL-5` | `tools/tier_honouring.py` | a real `open("gate-timings.jsonl")` planted in a tracked module | 1 turned red, `test_nothing_in_the_repository_reads_the_timing_log_back` |
| M12 | `#IMPL-6` | `references/tests-review-areas.md` | the persisted record's default path stripped | 2 turned red, one naming `output="record's exact default path"` |
| M13 | `#IMPL-6` | `references/tests-review-areas.md` | the absent-record fallback stripped | 2 turned red, one naming `output='no named fallback for an absent persisted record'` |
| M14 | `#IMPL-6` | `session-learnings/SKILL.md` | the opening directive inverted to `Ask an agent to measure how long each gate command took` | **nothing turned red** — 28 OK. `IV-03`. |
| M15 | `#IMPL-6` | `session-learnings/SKILL.md` | the closing `never re-run a command` clause inverted | 2 turned red, one naming `output='refuses to re-run a command'` |
| M16 | `#IMPL-7` | `session-learnings/SKILL.md` | the residue arm removed whole | 2 turned red, one naming `output='residue arm for an unmatched failure'` |
| M17 | `#IMPL-7` | `session-learnings/SKILL.md` | the reach statement replaced by a full-coverage claim | 2 turned red, one naming `output='cannot reach, and why'` |
| M18 | `#IMPL-7` | `session-learnings/SKILL.md` | the `No census` paragraph removed whole | 1 turned red, `test_no_census_over_stated_rules` |
| M19 | `#IMPL-7` | `session-learnings/SKILL.md` | the own-round classification sentence removed | 1 turned red, `test_the_lens_records_which_class_the_sessions_own_fixes_belong_to` |


## Findings (sorted by severity)

| ID | Type | Severity | Source | Location | Problem | Recommendation |
|---|---|---|---|---|---|---|
| IV-01 | Inadmissible observable | ⚠️ med. | IMPL-3 | `docs/audits/operator-findings-20260904-0840-continuous-mode.md#OP-02`, `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-3` | That finding's `Read how` opens only `review-cycle/SKILL.md`, while the card's deliverable is `references/continuous-mode.md`. Re-measured by me at this base, not taken from the report: I deleted the entire 18,235 B contract file and re-ran the recorded reading verbatim — it returned the **identical passing value** `{'continuous_mode': 5, 'decision_register': 2, 'control_terminators_present': True}`. On that same tree `python3 -m unittest tests.test_continuous_mode_contract` went from 34 tests OK to 1 failure and 27 errors. The observable therefore cannot distinguish the deliverable existing from it being absent, and an `outcome-review` reading it as a status field would report success over a deleted contract. Restored and sha256-verified: `a8ab67b9…c2c7` on both sides. | The finding and the guide are committed and immutable, so the recipe cannot be edited in place. Re-word the observable wherever it is next owned to read `references/continuous-mode.md` itself — the requirement identifiers `R1`–`R14` are the structural anchor — and record `tests/test_continuous_mode_contract.py`, not the substring count, as this card's evidence. For `outcome-review`. |
| IV-02 | Inadmissible observable | ⚠️ med. | IMPL-1 | `docs/audits/operator-findings-20260904-0840-continuous-mode.md#OP-01`, `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-1` | That finding's `Read how` globs `*/SKILL.md`, `references/*.md` and `tests/*.py` and **not** `tools/`, where the card's entire 996-line mechanism lives. Re-measured by me: the emission-to-delivery move of `files_checking_assigned_tier_against_launch` from 0 to 1 is produced **wholly** by `tests/test_tier_honouring.py` — printing the hit list returns exactly that one path and never `tools/tier_honouring.py`. I then deleted the whole mechanism file and re-ran the reading verbatim: it still printed `{'files_checking_assigned_tier_against_launch': 1, 'control_subprocess_docstring_excluded': True}`, while `tests.test_tier_honouring` collapsed to an import error. The observable is structurally incapable of seeing the thing the card built. Restored and sha256-verified: `5bb0872e…a67` on both sides. | Re-word the observable wherever it is next owned to include `tools/*.py` in its glob, and state the mechanism file by exact path so the reading names it rather than inferring it from vocabulary. Record `tests/test_tier_honouring.py` (55 tests) and a live `tools/tier_honouring.py report` invocation as the card's evidence. For `outcome-review`. |
| IV-03 | Green test that cannot be turned red | 💡 low | IMPL-6 | `session-learnings/SKILL.md` `### Gate duplication and the persisted timing record`, `tests/test_session_learnings_invocation_contract.py` | The section's guard reads four elements — the default path, the flag, the phrase `the contention indicator recorded beside it`, and the measured contention spread — plus the closing `never re-run a command to find out how long it already took`. It does **not** read the section's opening directive. Measured: rewriting `Before asking an agent to re-measure how long a gate command took, read the persisted record it may already have written` into its exact opposite, `Ask an agent to measure how long each gate command took`, leaves the module at **28 tests OK**. The delivered document then simultaneously instructs an agent to re-measure and forbids it, and no test notices the contradiction. This does not fail the card's Definition of Done — the operative clause is guarded by name, which mutation M15 confirms — but the section can be made self-contradictory silently. | Add the opening directive to the same clause list the guard already walks, as a fifth needle named the way the other four are, so an inversion turns the existing `test_removing_any_one_clause_is_caught_by_name` red with its own output string. One line in the reader; no document change is owed. |
| IV-04 | Process gap | ⚠️ med. | holistic | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-impl-report-20260904-1750.md`, `tools/worker_terminal_record.py` | This round recorded **no** wave gate exit status for any of its four guide execution waves, and it is the second consecutive round to do so. Measured by me rather than read from the report's own admission: `grep -c 'Wave gate exit status'` on the report returns **0**, and running the shipped reader — `wave_gate_record_defects(report, 4, published_wave_gate_field(start_impl_text))` — returns **4** refusals, one per wave, each `the round record carries no wave gate exit status`. `CLAUDE.md` states that a wave with no entry is *missing* exactly as a missing worker record is, and that `wave {N}: blocked — {exact reason}` is the only legal absence; the report's `Worker terminal receipts` cell carries a blocked reason but that cell is not the per-wave field, which is absent entirely. The reader that would catch this exists and shipped in the v6 round; nothing sweeps committed implementation reports with it, so `tests.test_worker_terminal_record` is green (32 OK) while this round's report carries four refusals. | Wire `wave_gate_record_defects` into the corpus sweep beside the other committed-report readers, with the per-report ceiling pattern this repository already uses for immutable artifacts (`tests/fixtures/runtime-execution/guide-plan-defect-baseline.json` is the shape), recording this round's four absences as its ceiling since the report is immutable. Separately, make the wave gate's invocation a step `/start-impl` cannot pass silently, so the third consecutive round cannot repeat it. |

Two of the four findings — `IV-01` and `IV-02` — were named to me by the orchestrating session as
having been observed during implementation. I re-measured both from scratch at this base rather
than transcribing them, and both reproduce exactly, with the deletion proof and sha256 restore
recorded above. `IV-03` and `IV-04` are my own, found while walking `IMPL-6` and while checking the
report's `Worker terminal receipts` claim against the shipped reader instead of accepting it.

## Per-card verification

### IMPL-1 — A matrix-free comparison of the tier a plan assigned against the tier an agent was launched at

**Status:** Verified. Every Definition-of-Done bullet was re-measured against a fixture I built from
scratch, not against the card's own tests.

**DoD checklist:**
- ✅ `report --guide <exact guide> --records <exact dir>` prints one row per launched agent carrying
  the assigned tier, the resolved model and the resolved effort, and exits 0 when every row agrees.
  Measured on my own fixture: three agents at `economy`/`standard`/`high` with three distinct
  `(model, effort)` pairs print three `agree` rows and the tool exits **0**.
- ✅ Reconstructed from the overnight round's shape — three distinct tiers, one identical
  `(claude-opus-5, xhigh)` pair on every record — the tool exits **1** and prints one mismatch row
  per agent plus three pairwise collapse lines naming both agents, both tiers and the shared
  coordinates, and the summary `the plan names 3 distinct tiers across these agents and their launch
  records carry 1 distinct model/effort pair`.
- ✅ A launch record with no plan entry is printed as `unassigned` — neither agreement nor mismatch,
  and present in the output. My fixture's fourth record appears in every run above.
- ✅ The module names no vendor model string and no effort value: `MatrixFreedomTests` carries four
  assertions, and planting `_SMUGGLED_MATRIX = {"high": ("claude-opus-5", "xhigh")}` turns all four
  red, including the AST check that no tier word is a mapping key.
- ✅ `tests.test_tier_honouring` 55 tests OK; `ruff check`, `ruff format --check` and `mypy` all
  exit 0 at this base.

**Edge cases re-measured:** a declaration timestamped after the launches it describes is `refused`
on every row with exit **2** and the message `declared resolution is not earlier than the launch it
describes` — the "record built from the launch record" class the plan names. A records directory
with no declaration file exits **2** with the literal `no declared resolution: nothing states the
pair each assigned tier was resolved to before launch`, exactly as the card's test scenario asks.

**Notes:** Deviation item 5 of the report under test — the optional top-level `runtime` key — is
visible in the shipped docstring and in the `--runtime` flag, and my fixture exercised both the
declared-runtime and the `--runtime`-supplied paths. The widening is what makes the cardless-agent
bullet reachable at all, and it is stated in the module's own schema comment rather than hidden.

**Architecture:** ✅ `tools/tier_honouring.py` and `tests/test_tier_honouring.py`, both named in the
card's scope; record parsing descends through `tools/protected_runtime_record.py`'s existing adapter
rather than a second `jsonl` reader.

### IMPL-2 — Wave integration refuses a launch that ignores its own plan

**Status:** Verified.

**DoD checklist:**
- ✅ A wave whose recorded resolution and launch records disagree stops and the refusal names the
  agent, the assigned tier and both resolved coordinates — measured live in `IMPL-1` above, and
  stated in `references/runtime-execution.md` `## Step 2`, whose section I extracted structurally
  rather than by substring: the record, compare and stop clauses are all inside it.
- ✅ A wave whose plan and launch agree integrates with no additional output beyond the recorded
  exit status — my agreeing fixture prints the row table and the counts line and nothing else.
- ✅ `python3 tools/skill_payload_budget.py` exits **0** and reports `start-impl` as `ok` at
  36,985 B.
- ✅ `python3 -m unittest tests.test_skill_behaviour.ContextCostTests` — **43 tests OK**, and the
  maxima are live-derived rather than recorded: staling the delivery maximum turns
  `test_the_recorded_family_maximum_matches_a_live_remeasure (family='delivery')` red among eight
  failures.
- ✅ `start-impl/SKILL.md` still contains **0** occurrences of `tests-review-areas.md`.
- ✅ `tests.test_runtime_execution_contract` 211 tests OK; ruff, ruff format and mypy exit 0.

**Edge cases re-measured:** `start-impl` step 6 reads `Then run, as its own command, … record its
own exit status`, immediately after the worker-terminal gate's own `a compound command's status is
not one` sentence. Chaining the two with `&&` turns
`test_step_six_names_the_tier_gate_separately_with_its_own_exit_status` red.

**Notes:** the report's deviation item 6 — widening to `tests/test_skill_behaviour.py` because a
ten-line addition moved a line number an unrelated negative control pins — reproduced as a side
effect of my own M03: deleting the stop clause shifted the same pinned line and turned
`test_recovery_block_proceed_anchor_rejects_the_wrong_iv23_occurrence` red beside the intended test.
That is the guide's own fourth wave relation behaving exactly as documented, and it confirms the
widening was forced rather than opportunistic.

**Architecture:** ✅ `references/runtime-execution.md`, `start-impl/SKILL.md`,
`tests/test_runtime_execution_contract.py` and the context-budget fixture, all in the card's scope.

### IMPL-3 — `review-cycle` gains a written continuous mode carrying the specification's fourteen requirements

**Status:** Verified — on its Definition of Done and its tests, explicitly **not** on its recorded
reading, which `IV-01` shows is blind to the deliverable.

**DoD checklist:**
- ✅ The source reading returns `{'continuous_mode': 5, 'decision_register': 2,
  'control_terminators_present': True}` — non-zero on both, control passing. Recorded for
  completeness; `IV-01` is why it is not the basis of this verdict.
- ✅ All fourteen requirements are separately citable as `### R1` … `### R14`, and the contract test
  names the missing one rather than counting: removing the whole `R7` block produces
  `requirement='R7'` in the message together with its two exact missing needles, among 17 red tests.
- ✅ The end state is stated as the floor met with implementation finished and all three stages
  closed, and the reference says in words that it is not "until nothing is open". The reader is
  structural, not a substring sweep: rewriting the defining clause to name only `impl` and
  `impl-verify` turns `test_dropping_outcome_review_from_the_defining_clause_alone_reddens` and
  `test_the_end_state_names_all_three_stages_and_refuses_zero` red. This is the repair the report's
  deviation item 8 describes, and it holds at this base.
- ✅ All five operator gates carry an explicit deferrable-or-stops decision with a reason: four
  defer, one stops, each with a stated conservative default. Emptying the `non-converging subject`
  row's decision and reason turns `test_every_gate_carries_a_decision_and_a_reason` and
  `test_exactly_one_gate_stops_and_the_rest_defer` red.
- ✅ `mandated_delivery_chain()` returns `['impl-guide', 'start-impl', 'impl-verify',
  'outcome-review']` — the same four skills as at the guide's base.
- ✅ `python3 tools/skill_payload_budget.py` exits 0 and reports `review-cycle` as `ok` at
  34,597 B.
- ✅ `ContextCostTests` 43 OK.
- ✅ `tests.test_continuous_mode_contract` 34 tests OK; ruff, ruff format and mypy exit 0.

**Edge cases re-measured:** the reference composes the four existing terminators and defines no
fifth; `R11` is written as a notification that never waits; `R14/P6` forbids deciding anything from
elapsed time; and the durable-state record list is open rather than closed to three.

**Notes:** the file is 18,235 B at this base against the 17,807 B the report under test recorded at
`804ad0c`; the eight commits between them touch none of this round's files, so the difference is a
measurement of a different kind rather than a change — the report's figure is its agent's own, taken
in its worktree, and nothing here re-writes it.

**Architecture:** ✅ `references/continuous-mode.md` as a conditionally-cited reference with a short
`## Continuous mode` section in `review-cycle/SKILL.md`, exactly the split the card planned.

### IMPL-4 — `add-to-cycle`, a stated rule for putting new scope into a running cycle

**Status:** Verified.

**DoD checklist:**
- ✅ The source reading returns `{'skills_total': 31, 'add_to_cycle_exists': True}`.
- ✅ `SKIP_CLAUDE=1 SKIP_CODEX=1 ./install.sh` exits **0** with no broken-references output, and
  `add-to-cycle/references` resolves as a symlink to `../references`.
- ✅ The skill states exactly three outcomes — `refuse`, `queue`, `admit` — each under its own
  heading with a `**Condition:**` line that is a command or a phase name rather than a judgement.
  Replacing the `refuse` condition with a judgement sentence turns three tests red, one naming
  `outcome='refuse'`.
- ✅ `python3 -m unittest tests.test_skill_behaviour` — **261 tests OK**: family accounting,
  routing-brief measurement and fixture provenance all pass live.
- ✅ The commit named in `measured_at_commit` resolves: `git cat-file -e
  44130760687a8f5e8f74f9cead1db66e99130968^{commit}` exits 0, and the fixture's own note states that
  the count of 31 was measured on that commit's tree plus this card's new skill directory rather
  than at a commit that already contained it.
- ✅ `python3 tools/skill_payload_budget.py` exits 0.
- ✅ `tests.test_add_to_cycle_contract` 10 tests OK; ruff, ruff format and mypy exit 0.

**Edge cases re-measured:** the `refuse` condition is the staged-index read, so a request arriving
while a staged-role gate is mid-flight is refused by a condition anyone can run; `queue` and `admit`
are selected by the index being empty plus the phase, with no fourth outcome anywhere in the file.

**Architecture:** ✅ `add-to-cycle/SKILL.md`, its `references` symlink, the three fixtures and
`CLAUDE.md`, all in the card's scope.

### IMPL-5 — Persist each module's duration beside a contention indicator taken at the same moment

**Status:** Verified, and the only card of this round whose deliverable I exercised end to end as a
running program rather than as text.

**DoD checklist:**
- ✅ The source reading returns `files_recording_a_contention_indicator: 1` with both controls
  passing, the hit being `tools/concurrent_test_run.py`.
- ✅ A run with `--timing-log` writes exactly one JSON Lines record per module executed. Measured
  live against a two-module synthetic root outside the repository: two records, each carrying
  `seconds` plus `load_before`, `load_after`, `cpu_seconds`, `cpu_count` and `inflight_at_start`,
  and each carrying exactly the thirteen fields the card enumerates and nothing else. The
  `inflight_at_start` values were 0 and 1, so the indicator is per-child rather than per-run.
- ✅ The literal `--durations` does not occur in `tools/concurrent_test_run.py` — `grep -c` reads 0,
  and `tests.test_tests_review_contract` stays green at 71 OK.
- ✅ With the log path a directory, the runner exits **0**, identical to the same run with
  `--timing-log ''`, and warns on stderr naming the exact path and the errno.
- ✅ No code in the repository reads the log back, and the guard is a real one rather than an
  absence of intent: it looks for a read call on or immediately below a line naming the log, carries
  its own negative control proving a bare mention stays legal, and turns red when I plant an actual
  `open("gate-timings.jsonl")` into a tracked module.
- ✅ `tests.test_concurrent_test_run` 25 tests OK; ruff, ruff format and mypy exit 0.

**Edge cases re-measured:** two consecutive runs append rather than truncate — the log went from 2
to 4 records with the first run's records intact. The synthetic root is not a git repository, so
`commit` recorded `unknown` rather than a guess, which is the card's own stated fail-safe.

**Notes:** the live readings are themselves a demonstration of why the card exists — my
`load_before` sampled **37.68** on a twelve-core host, because six sibling verifications were
running concurrently. A duration recorded without that number would have been meaningless.

**Architecture:** ✅ `tools/concurrent_test_run.py` and `tests/test_concurrent_test_run.py`, the
card's whole declared scope; the log's default path is outside the repository.

### IMPL-6 — The two named consumers read the persisted record instead of re-measuring

**Status:** Verified. One narrower sentence in the delivered text is unguarded and is carried as
`IV-03`; it is a defect of the reader, not of this card's Definition of Done, every bullet of which
holds.

**DoD checklist:**
- ✅ The per-test-economics subject names the record's default path
  (`${XDG_STATE_HOME:-$HOME/.local/state}/plumbrule/gate-timings.jsonl`) and the flag that writes it
  (`--timing-log`), and says a duration is read against the contention indicator recorded beside it,
  with the four measured seconds figures stated as the reason. Stripping the path turns two tests
  red, one naming `output="record's exact default path"`.
- ✅ `session-learnings` states that it consumes the record rather than re-measuring, and inverting
  the operative clause turns `test_removing_any_one_clause_is_caught_by_name` red with
  `output='refuses to re-run a command'`.
- ✅ The absent-record fallback is stated in both consumers and covered: stripping it from the
  reference turns two tests red, one naming `output='no named fallback for an absent persisted
  record'`.
- ✅ `tests.test_tests_review_contract` 71 OK and `tests.test_session_learnings_invocation_contract`
  28 OK, with the instrumentation assertion reconciled rather than deleted — the module still
  carries `test_this_card_adds_no_timing_instrumentation_to_the_runner`'s surviving half and it is
  green.
- ✅ `impl-guide/SKILL.md` and `start-impl/SKILL.md` each contain **0** occurrences of
  `tests-review-areas.md`.
- ✅ `python3 tools/skill_payload_budget.py` exits 0.
- ✅ Ruff, ruff format and mypy exit 0.

**Edge cases re-measured:** both consumers state the two-number rule and forbid collapsing cost and
crowding into one score, in their own words.

**Notes:** the unguarded sentence is the section's *opening* directive, not its operative clause.
Inverting it leaves the document self-contradictory and the module green at 28 OK — recorded as
`IV-03` and deliberately not counted as a passing mutation.

**Architecture:** ✅ `references/tests-review-areas.md`, `session-learnings/SKILL.md` and the two
consumer test modules, all in the card's scope.

### IMPL-7 — A retrospective lens that classifies the guard failures a session actually observed

**Status:** Verified, with the strongest per-element guard coverage of the seven cards: four of the
five required elements turn a named test red when removed, three of them naming the missing element
in the failure message.

**DoD checklist:**
- ✅ The source reading returns `{'skills_classifying_a_guard_failure': 1,
  'control_falsifiability_rule_exists': True}`, the hit being `session-learnings/SKILL.md`.
- ✅ The lens names the three classes with their identifying shapes, the residue arm and the reach
  statement. Removing the residue arm turns two tests red with `output='residue arm for an
  unmatched failure'`; replacing the reach statement with a full-coverage claim turns two red with
  `output='cannot reach, and why'`.
- ✅ The lens records which class the session's own fixes belong to, and removing that sentence
  turns `test_the_lens_records_which_class_the_sessions_own_fixes_belong_to` red on its own.
- ✅ No count, ratio or denominator over stated rules appears: deleting the `No census` paragraph
  turns `test_no_census_over_stated_rules` red by itself.
- ✅ The skill still mints no finding identity, Handoff or closure — the section ends by saying so,
  and `tests.test_session_learnings_invocation_contract` is green at 28 OK.
- ✅ `python3 tools/skill_payload_budget.py` exits 0; ruff, ruff format and mypy exit 0.

**Edge cases re-measured:** the section states that an absent register is never reported as zero
guard failures, which is the "a reading with nothing to read is not a zero" arm the card's edge
cases ask for.

**Architecture:** ✅ `session-learnings/SKILL.md` and
`tests/test_session_learnings_invocation_contract.py`, the card's whole declared scope; the lens
sits beside the existing `### Validated emission barrier`.

## Holistic audit

**What this round got right that is worth naming.** Two of the seven cards shipped a reader that
names the missing element rather than counting elements — `requirement='R7'`, `output='residue arm
for an unmatched failure'`. That is the difference between a guard that tells the next agent what to
fix and one that tells it something is wrong, and it is the pattern the rest of this repository's
document contracts should be measured against.

**Where the round's own evidence is weaker than its deliverables.** Four of the seven recorded
observables in this guide are substring or vocabulary counts, and two of them — `IMPL-1`'s and
`IMPL-3`'s — cannot see their own deliverables at all, which `IV-01` and `IV-02` measure by
deletion. The cards were nonetheless implemented correctly, because their Definitions of Done and
their tests carried the real contract. The lesson is the one the round itself recorded: a card's
recorded reading is evidence about the finding, never a status field for the implementation.

**The gap that is now two rounds old.** No wave gate exit status exists for any wave of this round
or the last, while the reader that would refuse them shipped in the v6 round and is green because
nothing points it at a committed report. `IV-04` carries it forward with the measurement attached.

### Pattern Clarifications
- *Wave relations*: the fourth relation — a card's edit moves a value recorded elsewhere — fired
  observably during this verification. Deleting one clause from `references/runtime-execution.md`
  moved a line number that an unrelated negative-control test pins, turning a second test red beside
  the intended one. The relation is real, it is derived by running the reader rather than from
  prose, and the round's `IMPL-2` widening was forced by it.
- *Falsifiability*: a mutation that turns nothing red is a **result to report**, not a run to
  discard. One of nineteen turned nothing red and became `IV-03`; two more turned their contract
  modules red while leaving their cards' recorded observables unmoved, and became `IV-01` and
  `IV-02`.

### New Patterns to Document
- **A pre-launch resolution record compared at the wave boundary** (`tier-resolution-v1` in
  `tools/tier_honouring.py`, `references/runtime-execution.md` `## Step 2`, `start-impl/SKILL.md`
  step 6): the plan's tier is written down before launch and checked after it, with the
  tier-to-coordinate mapping still enumerated at run time and no matrix in the module.
- **The collapse rule**: a plan naming N distinct tiers whose launch records carry fewer than N
  distinct `(model, effort)` pairs is a mismatch even when every declared pair equals its own launch
  record — the shape that made twenty-three agents run at one literal invisible.
- **A duration persisted only beside a contention indicator sampled around the same child**
  (`tools/concurrent_test_run.py`, JSON Lines, default outside the repository, never read back).
- **A guard-failure classification with a residue arm and an explicit reach statement**
  (`session-learnings/SKILL.md`), and its refusal to build a census over stated rules.

## Suggested Memory Updates
- When a card's recorded reading is a vocabulary or substring count, the cheapest way to learn
  whether it is admissible is to **delete the deliverable and re-run the reading**. Two of seven
  observables in this guide returned identical passing values with their whole deliverable removed.
  The test costs one file copy and one command.
- A mutation harness must assert the file changed on disk *before* running anything and restore in
  `finally` with a digest on both sides. An inert mutation reads exactly like a strong guard, and a
  probe killed between mutation and restore leaves the target modified — both failure modes were
  measured in this round's own session.
- Six concurrent verifications put this host's one-minute load average at **37.68** on twelve cores.
  Any wall-clock number taken during a fan-out is a measurement of the fan-out, which is precisely
  what `IMPL-5` now records beside every duration.

## Handoff
- Source: `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md`, `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-impl-report-20260904-1750.md`, `none`
- Scope: `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-1`, `#IMPL-2`, `#IMPL-3`, `#IMPL-4`, `#IMPL-5`, `#IMPL-6`, `#IMPL-7`, IV-01, IV-02, IV-03, IV-04
- State: `verified`
- Evidence: `0ff5b5db48b754a31b93b61346ead3f5a61e30be`; every card re-measured independently at that commit, 19 mutation samples with 18 turning a named test red and 1 reported as unguarded, all restored byte-identically; strongest independent test `python3 -m unittest tests.test_tier_honouring tests.test_runtime_execution_contract tests.test_continuous_mode_contract tests.test_add_to_cycle_contract tests.test_concurrent_test_run tests.test_tests_review_contract tests.test_session_learnings_invocation_contract tests.test_skill_behaviour tests.test_worker_terminal_record` — 9 modules, all green, 727 tests; beside it `python3 references/finding_guard.py check --root . --base HEAD` exit 0 (160 open of 978), `python3 tools/skill_payload_budget.py` exit 0, `python3 -m ruff check .` exit 0, `python3 -m ruff format --check .` exit 0, `python3 -m mypy` exit 0
- Next: `/impl-guide docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-verify-report-20260904-1901.md medium`
