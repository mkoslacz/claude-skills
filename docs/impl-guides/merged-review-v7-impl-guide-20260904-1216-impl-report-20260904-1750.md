*plumbrule v12.0.1*

# Implementation Report — merged review v7, four waves

**Delivery round:** `none` — see `Goal doc` below; this guide declares no Goal package
**Source:** `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md`
- **Source report:** `docs/audits/merged-review-v7.md`, and through it the guide's four Handoff Scope roots: `docs/audits/operator-findings-20260904-0840-continuous-mode.md`, `docs/audits/operator-findings-20260904-0932-tier-enforced-at-the-wave.md`, `docs/audits/operator-findings-20260904-1133-retrospective-blind-spots.md`
- **Goal doc:** `none` — measured, not assumed. `grep -n -i 'goal doc' docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md` returns nothing and no `review-cycle-delivery` document names this lineage.
- **First guide:** `none` — same measurement.
- **Parent cycle:** `none` — same measurement.
- **Severity floor:** `medium` — the guide header's own `**Severity filter:** medium`.
- **Start profile:** `default` — the guide header's own `**Start profile:** default`.
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#{IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7}` — 7 refs, matching `## Card results` row for row.
- **Worker terminal receipts:** `blocked — no canonical worker-terminal-receipt-v1 was produced for any worker of this round.` Measured rather than narrated: `tools/worker_terminal_record.py` was never invoked on a wave of this round, and no wave section of the round's own evidence records a wave-gate exit status. This is the same admitted gap the v6 report carried, and it is the exact obligation `merged-review-v6#IMPL-6` shipped a reader for — the reader exists and this round did not use it. Carried as `## Deviations from plan` item 1 so a verifier reads it as a defect rather than as evidence.
- **Ownership result:** measured per wave from each agent's structured return and from Git. Wave 1: two agents, four declared files against two, no overlap. Wave 2: one agent. Wave 3: two agents, four files against four, no overlap — and `IMPL-3` reported that it did **not** write `tests/fixtures/skill-behaviour/context-budget.json` although the file was in its declared set, because live re-derivation showed no re-record was owed. Wave 4: one agent. Every worker ran in its own detached worktree under `.claude/worktrees/wf_*` and committed there, so each diff is exact; integration was six serial cherry-picks with no conflict. The round's global changed-path union, re-measured at the result commit: `git diff --name-only c80cc7b..804ad0c | wc -l` → **37** paths. The formal equality "global changed set equals the validated union of per-worker sets" is `unavailable as a single end-of-round recomputation`, for the same reason the receipts row names.
- **Installation:** `./install.sh` was run by `IMPL-4`, which added the thirty-first skill. That agent reported `SKIP_CLAUDE=1 SKIP_CODEX=1 ./install.sh` exit 0 with no broken-references error, flags set so nothing outside the repository was touched, and the reference check running before the target loop regardless of them. Re-measured at the result commit: `ls -d */SKILL.md | wc -l` reads **31**, and `add-to-cycle/references` resolves as a symlink to `../references`.
- **Result commit:** `804ad0cd39320b41ff3576ad0b21bfde5f651fba`, proved with `git cat-file -e 804ad0cd39320b41ff3576ad0b21bfde5f651fba^{commit}` (exit 0). It is the head of this round's six delivery commits plus the integrator fix the round's own gate block forced, not a list of them; `git status --porcelain` at it was empty.
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code. The session's callable sub-agent launch surface is the harness `Workflow` tool, whose per-agent shape carries `model` and `effort` selectors and no workspace-isolation parameter; that is the call used for all launched workers. Workspace mode: **isolated workspace** — one detached git worktree per worker under `.claude/worktrees/wf_*`, each committing its own work, with the orchestrator cherry-picking serially at each wave gate. The four workflows are `wf_f6546fa0-0af` (wave 1), `wf_b2d0f3a4-f7b` (wave 2), `wf_a4b01984-23f` (wave 3), `wf_439950bb-fc3` (wave 4, sharing its run with a card of another guide).
- **Reasoning tier applied:** by the guide's execution plan, which is the authority for what each wave asked for, and by the launch calls this session actually made. Wave 1: `IMPL-1` tier `high` launched `claude-opus-5` at `xhigh`; `IMPL-5` tier `economy` launched `claude-sonnet-5` at `low`. Wave 2: `IMPL-2` tier `standard` launched `claude-sonnet-5` at `xhigh`. Wave 3: `IMPL-3` tier `high` launched `claude-opus-5` at `xhigh`; `IMPL-6`/`IMPL-7` tier `standard` launched `claude-sonnet-5` at `xhigh`. Wave 4: `IMPL-4` tier `high` launched `claude-opus-5` at `xhigh`. Unlike the v6 round, these pairs are **not** `unavailable`: they are the explicit `model` and `effort` arguments of the orchestrator's own `Workflow` calls, recorded in the scripts under the session's scratch directory. Profile `default` on every row; no agent line carries a tier range. Degradations: none. Off-table cards: none.
- **Agent bases:** measured per agent from its own structured return and cross-checked against Git. Wave 1 both agents `698cf61`; wave 2 `707cd52`; wave 3 both agents `94310f2`; wave 4 `4413076`. Every one resolves under `git cat-file -e`. Two agents reported inheriting a **non-empty worktree** at their base — `IMPL-1` and `IMPL-3` each found uncommitted work from an interrupted earlier attempt of their own card, preserved it per the dirty-worktree rule, and verified it rather than trusting it. That is where two of this round's real defects were found; see `## Deviations from plan` item 2.
- **Routing receipt:** task class `implementation` for all 7 cards; route `card tier` per wave as the plan declares it, authority `advisory`, capability `general implementation plus this repository's Python, Node and Markdown toolkit`. Actual call: the harness `Workflow` agent call, seven times across four workflows, with the model and effort pairs named in `Reasoning tier applied`. Expected base per wave and the started HEAD each agent reported are the four SHAs in `Agent bases`, each resolved. Workspace: isolated worktree per agent. Execution owner: one launched worker per workstream; **verdict owner is the independent `/impl-verify` that follows this report** — no worker's own green run is admitted as a verdict here. Sources/assertions/seeded defects/open set: 6 exact source refs across 7 cards; 0 defects seeded outside a card's own falsifiability walk; the open set at the result commit is **160**, re-measured with `python3 references/finding_guard.py check --root . --base HEAD`, exit 0. Fallback/escalation: none taken, but **three agents were interrupted and respawned** — see `## Deviations from plan` item 3.
- **Cost vector:** tokens — measured, not `unavailable`: the harness reported per-workflow subagent totals of **615,238** (wave 1), **359,510** (wave 2), **882,860** (wave 3) and **1,119,557** (wave 4, shared with one card of another guide), for **2,977,165** subagent tokens across the four waves. Money — `unavailable`; this runtime reports no cost figure. Wall clock, from Git committer dates: the guide landed at `c80cc7b` `2026-09-04T12:12:44+02:00` and the result commit is `804ad0c` `2026-09-04T16:58:28+02:00` — **4 h 45 min 44 s**. Per-workflow durations the harness reported: 1,930,862 ms, 1,951,372 ms, 1,842,926 ms and 3,727,838 ms. Coordination: 4 workflow launches, 7 agent launches, 6 cherry-picks, **3 interruptions with respawn**, 0 waits on a blocked agent. Prompt/context bytes shipped to launched workers: **35,432 B** across the four workflow scripts that carry them (`wc -c` on each: 6,939 / 6,217 / 9,148 / 13,128 B, the last shared with one card of another guide). That is the brief text this orchestrator generated, not the resolved per-agent context, which this runtime does not report.
- **Baseline tests:** **admitted from the guide's own recorded baseline, without a re-run**, both admission conditions checked. Recorded baseline: `Ran 2506 tests in 333.4s across 51 modules (2 failed)`, command `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measurement commit `8528e24c9442c741b95e441cfbc0e20930bab222`. Condition 1 — the exact command equals the whole-tree command this invocation runs: it does, and the guide's execution-plan `Full lane` cells record that same command. Condition 2 — the measurement commit is reachable from this attempt's starting HEAD: `git merge-base --is-ancestor 8528e24c9442c741b95e441cfbc0e20930bab222 c80cc7beaf9289e9ffae8320246659eab907885a` exits 0. Both hold, so no `command drift` or `commit unreachable` class is owed. The guide itself records that this baseline is 16 commits behind its base and is not a claim about it.
- **Final tests:** `Ran 2728 tests in 350.0s across 55 modules (2 failed)`, exit 1 — `python3 tools/concurrent_test_run.py`, Node v22.22.3, measured at `804ad0cd39320b41ff3576ad0b21bfde5f651fba`, which **is** the declared result commit, so the reading provably covers the delivered tree. +222 executed tests and +4 modules against the admitted baseline's 2,506. A red reading is admissible and this one is red: the two failing modules are `tests.test_report_content_contract` (12 failures) and `tests.test_gate_reader_scope_contract` (1), both red over defects of immutable committed artifacts, both operator-reserved, and **neither touched by any card of this round**. No baseline was widened or created for either. The first run of the same command, at `8653875`, read `Ran 2727 tests in 359.5s across 55 modules (4 failed)`; the two extra modules were this round's own defects, found by the round's gate block and fixed at `804ad0c` — `## Deviations from plan` item 4.
- **Branch coverage (changed files):** all five published Python floors exit 0 on the combined dataset at the result commit — `references/finding_guard.py` ≥91, `tools/*` ≥83, `references/scratch_workspace.py` ≥83, `references/review-cycle-phase-contract.py` ≥85, `references/learning_report_guard.py` ≥95. Exact percentages are `unavailable`: the gate run recorded each floor's exit status rather than its percentage, and re-deriving them would need a second full combined run, which the once-per-artifact gate rule forbids on an unchanged tree. `IMPL-1` separately measured its own new file at **95%** (464 statements, 16 missed, 174 branches) against the `tools/*` floor of 83.
- **Mutation score (changed files):** `N/A` as a tool score — this repository runs no mutation-testing tool. The round's falsifiability evidence is the measured apply/run/restore walks in `## Card walk`, every one of which records by name the set of tests that went red, rather than a prediction.
- **Managed-probe capacity evidence:** `not applicable` — no card of this round allocated a managed workspace. Every card's falsifiability evidence is an in-worktree apply/run/restore with a sha256 or `git status --porcelain` restore proof, which each agent's return records.
- **Managed-probe owner closeout:** `not applicable` — no owner allocated, so no closeout is owed.
- **Source-integrity evidence:** every figure below is a command and its output, taken at the result commit. `git worktree list | wc -l` → **14**, of which one is the primary checkout, so worktrees beyond it → **13**. `git tag -l 'impl-save/*' | wc -l` → **2**. `git branch --list 'worktree-wf_*' | wc -l` → **70**. `git status --porcelain` → **empty**, 0 lines. Limits stated rather than hidden: the 13 include the foreign `claude-skills-mutation-evidence-1011` and this round's own retained `.claude/worktrees/wf_*` trees, the 2 tags predate this round, and the 70 branches are retained rather than deleted, which is why every worker SHA in this report still resolves. **Before/after pairs are `unavailable`**: no pre-round reading of these three counts was taken, so only the after-side is measured and no delta is claimed. No Git configuration, ref or administration state was modified, no `git worktree prune` was run, and no object store was touched.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit **0**, with `"managed_path_count": 0`, `"managed_registered_count": 0`, `"logical_bytes": 0`, `"allocated_bytes": 0`, `"rows": []`, `"violations": []`, `"duplicate_owners": []`, `"registry_path_divergence": []`, `"private_object_stores": []`, `"unique_common_directory_count": 0`.
- **Total cards:** 7 attempted | ✅ 7 implemented | ❌ 0 | ⏸️ 0 | 0 with an unmet DoD bullet.
- **Cards merged (shared root cause):** none merged at execution time. `IMPL-6` and `IMPL-7` were **packed into one agent** by the guide's own execution plan because they own the same two documents and the same two test modules; that is a same-agent packing, not a card merge, and both keep their own identity and their own row.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-1` | implemented | `d090e8181ed76b8f0d3b8b96ce4d35a7cd0c16bd`, integrated as `707cd52`. Created `tools/tier_honouring.py` (996 lines) and `tests/test_tier_honouring.py` (1,051 lines, 55 tests); strongest test `python3 -m unittest tests.test_tier_honouring tests.test_protected_runtime_record` → **82 tests, OK, 0 skipped**. Coverage of its own new file measured at **95%** against the `tools/*` floor of 83. The card's schema gained an optional top-level `runtime` key for a structural reason the card could not have known — see `## Deviations from plan` item 5. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-2` | implemented | `91e419299df65ad32f343b249fe8867720bc9cf2`, integrated as `94310f2`. Strongest test `tests.test_runtime_execution_contract` → 211 tests OK, with `tests.test_skill_behaviour` 261 OK beside it. `python3 tools/skill_payload_budget.py` exit 0 with `start-impl` at **36,985 B against the then-37,000 B target — 15 B of headroom**, which is the measurement that later forced its own finding. Widened by the minimum to `tests/test_skill_behaviour.py`; see `## Deviations from plan` item 6. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-3` | implemented | `80cd166d27035665b775b0213220c636a1d7c6f9`, integrated as `3230c60`. Created `references/continuous-mode.md` (260 lines / 17,807 B) and `tests/test_continuous_mode_contract.py` (735 lines, 28 tests); strongest test that module → 28 tests OK, 0 skipped. `review-cycle/SKILL.md` grew 33,254 → 34,597 B, `skill_payload_budget.py` exit 0. Ten mutations applied to live files and restored sha256-identical. It reported that its own recorded observable **cannot distinguish its deliverable existing from it being deleted** — `## Deviations from plan` item 7. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-4` | implemented | `2380badba0152ae8a4b65b474b3146d94f925dc8`, integrated as `f81958a`. Added `add-to-cycle` as the thirty-first skill (`add-to-cycle/SKILL.md` 10,306 B, `tests/test_add_to_cycle_contract.py` 289 lines); strongest test that module → 10 tests OK, with `tests.test_skill_behaviour` 261 OK. **It also closed a red gate this round had opened**: `tests.test_version_consistency` was red with 2 real failures at its base and is green at its commit. Seven mutations, each restored sha256-identical. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-5` | implemented | `c3443fda7258e6394ce90f9f682255c08c8f1a71`, integrated as `3ae60f1`. Extended `tools/concurrent_test_run.py` with a JSON Lines timing record carrying a contention indicator sampled around the same child; strongest test `python3 -m unittest tests.test_concurrent_test_run tests.test_tests_review_contract` → **94 tests, OK**. The card's forbidden literal `--durations` does not occur in the runner. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-6` | implemented | `f4f23f4eaf8a0a49f720c1f87da62a46296209fb`, integrated as `4413076`, jointly with `IMPL-7` in one agent by the plan's own packing. The `…-1133#OP-01` reader moved `files_recording_a_contention_indicator` **0 → 1** with its controls passing. Strongest test `tests.test_tests_review_contract`; the mutation stripping the persisted-record default path reddens `TestsReviewDurationLensTests.test_the_per_test_economics_subject_is_complete` by name. |
| `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-7` | implemented | `f4f23f4eaf8a0a49f720c1f87da62a46296209fb`, same commit and agent. Built the failure-class lens in `session-learnings/SKILL.md` from **real material** rather than invented examples — the thirteen measured instances this session recorded. Four mutations applied to live files and restored with `diff` clean, each reddening a named test; removing the whole `No census` paragraph reddens `test_no_census_over_stated_rules` on its own `assertIn` line. |

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `mutation` — the rendered row loses its resolved effort | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-1` | `tests.test_tier_honouring` | resolved effort dropped from the rendered row | `match` — 2 reddened by name (`test_report_prints_a_row_per_agent_and_exits_zero_when_all_agree`, `test_the_measured_shape_exits_non_zero_and_names_every_mismatch`) |
| `mutation` — the collapse rule returns nothing | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-1` | `tests.test_tier_honouring` | `_collapse_mismatches` made to return nothing | `match` — 1 reddened by name (`test_the_measured_shape_exits_non_zero_and_names_every_mismatch`) |
| `mutation` — a cardless record is dropped instead of reported | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-1` | `tests.test_tier_honouring` | continue past a record binding to no plan agent | `match` — 2 reddened by name |
| `mutation` — a vendor matrix smuggled into the module | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-1` | `tests.test_tier_honouring` | `_SMUGGLED_MATRIX = {"high": ("opus", "xhigh")}` added | `match` — 3 reddened by name, including the AST check that no tier word is a mapping key |
| `mutation` — the wave no longer stops on a difference | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-2` | `tests.test_runtime_execution_contract` | the `a difference **stops the wave**` clause deleted from Step 2 | `match` — `test_step_two_states_the_record_compare_stop_tier_enforcement_clauses` reddens, quoting the missing clause |
| `mutation` — the agreeing-wave invariant deleted | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-2` | `tests.test_runtime_execution_contract` | `agree integrates with no additional ceremony` deleted | `match` — the same test reddens on that clause |
| `mutation` — the tier gate chained onto the wave gate | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-2` | `tests.test_runtime_execution_contract` | `tools/tier_honouring.py` chained with `&&` onto the worker-terminal command | `match` — `test_step_six_names_the_tier_gate_separately_with_its_own_exit_status` reddens |
| `mutation` — requirement R7 removed whole | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-3` | `tests.test_continuous_mode_contract` | the R7 clause deleted | `match` — **17** reddened, the hollowing test naming `requirement='R7'` with the exact missing needles |
| `mutation` — the end state accepts implementation and verification alone | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-3` | `tests.test_continuous_mode_contract` | end state reworded to name only `impl` and `impl-verify` | **first run reddened NOTHING**; after the reader was made structural, 2 reddened by name — `## Deviations from plan` item 8 |
| `mutation` — the record list closed to exactly three | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-3` | `tests.test_continuous_mode_contract` | durable-state record list closed | `match` — 2 reddened; this is the guard that keeps the failure-register guide's fourth row addable |
| `mutation` — an outcome loses its selecting condition | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-4` | `tests.test_add_to_cycle_contract` | the `refuse` section's `**Condition:**` line removed | `match` — 3 reddened, naming ``refuse: its section states no `**Condition:**` line`` |
| `mutation` — each of the three fixtures reverted separately | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-4` | `tests.test_skill_behaviour` | `families.json`, `routing-briefs.json`, `context-budget.json` each reverted to HEAD in turn | `match` ×3 — 1, 4 and 1 reddened respectively, each naming its own check |
| `mutation` — the new skill cites the version rule with no display target | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-4` | `tests.test_skill_behaviour` | display target removed from the citation | `match` — `test_a_new_skill_citing_the_rule_without_a_target_reddens_the_sweep` reddens naming `add-to-cycle`, proving the sweep sees the new skill |
| `unit` — the runner never names the forbidden flag | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-5` | `tests.test_concurrent_test_run` | timing record added without the literal `--durations` | **green** — 94 tests OK across the two declared modules |
| `mutation` — the persisted-record default path stripped | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-6` | `tests.test_tests_review_contract` | default log path removed from `references/tests-review-areas.md` | `match` — `TestsReviewDurationLensTests.test_the_per_test_economics_subject_is_complete` reddens by name |
| `mutation` — the residue arm stripped from the lens | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-7` | `tests.test_session_learnings_invocation_contract` | the `never forced into one of them` clause removed | `match` — reddens by name |
| `mutation` — the whole `No census` paragraph removed | `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#IMPL-7` | `tests.test_session_learnings_invocation_contract` | paragraph deleted | `match` — `test_no_census_over_stated_rules` reddens on its own `assertIn` line |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

No card of this round allocated a managed workspace, so this table is deliberately empty rather than
absent. Every card's falsifiability evidence is an in-worktree apply/run/restore recorded in
`## Card walk` above, each with a sha256 or `diff` restore proof taken by the agent that ran it.

## Deviations from plan

1. **No worker terminal receipt was produced for any wave.** `tools/worker_terminal_record.py`
   shipped in the v6 round precisely to carry this evidence and this round did not invoke it once.
   Recorded as a defect, not as evidence, and it is the second consecutive round with this gap.

2. **Two agents inherited a non-empty worktree at their base, and that is where two real defects
   were found.** `IMPL-1` and `IMPL-3` each arrived to find uncommitted work from an interrupted
   earlier attempt at their own card. Both preserved it per the dirty-worktree rule and then
   **verified it rather than trusting it** — `IMPL-1` reported "None of it was authored in this
   session … I treated it as material to verify, not to trust", and that pass is what surfaced its
   items 2 to 4. `IMPL-3` found the two guard defects in item 8 the same way. The recovery path
   costs a full context re-read and is not free, but it is not inert.

3. **Three agents were interrupted mid-flight and respawned, and the cause was the orchestrator's
   own tooling.** Measured from the agent transcripts: three ended with the literal marker
   `[Request interrupted by user]`, two of them in the **same second**, which rules out a per-agent
   stall. The three events correlate exactly with a message arriving in the orchestrator's turn —
   the operator's own mid-turn message, the completion notification of an analysis workflow the
   orchestrator had launched *while a wave was running*, and the answer to a question the
   orchestrator had asked. Files survived in the worktrees; reasoning did not, so each replacement
   re-read its whole context. Two of the three were self-inflicted.

4. **The round's own gate block found two defects this round introduced, and both were fixed before
   the result commit.** At `8653875` the whole-tree command read `4 failed`; at `804ad0c` it reads
   `2 failed`, the two operator-reserved modules. The two closed were: `IMPL-5`'s read-back guard,
   which swept for the timing log's **name** and so could not tell a code path reading the log apart
   from `IMPL-6`/`IMPL-7`'s contract tests asserting that a document names it — verified before
   changing it that neither module calls `open`, `read_text` or `json.loads` on the log — and three
   prose files reaching toolkit executables through the target checkout instead of
   `<resolved-toolkit>/`. The guard was narrowed to look for an actual read, and a new control
   proves the narrowing did not disarm it.

5. **`IMPL-1` widened its own schema by the minimum to make a Definition-of-Done bullet reachable.**
   The bullet's literal invocation exited 2 on the real shape, because a **cardless** agent has no
   assigned tier, so it can never carry a per-agent runtime — and 11 of the 23 agents measured in
   the overnight round were cardless. `tier-resolution-v1` therefore gained an optional top-level
   `runtime` with a stated precedence, which the card's own charter ("define the record's schema
   here") authorises. Three new tests cover it; no file outside the declared set was touched.

6. **`IMPL-2` widened to `tests/test_skill_behaviour.py`, and the reason is a wave relation the plan
   did see.** Its ten-line addition shifted a pinned recovery-block line number (604 → 614) that an
   unrelated finding's negative-control test hard-codes. Correcting that literal in the same file
   and the same commit is the plan's own third relation — a sibling's recorded measurement over
   bytes this edit moved — so it is a same-agent repair, not scope creep.

7. **`IMPL-3` reported that its own recorded observable is blind to its deliverable, and proved it
   by deletion.** The `Read how` opens only `review-cycle/SKILL.md`, while the deliverable is
   `references/continuous-mode.md`. The agent deleted the entire 17,807 B contract file and re-ran
   the reading verbatim: it returned **the same passing value**. On that same tree the real contract
   module went from exit 0 / 28 OK to exit 1 with 22 of its tests failing. The file was restored and
   sha256-verified. **Treat `tests/test_continuous_mode_contract.py`, not the recorded reading, as
   that card's evidence.** For `outcome-review`.

8. **A Definition-of-Done bullet was unguarded, and `IMPL-3` found it by measuring rather than
   predicting.** Mutating the end state's defining clause turned **zero** tests red on the first run,
   although the card's own test scenario says that version must fail: the reader checked whether
   each stage name appeared anywhere in the section, and a paragraph below still mentioned
   `outcome-review` in passing. The reading is now structural — at least one sentence must walk
   `impl` → `impl-verify` → `outcome-review` in order, matched as code spans because `impl-verify`
   contains `impl`. Re-measured, the same mutation reddens 2 tests by name. The same agent also
   found a mutation test with **no no-op guard**, which passed on a defect its own mutation had
   never caused.

9. **`IMPL-3` did not write one file from its declared set, and said so with the measurement.**
   `tests/fixtures/skill-behaviour/context-budget.json` was declared but no re-record was owed:
   live derivation showed the delivery maximum equal to the recorded value, and
   `references/continuous-mode.md` is on no skill's mandatory path, so it adds 0 B to any family.
   Not writing a declared file is reported rather than silently skipped.

## Findings this round produced that no card ordered

1. **The payload target had fifteen bytes left, and it took a card of this round to expose it.**
   `IMPL-2` measured `start-impl/SKILL.md` at 36,985 B against a 37,000 B target while adding 336 B
   of its own. That measurement became
   `docs/audits/operator-findings-20260904-1619-payload-target-blocks-work.md`, its own guide and
   its own delivery, outside this round.

2. **A mid-turn message interrupts a running workflow subagent.** Established from three
   correlated kills, and it is a property of the harness rather than of any card here. The standing
   consequence recorded for the rest of the session: while a guide execution wave is running, launch
   no second workflow and ask no question, because both land in the orchestrator's turn.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-impl-report-20260904-1750.md`
  using this exact implementation-report path; never discover or substitute it. The verifier's first
  jobs are `## Deviations from plan` items 7 and 8: re-run `IMPL-3`'s recorded reading against a tree
  with `references/continuous-mode.md` deleted, and re-apply the end-state mutation, rather than
  taking this report's word for either.
- Run `/redo-code-review` after this wave chapter.

## Handoff
- Source: `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md`
- Scope: `docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md#{IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7}`
- State: `implemented`
- Evidence: `804ad0cd39320b41ff3576ad0b21bfde5f651fba`; strongest test `python3 tools/concurrent_test_run.py` → `Ran 2728 tests in 350.0s across 55 modules (2 failed)`, measured at that exact commit, with all five coverage floors and `python3 references/finding_guard.py check --root . --base HEAD` exit 0 beside it, and the full Node block green on v22.22.3 apart from the audit-policy gate, which this round did not cause
- Next: `/impl-verify docs/impl-guides/merged-review-v7-impl-guide-20260904-1216.md docs/impl-guides/merged-review-v7-impl-guide-20260904-1216-impl-report-20260904-1750.md`
