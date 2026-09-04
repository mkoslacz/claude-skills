*plumbrule v12.0.1*

# Implementation Report — merged review v6, one waved chapter

**Delivery round:** `none` — see `Goal doc` below; the merged-review-v6 guide declares no Goal package
**Source:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md`
- **Source report:** `docs/audits/merged-review-v6.md`, and through it the guide's own five Handoff Scope roots: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md`, `docs/audits/operator-findings-20260903-1405-staged-gate-runs-whole-modules.md`, `docs/audits/operator-findings-20260903-1444-agents-reverify-in-a-loop.md`, `docs/audits/operator-findings-20260903-2109-wave-axis-logic.md`, `docs/audits/operator-findings-20260903-2154-delegated-values-are-trusted.md`
- **Goal doc:** `none` — measured, not assumed. `grep -n -i 'goal doc\|first guide\|parent cycle\|delivery round' docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md` returns nothing, and `ls docs/impl-guides/ | grep 'review-cycle-delivery'` names no cycle document for this lineage. The `delivery_round 1 of 12` the round's loop contract quotes belongs to `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-goal.md`, a **different** lineage, and is deliberately not copied onto this report.
- **First guide:** `none` — same measurement.
- **Parent cycle:** `none` — same measurement.
- **Severity floor:** `medium` — the guide header's own `**Severity filter:** medium`.
- **Start profile:** `default` — the guide header's own `**Start profile:** default`.
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#{IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8, IMPL-9, IMPL-10, IMPL-11, IMPL-12, IMPL-13, IMPL-14, IMPL-15, IMPL-16, IMPL-17, IMPL-18, IMPL-19, IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24, IMPL-25, IMPL-26, IMPL-27, IMPL-28, IMPL-29, IMPL-30, IMPL-31, IMPL-32}` and `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86` — 33 refs, matching `## Card results` row for row.

  **Why a card of another guide is in this subset, stated plainly.** The v6 guide's execution plan says, in its own words, "**Agent 1 also executes `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86` from that guide, in this wave, in this same agent.**" It was executed: wave 1 commit `91d161c1f0f0c7ab6e0d20a48af0e8b0b8f0e40b`'s own subject reads "compose waves by disjointness and logic, **and make tier an agent property**", the second half of which is `IMPL-86`, and the agent's preserved note records that card's own verbatim reader moving `{'mixed_tier_wave_encodings_tried': 3, 'accepted_by_the_reader': 0}` to `3 of 3`. The finding it plans, `docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01`, nevertheless still reads `not attempted` in the open set, because `finding_guard.py` derives attempts from **implementation reports' card refs** (`card_evidence`, `references/finding_guard.py:3687`) and no implementation report had cited it — `git log --grep=IMPL-86` misses the commit because its message never spells the literal string. Citing it here is therefore the act that records the attempt, and it is what makes `#IMPL-23`'s first DoD bullet closable at all. Nothing is re-planned, re-minted or grafted: the ref keeps its own guide root, exactly as `#IMPL-23`'s `What to do` requires.
- **Worker terminal receipts:** `blocked — no canonical worker-terminal-receipt-v1 was produced for any worker of this round.` The exact reason, measured rather than narrated: `tools/worker_terminal_record.py` was never invoked on a wave of this round. `grep -rl 'worker-terminal-receipt-v1' /Users/botmateusz/claude-evidence/round2-loop/` returns **no file**, and no wave section of the round's own wave log records a wave-gate exit status. This is an admitted gap and is carried as `## Deviations from plan` item 1 so a verifier reads it as a defect rather than as evidence. It is also the exact obligation `#IMPL-6` of this guide gave a reader to — the reader shipped and the round did not use it, which is worth its own line.
- **Ownership result:** measured per wave from the preserved per-agent notes and from Git, and stated with its limit. Wave 1: seven agents, **23 declared owned files across the seven, zero pairwise overlap** — each agent's note names its own changed set and the union is disjoint by inspection. Wave 2: two agents, three files against five, no overlap. Waves 3, 4 and 5 ran one agent each, so per-worker ownership is the wave's whole set by construction. Every worker ran in its own detached worktree under `.claude/worktrees/wf_*` and committed there, so each worker's diff is exact; integration was 15 serial cherry-picks with no conflict. The round's global changed-path union, re-measured by me at the result commit: `git diff --name-only de1c0601..HEAD | wc -l` → **41** paths (`git diff --shortstat de1c0601..HEAD` is the same interval). The formal equality "global changed set equals the validated union of per-worker sets" is `unavailable as a single end-of-round recomputation`, because the per-worker validated sets were never materialised through `tools/worker_terminal_record.py` — the same gap the row above names. Recorded as a defect, not as a pass.
- **Installation:** `not applicable` — the `*/SKILL.md` **set** did not change this round: no skill directory was added, renamed or removed, and `ls -d */SKILL.md | wc -l` reads **30**, the same discovered count `CLAUDE.md` publishes. Four skills changed content (`impl-guide`, `outcome-review`, `review-cycle`, `start-impl`), which `./install.sh` does not re-key. `./install.sh` was therefore not run and no `tracked N; agent N` pair is claimed.
- **Result commit:** `575ebfff025b19ae244239676a621460c53844cc` — the clean chain head this report is written at, proved with `git cat-file -e 575ebfff025b19ae244239676a621460c53844cc^{commit}` (exit 0). It is the head of the round's 15 delivery commits, not a list of them; `git status --porcelain` at it, before this report was created, was empty.
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code. The session's callable sub-agent launch surface is the harness `Workflow` tool, whose per-agent shape carries a `model` and an `effort` selector and no workspace-isolation parameter; that is the call used for all twelve launched workers, and it was the only candidate the enumeration returned. Workspace mode: **isolated workspace** — one detached git worktree per worker under `.claude/worktrees/wf_*`, each committing its own work, with the orchestrator cherry-picking serially at each wave gate. The five workflows and their journals are `wf_7594c32a-fe9` (wave 1, 7 agents), `wf_1df56075-583` (wave 2, 2), `wf_1cc9c4a5-2e9` (wave 3, 1), `wf_0d25382d-f6c` (wave 4, 1), `wf_60aeaa15-bec` (wave 5, 1) — 12 `{"type":"result"}` lines in total, one per launched agent, counted from the journals.
- **Reasoning tier applied:** by the guide's execution plan, which is the authority for what each wave asked for: wave 1 `high` for all seven workstreams, with the plan naming the uplift explicitly — `IMPL-11`, `IMPL-12`, `IMPL-13` and `IMPL-14` are recorded as "high (resolved from standard; … pays the uplift)", the deliberate mixed bundle the plan prices in its own cost paragraph. Wave 2 `high` for both agents; wave 3 `standard`; wave 4 `high`; wave 5 `standard`. Profile is `default` on every row, and no agent line carries a tier range. **The model and effort each of those rungs actually resolved to are `unavailable` to this report**, and that is a naming, not a zero: the workflow journals preserve only `{agentId, key, result}` per agent — `result` carries `workstream`, `cards`, `outcome`, `commit_sha`, `dod_met`, `tests`, `changed_files`, `deviations`, `blockers` and nothing about the call — so no per-agent `model`/`effort` pair survives in this session's evidence, and none was recorded at launch time. No value is inferred from the orchestrating session, and the word "inherited" is not used. Degradations: none recorded. Off-table cards: none — every wave resolved to one of the table's own rungs. This is the round's second reporting gap and is `## Deviations from plan` item 2.
- **Agent bases:** measured per agent from its own preserved note and cross-checked against Git. Wave 1's seven agents each report `5782123478359b0d19bf2f83ee9c9c8617aea3e3` as the base they worked from, four of them stating they reached it by the mandated `git merge --ff-only` from an older seed (`ad535d7` is the one named), which is the recovery contract's permitted clean-ancestor path and not a fault. Wave 2's two agents report `c466267b7b0ee9745a87d85ad4740e77490f6711`; wave 3 reports `1891d2b84766b42ee5a80faf246f95d314ef21d5`; wave 4 reports `5f8e597950f7dd275e2d274f749d9b787c01de72`; wave 5 reports `8eed36e498fa3e57509d629dd5764fccde46fe18`, fast-forwarded from `ad535d7`, with the worker-protocol digest re-verified as `6fd63521267bdbe200cae6a17a6f247cfd70d93ce79d5376533c9d20dd89b05b` after the ff. Every one of those five bases resolves under `git cat-file -e`. One base was **misrecorded in the round's own wave log and is corrected here**: the log gives Agent 7 (Workstream H) the worker commit `6314287`, which does **not** resolve (`git cat-file -e 6314287^{commit}` → `fatal: ambiguous argument`); the agent's structured return gives `63142d878023c419ea45b8dc6721434ef93aae23`, which does resolve, and its cherry-pick is `c466267`. A seven-character SHA of the right shape is not evidence, and this one was caught by resolving every SHA in this report rather than by reading it.
- **Routing receipt:** task class `implementation` for all 33 attempted cards; route `card tier` per wave as the plan declares it (`high` ×4 waves, `standard` ×2), authority `advisory`, capability `general implementation plus this repository's Python and Markdown toolkit`. Actual call: the harness `Workflow` agent call, twelve times; the model and effort it resolved to per agent are `unavailable` for the reason the `Reasoning tier applied` row measures. Expected base per wave, and the started HEAD each agent reported, are the five SHAs in `Agent bases` above, each resolved. Workspace: isolated worktree per agent. Execution owner: one launched worker per workstream (`B`, `C`, `D`, `E`, `F`, `G`, `H`, `A`, `I`, `J`, `K`, `L`); **verdict owner is the independent `/impl-verify` that follows this report** — no worker's own green run is admitted as a verdict here, and every worker's note says so in its own words. Sources/assertions/seeded defects/open set: 44 exact source refs across 32 cards plus `#IMPL-86`'s own root; 0 defects seeded outside a card's own falsifiability walk; the open set at the result commit is **179**, re-measured by me with `python3 references/finding_guard.py check --root . --base HEAD` → `ok (950 findings, 921 cards, 179 open); 841 artifacts in scope, 841 Git-visible, 0 changed since the base`, exit 0. Fallback/escalation: none — no agent escalated, no wave was retried, and every one of the 15 cherry-picks applied cleanly.
- **Cost vector:** tokens — `unavailable`; this runtime reports no per-agent or per-round token total to the orchestrating session and the journals preserve none. Money — `unavailable`, same reason. Wall clock, from Git committer dates rather than from memory: the guide landed at `5782123` `2026-09-03T22:49:46+02:00` and wave 5 integrated at `575ebff` `2026-09-04T01:41:21+02:00` — **2 h 51 min 35 s** for the whole chapter, against the `-1818` round's 14 h 20 min for 75 cards. Per-wave integration timestamps: wave 1 `23:42:57–23:42:58`, wave 2 `00:24:32`, wave 3 `00:41:44`, wave 4 `01:25:56–01:25:57`, wave 5 `01:41:21`. The final integration gate ran `2026-09-03T23:41:38Z–23:45:54Z`, **4 min 16 s** wall clock for the whole published block. The critical path is the wave sequence, which the guide makes serial by construction; within wave 1 seven agents ran concurrently. Coordination: 5 workflow launches, 12 agent launches, 15 cherry-picks, 0 handoffs out of the round, 0 retries, 0 waits on a blocked agent. Prompt/context bytes per launched worker are `unavailable`: the generated briefs went to a swept temporary tree and are not among the preserved evidence.
- **Baseline tests:** **admitted from the guide's own recorded baseline, without a re-run**, and both admission conditions are stated with the command that checked them. Recorded baseline: `Ran 2392 tests in 256.6s across 51 modules (2 failed)`, exit 1, command `python3 tools/concurrent_test_run.py` with Node 22 on `PATH`, measurement commit `16aa807d5b5ece70ec951d9e2f4432cb3509c095`. Condition 1 — the exact command equals the whole-tree command this invocation runs: it does, and the guide's own execution-plan lane table records `python3 tools/concurrent_test_run.py` in every `Full lane` cell. Condition 2 — the measurement commit is reachable from this attempt's starting HEAD: `git merge-base --is-ancestor 16aa807d5b5ece70ec951d9e2f4432cb3509c095 5782123478359b0d19bf2f83ee9c9c8617aea3e3` exits 0. Both hold, so no mismatch class is owed and no `command drift` / `commit unreachable` is recorded. The two red modules in that baseline were `tests.test_dependency_contract` (host pin drift, planned as `IMPL-13`) and `tests.test_project_context_contract` (the `learn-project` breach, planned as `IMPL-28`); **both are green at the result commit**.
- **Final tests:** `Ran 2494 tests in 236.1s across 51 modules (1 failed)`, exit 1 — `python3 tools/concurrent_test_run.py`, Node 22, Python 3.14.5, idle host, measured at `575ebfff025b19ae244239676a621460c53844cc`, which **is** the declared result commit, so the reading provably covers the delivered tree. +102 executed tests against the admitted baseline's 2392, and one failing module against that baseline's two. A red reading is admissible and this one is red; the single failing module is `tests.test_gate_reader_scope_contract`, which `## Deviations from plan` item 3 attributes with its own provenance measurement.
- **Branch coverage (changed files):** all four published Python floors exit 0 on the combined dataset at the result commit — `references/finding_guard.py` **93%** against `--fail-under=91` (the `IV-03` regression this round closed: it read 90% and exit 2 at `16aa807`), `tools/*` against `--fail-under=83` exit 0, `references/scratch_workspace.py` against `--fail-under=83` exit 0, `references/review-cycle-phase-contract.py` against `--fail-under=85` exit 0, and `references/learning_report_guard.py` against `--fail-under=95` exit 0. Exact percentages beyond `finding_guard.py`'s 93% are `unavailable` in this report: the integration run recorded each floor's exit status rather than its percentage, and re-deriving them would need a second full combined run, which the once-per-artifact gate rule forbids on an unchanged tree.
- **Mutation score (changed files):** `N/A` as a tool score — this repository runs no mutation-testing tool. The round's falsifiability evidence is the measured apply/run/restore walks in `## Card walk`, which is what the DoD bullets asking for it actually require.
- **Managed-probe capacity evidence:** exactly one card of this round allocated a managed workspace. `worker:F-node-recorded-readers` (`#IMPL-12`) — limits `--max-live-owners 4 --max-managed-bytes 2000000000 --min-free-bytes 5000000000`; `admitted: true`, no refusal; conservative estimate `allocated_bytes 31674368` / `logical_bytes 28553615` by the method "git ls-tree blob sizes rounded to filesystem allocation unit 4096", with `0` declared checkout filters and sparse checkout `False`; observed managed bytes `0` before and `31125504` during; live owners `[]` before and `['worker:F-node-recorded-readers']` during, concurrency 1; result: four probe groups planned, four matched, none skipped, four restorations verified, zero reset failures, `fail_stop.triggered false`. Every other card of the round used an in-worktree apply/run/restore with a byte-comparison or `git status --porcelain` restore proof instead, which each agent's note records; for those cards this row is `not applicable` rather than missing.
- **Managed-probe owner closeout:** `worker:F-node-recorded-readers` → `{"clean": true, "lease_absent": true, "path_absent": true, "registration_absent": true, "proof_error": null}`. No other owner allocated, so no other closeout is owed. The independent end-of-round check that nothing leaked is the global audit below, which I ran myself rather than inheriting.
- **Source-integrity evidence:** measured by me at the result commit, each figure paired with its command, and stated with its limit. Worktrees beyond the primary checkout: **4** — `git worktree list` reports 5 rows, of which one is the primary; of the other four, one is the foreign `claude-skills-mutation-evidence-1011` on `wip/20260821-1011-mutation-evidence-cycle`, untouched all round, and three are `.claude/worktrees/wf_5bd05bac-270-1`, `wf_5bd05bac-270-2` and `wf_8f9858f7-ce4-1`, none of them this round's (this round's five workflow ids are `wf_7594c32a-fe9`, `wf_1df56075-583`, `wf_1cc9c4a5-2e9`, `wf_0d25382d-f6c`, `wf_60aeaa15-bec`, and none has a live worktree). `impl-save/*` tags: **2**, from `git tag -l 'impl-save/*' | wc -l`; neither belongs to this round. `worktree-wf_*` branches: **33**, from `git branch --list 'worktree-wf_*' | wc -l`, of which 12 carry this round's five workflow prefixes and are the workers' own commit branches, retained rather than deleted — that is why every worker SHA in this report still resolves. Tracked-file residue: `git status --porcelain` → empty, 0 lines. **Before/after pairs for these counts are `unavailable`**: no pre-round reading of the worktree, tag or branch counts was taken, so only the after-side is measured and no delta is claimed. No local or shared Git configuration, ref or Git administration state was modified by this round, no `git worktree prune` was run, and no object store was touched.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit **0**, with `"managed_path_count": 0`, `"managed_registered_count": 0`, `"logical_bytes": 0`, `"allocated_bytes": 0`, `"rows": []`, `"violations": []`, `"duplicate_owners": []`, `"registry_path_divergence": []`, `"private_object_stores": []`, `"unique_common_directory_count": 0`. Run by me at the result commit.
- **Total cards:** 33 attempted (the guide's 32, plus `…-1905.md#IMPL-86`) | ✅ 32 with every DoD bullet met | ❌ 0 | ⏸️ 0 | **1 with an unmet DoD bullet: `#IMPL-23`**, whose first bullet is not met by the workstream and is treated below as this round's one incomplete card.
- **Cards merged (shared root cause):** the guide itself merges the 17-ref dead-assertion class into seven cards, and the round executed them as merged: `IMPL-9` (`IV-27`, `IV-31`, `IV-38`), `IMPL-11` (`IV-33`, `IV-34`, `IV-35`, `IV-36`), `IMPL-12` (`IV-22`, `IV-24`), `IMPL-17` (`IV-28`, `IV-37`), `IMPL-21` (`IV-23`, `IV-29`, `IV-30`), `IMPL-27` (`IV-25`, `IV-26`), `IMPL-29` (`IV-32`). No further merge was performed at execution time. `#IMPL-1` and `…-1905.md#IMPL-86` shared **one agent** by the plan's own instruction, because both write the same section of `impl-guide/SKILL.md`; that is a same-agent packing, not a card merge, and both keep their own identity and their own row.

## Card results

Every commit named below was read from `git log` and resolved with `git cat-file -e <sha>^{commit}`
before it was written here; none is typed from memory or from an agent's prose. Every card ref is
written out in full, because an abbreviation is not an identity the lossless checker can resolve.

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-1` | implemented | `91d161c`; strongest test `tests.test_runtime_execution_contract` (211 tests OK in the agent's combined run). The `#OP-01` reader moved from all five keys `0` to `{'reads_a_file_it_does_not_own': 1, 'measures_a_siblings_bytes': 2, 'extends_a_created_artifact': 1, 'same_agent_packing_rule': 2, 'fail_closed': 1}`; `#OP-02`'s `relation_fields` `0` → `10`. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-2` | implemented | `91d161c`; strongest test `tests.test_runtime_execution_contract::test_wave_dependency_reading_counts_the_1818_inversions` — 21 inverted occurrences over 20 distinct edges for `…-1818.md`, `()` for this guide, 11 asymmetric edges reported. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-3` | implemented | `91d161c`; strongest test `tests.test_outcome_review_achieved_contract` (12 tests). `#OP-03`'s reader `0` → `1`, and the reading in `outcome-review/SKILL.md` `### Step 6` is an executable block, compiled by `test_the_skill_carries_an_executable_reading_not_only_the_phrase`. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-4` | implemented | `eb6e39d`; strongest test `tests.test_lightweight_contract::GateRepetitionBoundTests`. The card's verbatim reader moved `{'gate_mentions': 15, 'repetition_bounds': 0}` → `{'gate_mentions': 23, 'repetition_bounds': 2}`; deleting the verdict sentence from **either** copy reddens, sub-tested per file. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-5` | implemented | `eb6e39d`; strongest test `tests.test_report_content_contract::WholeTreeReadingPreconditionTests` — `Final tests: unavailable` refused naming the missing whole-tree reading, a measurement commit outside its result commit refused with "nor an ancestor", and a red reading still admitted. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-6` | implemented | `eb6e39d`; strongest test `tests.test_worker_terminal_record::WaveGateExitStatusTests`, which drives the shipped CLI as a subprocess and asserts a non-zero exit naming the worker at fault. The **gate** arm of the card's either/or was taken and `start-impl/SKILL.md` step 6 now carries the invocation. This report's own `Worker terminal receipts` row records that the round did not then use it. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-7` | implemented | `bd95d03`; strongest test the floor itself — `python3 -m coverage report --include='references/finding_guard.py' --fail-under=91` exits 0 at **93%** on the integration run, against 90% and exit 2 at `16aa807`. The card's stated coverage route was overtaken by `#IMPL-8`'s removal branch; see `## Deviations from plan` item 5. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-8` | implemented | `bd95d03`; strongest test `tests.test_finding_guard::test_the_retention_boundary_is_gone_and_nothing_is_deferred` plus `test_moving_a_committed_artifact_under_archive_is_refused`. **Removal** branch taken, with the measurement that forced it: the alternative branch's own operator instruction (`git mv` a closed cohort under `archive/`) is refused by this module's immutability guard, so it could never be carried out. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-9` | implemented | `bd95d03`; strongest test `tests.test_finding_guard::ClosedSideListingTests` and `tests.test_review_cycle_phase_contract::test_the_digest_is_compared_against_a_reconstruction_not_the_open_set` (185 tests OK). All three refs' mutations return `mutated_exit=1`; `IV-31`'s **published** recipe was measured inert (0 occurrences in the file) and the intended mutation run instead — see `## Deviations from plan` item 6. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-10` | implemented | `bd95d03`; strongest test `tests.test_review_cycle_phase_contract::ContractShapeTests::test_the_emitting_skill_prints_the_same_bounded_o_n_as_the_machine`, five mutations all feeding one predicate. `grep -c cardinality review-cycle/SKILL.md` `0` → `3`; `grep -n 'exact O(n)'` returns nothing. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-11` | implemented | `92c5e95`; strongest test `tests.test_scratch_workspace_contract` (81 tests OK) with `tests.test_probe_runner` (137 tests OK). Four `Read how` mutations each return `mutated_exit` non-zero; **no production code changed at all**, so the two coverage floors this card owes could only rise, and both exit 0 on the integration run. `IV-34`'s mutation already reddened at the base — see `## Deviations from plan` item 7. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-12` | implemented | `9bfdaf5`; strongest test `tests.test_node_runtime_contract` with `tests.test_session_learnings_invocation_contract` (40 tests OK, was 36). `IV-22`'s recorded reader **raised** at the base (`ValueError: substring not found` on a heading renamed at `09cab31`) and now returns `{'lenses': 8, 'launch_rung_vocabulary': 15}`; `IV-24`'s reader is now `sorted(SUPPORTED_NODE_MAJORS)` itself, so the reading and the assertion cannot disagree. Four managed probes, all `match`. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-13` | implemented | `64b822b`; strongest test `tests.test_dependency_contract` — `Ran 21 tests`, `FAILED (failures=1)` with `DEV_DEPENDENCY_MISMATCH: ruff is pinned to 0.16.0 but 0.16.2 is installed; coverage is pinned to 7.15.2 but 7.15.4 is installed` at the base, `Ran 21 tests`, `OK`, exit 0 after. **Reconcile** route taken, not waive; `pyproject.toml` alone changed. This is one of the two red modules the guide's own baseline recorded, now green. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-14` | implemented | `c466267`; strongest test `tests.test_falsifiable_card_contract` (89 tests OK). Corpus sweep behind `CORPUS_DEFECTS`: **982 `Read how` cells, 621 command-shaped, 32 unparseable across 18 files**, recorded by equality so a stale entry fails as loudly as a new defect. Six mutations, six `match`. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-15` | implemented | `5c1a5d3`; strongest test `tests.test_report_content_contract::GateScopeDeclarationTests`. The headline measurement: the report-reader half of the staged-role gate falls **151.4 s / 252 tests → 18.2 s / 192 tests**, and the whole staged-role gate end to end **≈261 s → 123.1 s**, driven exactly as `CLAUDE.md` documents it. The whole-tree gate still runs the module whole, at 258 tests. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-16` | implemented | `5c1a5d3`; strongest test `tests.test_lifecycle_gate_dispatch::test_a_mixed_role_staged_set_is_refused_before_any_subprocess`, which asserts the runner recorded `[]` calls, plus `test_a_real_mixed_role_index_is_refused_by_the_cli` driving `main()` over a real three-role fixture index to exit 1. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-17` | implemented | `5c1a5d3`; strongest test `tests.test_report_content_contract::InstalledToolkitRecipeSweepTests`. `unresolved_recipes` now reads the preceding **sentence**, not the preceding line: the residue is unchanged at 10 rows (no false positive added) while the card's own soft-wrapped mutation is found by the sentence reader and missed by the line reader. Each frozen row now carries a class and a revisit condition a test re-reads. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-18` | implemented | `1891d2b`; strongest test `tests.test_runtime_execution_contract::test_delegated_returned_values_are_a_claim_set_never_evidence`. Reader `0` → `1`. The `## Delegated execution` section did not exist and was created — `## Deviations from plan` item 8. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-19` | implemented | `1891d2b`; strongest test `tests.test_lightweight_contract::test_a_delegated_launch_omitting_the_pinned_sandbox_is_not_granted`, which **constructs** three launch strings from the live grant's own tokens and runs them through a prefix matcher. `--sandbox read-only` is pinned at `references/runtime-execution.md:329`; `grep -c "/Users/" .claude/settings.json` → 0. Nothing outside the repository was read or written. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-20` | implemented | `1891d2b`; strongest test `tests.test_runtime_execution_contract::test_the_no_baseline_statement_is_admitted_and_is_not_a_baseline`. Reader reports **0** `unavailable` cells; the block falls **1,456 B at `c466267` → 893 B at `b5231ba`**, −563 B, each figure named with the commit it belongs to. Four pre-existing table-shape tests were re-pointed at a synthetic fixture rather than being silently voided. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-21` | implemented | `5f8e597`; strongest test `tests.test_runtime_execution_contract::test_isolated_workspace_carries_the_agent_facing_recovery_block` (204 tests), with `tests.test_brain_memory_contract` (54) and `tests.test_naming_ceiling_contract` (4). All three refs moved from an **empty** reddened set under their destroying mutation to a named test. The adversarial finding this card produced about `IV-23`'s own recipe is `## Findings this round produced that no card ordered`, item 1. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-22` | implemented | `8eed36e`; strongest test `python3 references/finding_guard.py check --root . --base HEAD` exit 0 with the report staged, plus the guard's own refusal of a `landed` row missing any tail cell, measured three times on the real report. The `report-sweep-cost` reader moved `2` → `0`. `Delivery commit` `e8beaf8` was read from Git (`git rev-parse e8beaf8` → `e8beaf898595b865287fb85639d801a4c7be5c59`) rather than typed. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-23` | implemented | `8eed36e` — **and this is the round's one card with an unmet DoD bullet; it is not complete.** DoD 2 (no `### IMPL-86` heading in this guide, no card citing `…-1850…#OP-01` as a `**Source:**`) and DoD 3 (`finding_guard.py check` exit 0) are met. **DoD bullet 1 is NOT met at the moment this row is written**: the card's own reader, which I re-ran myself at the result commit — `python3 references/finding_guard.py open --root . 2>/dev/null > /tmp/open.txt; grep 'not attempted' /tmp/open.txt > /tmp/na.txt; grep -c critical /tmp/na.txt` — returns **1**, namely `docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01`, planned as `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86`. The row it returns names that guide, that card and `not attempted` verbatim. The card's own delivered artifact — one decision row naming `…-1905.md` as the head — exists in `docs/audits/operator-decisions-20260904-0055.md`, which is why the outcome word is `implemented` and not `failed`; the vocabulary the guard admits here is `implemented / failed / skipped / blocked` and carries no `partial`, so the shortfall is carried by this cell, by `Total cards` above, by `## Deviations from plan` item 4 and by the Handoff `State: partial`. **The verifier must re-run that reader against the tree this report is committed on**, because this report's citation of `…-1905.md#IMPL-86` in `## Card results` is what supplies the missing attempt — and the verifier, not this report, is what may say the bullet closed. That mechanism was checked rather than asserted: I re-ran the same reader a second time with **this report staged by exact path**, and it returns **0** critical not-attempted rows, with the finding's own row in that listing now reading state `not verified`, severity `critical`, and evidence `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-impl-report-20260904-0152.md:implemented` — this exact report. Both readings are recorded — `1` on the tree before this report existed, `0` on the tree it is committed on — and neither is offered as the closure, which is the verifier's to record. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-24` | implemented | `6c9dc4f` with the decisions row at `8eed36e`; strongest test `tests.test_skill_behaviour::test_every_ceiling_clears_the_floor_its_own_headroom_rule_states` (261 tests OK). **Restate the rule** route taken, not re-derive the ceilings, with the reason recorded in the fixture and the report: re-deriving downward would silently undo the operator raise at `3d8e8bf41315e982275491d0a9783c9a8934fe39`. `headroom_rule_defects` returns `[]`; clearance over the floor is review 55,000 / delivery 69,000 / experience 5,000 / design 0 / memory 23,000 B. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-25` | implemented | `6c9dc4f` with the ledger re-record at `94442c6`; strongest test `tests.test_skill_behaviour` — a family's `previous_ceiling_bytes` set back to the stale copy now fails naming that family and both numbers. The defect was structural, not three wrong numbers: `successor_ceiling_commit` now reads the ceiling from the **base commit's own fixture** through `git show` instead of from the predecessor's copy. `dc65288b0b74ebec82b4111d2c9256b99dd17fd0` is the receipt's real base, identified because its fixture's `measured_max_bytes` are byte-exactly the receipt's own `previous_measured_max_bytes`. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-26` | implemented | `44f04ba`; strongest test the readers themselves, each run verbatim before commit — `gh auth refresh` 1 → 2 artifacts, `danger-full-access` 1 → 2, `implemented twice` 0 → 1. Three `OP-nn` rows in `docs/audits/operator-findings-20260904-0055-open-operator-decisions.md`, each with its question, blast radius and one row per option. **No option was chosen and no decision row was written**, which is why the open set rose 179 → 182 inside the round and is correct behaviour under the loop's defer-every-operator-decision rule, not drift. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-27` | implemented | `6c9dc4f`, `94442c6` and `8eed36e`; strongest test `tests.test_skill_behaviour` — `OK (skipped=1)` → `OK` over 261 tests with `skipped=0`, and the four deliberately-wrong `mandated_delivery_round` records each name themselves in exactly one defect. Live figures re-derived at `710ceca994d0dc6306545db5d4f757a35794c357`: chain `impl-guide → start-impl → impl-verify → outcome-review`, `chain_length` 4, `mandatory_path_bytes` **608,174**, `distinct_bytes` **303,700**; the guide's 590,434 / 292,701 were **not** reused because waves 1–3 moved both. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-28` | implemented | `6c9dc4f` with the decision row at `8eed36e`; strongest test `tests.test_project_context_contract` — `AssertionError: 61110 not less than 60292` at the base, **23 tests OK** after. **Re-record with the derivation** route taken: `learn-project/SKILL.md` is byte-identical to `4836089`, and the whole 3,130 B of growth is three shared references it reads and does not own, every byte of it rule text other cards of this round were commissioned to add — so trimming would have deleted delivered work. New figure derived under the repository's own published rule: 61,110 × 1.10 = 67,221.0, rounded up to **68,000 B**. This is the second of the two red modules the guide's baseline recorded, now green. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-29` | implemented | `6c9dc4f` with the decisions row at `8eed36e`; strongest test `tests.test_falsifiable_card_contract::OpenSetDoDBulletTests` and `open_set_dod_defects`. Measured: `grep -c probe-baseline-per-batch` over the open set at `5f8e597` returns **0** — `…-1818.md#IMPL-9` bullet 4 required a ref that `…-1244.md#IMPL-1` had already closed `verified` before this guide's base, so the bullet was false the moment its card started. The admissible replacement (the text half alone) is named. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-30` | implemented | `575ebff`; strongest test `tests.test_version_consistency::test_every_gate_document_publishes_the_live_payload_target` (33 tests OK). All three gate documents moved from `target: 33,000 bytes` to `37,000`, derived from `TARGET_BYTES` rather than from a literal, and the raise is now named by its commit `18ede85` (read with `git log -S "TARGET_BYTES = 37_000"`, resolves under `git cat-file -e`) instead of by `IMPL-28`, which raised the **previous** value. Both cited inputs of the derivation comment re-measured at `8eed36e`: `start-impl` 33,596 B → **36,298 B**, delivery headroom 9,224 B → **85,931 B**. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-31` | implemented | `575ebff`; strongest test `tests.test_version_consistency::test_the_context_ledger_agrees_with_the_budget_fixture`, which binds each named family's maximum, its ceiling **and** the raise commit the fixture's own `headroom_rule` names. Six stale figures were removed rather than relabelled, and the paragraph now publishes `review` 144,350 / 214,000 B and `delivery` 169,069 / 255,000 B. |
| `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-32` | implemented | `575ebff`; strongest test `tests.test_version_consistency` — reverting the `AGENTS.md` fence alone reddens with `quality-gate block copies disagree: AGENTS.md, CLAUDE.md, README.md are not byte-identical`. Measured on this host, twice, exactly as the finding says: `PYTHONPATH= VIRTUAL_ENV= python3 references/finding_guard.py check --root . --base HEAD` → `markdown-it-py is required and could not be imported`, exit 1; ambient → exit 0. The published line is now conditional in all three copies, byte-identical, and the published sequence was run verbatim as a positive probe and its unconditional form as a negative one. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86` | implemented | `91d161c` — the same commit as `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-1`, by the v6 guide's own same-agent instruction; its subject's second half ("and make tier an agent property") **is** this card. Strongest test `tests.test_runtime_execution_contract` — 199 tests OK in the module's own run, 211 in the agent's combined run, and 204 at wave 3's later base. The card's own verbatim reader moved `{'mixed_tier_wave_encodings_tried': 3, 'accepted_by_the_reader': 0}` → `3 of 3`. Executed from **its own guide**; not re-planned, re-minted or folded into the v6 lineage, exactly as `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-23`'s `What to do` requires. Bullet 4 was read as two rules and the interpretation is `## Deviations from plan` item 9. |

## Card walk

Every row below is a change that was **applied, run and restored** by that card's own worker, with
the result the run actually produced, transcribed from that worker's preserved note under
`/Users/botmateusz/claude-evidence/round2-loop/`. Rows the preserved notes do not carry are absent
and a missing row is a skipped walk; `## Deviations from plan` item 10 states which cards that
touches and why.

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `same-agent sentence` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-1` | `tests.test_runtime_execution_contract::test_the_same_agent_and_fail_closed_sentences_are_load_bearing` | delete the same-agent sentence from Step 4 | `match` — exit 1, `FAILED (failures=3, errors=1)`, three named tests; restored byte-identically (`assert target.read_text() == text`) |
| `fail-closed sentence` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-1` | same test | delete the fail-closed sentence | `match` — exit 1, `FAILED (failures=2, errors=1)`, same three names; restored byte-identically |
| `wave-2 relation field` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-1` | `test_the_emitted_plan_names_the_relation_that_forced_each_ordering` | `- Relation forced by:` → `- Ordering note:` on wave 2 | `match` — exit 1, that test reddened |
| `wave-3 relation field` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-1` | same test | same substitution on wave 3 | `match` — exit 1, same test |
| `first relation assertion` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-1` | the assertion as first drafted | `assertGreaterEqual(count, 2)` under a single-occurrence deletion | **`green-control`** — survived the mutation. Caught by the worker, replaced with a per-ordered-wave assertion, and re-measured red **before** the card was reported. Not a pass. |
| `Blocks: half of the graph` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-2` | `test_wave_dependency_reading_counts_the_1818_inversions`, `test_a_blocks_only_inversion_is_one_defect_naming_both_cards` | drop the `- Blocks:` half of the dependency reading | `match` — exit 1, both reddened; restored |
| `blocks-only inversion` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-2` | `test_a_blocks_only_inversion_is_one_defect_naming_both_cards` | synthetic guide where only `Blocks:` shows the inversion | `match` — `inverted_occurrences == ()`, `inverted_edges == (("IMPL-12", "IMPL-9"),)`, one defect naming both IDs |
| `none / nothing / same wave` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-2` | `test_none_and_nothing_declare_no_edge_and_one_wave_is_no_inversion` | `Blocked by: none` / `Blocks: nothing`, then wave 2 rewritten to wave 1 | `match` — `defects == ()`, `inverted_edges == ()` |
| `unmeasurable branch` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-3` | `test_deleting_the_unmeasurable_branch_reddens_instead_of_reading_zero`, `test_a_tagless_round_is_unmeasurable_and_names_the_absent_tags` | delete the `unmeasurable` sentence from `outcome-review/SKILL.md` Step 6 | `match` — exit 1, both reddened; the mutated skill degrades to `"0"` and the test asserts that differs from the live answer |
| `verdict sentence, per file` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-4` | `test_deleting_the_verdict_sentence_from_either_copy_reddens` | delete the verdict-of-record sentence from each copy in turn | `match` — sub-tested per file, each requiring the defect naming *that* file |
| `breadth permission` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-4` | `test_narrowing_breadth_reddens_the_permission` | "a worker may run a module outside its named file set in that one pass" → "run only the modules its named file set lists" | `match` — permission defect raised |
| `licensing clause` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-4` | `test_the_licensing_clause_is_what_admits_a_second_run` | "after a change that could alter the result" → "under no circumstances", per file | `match` — licence defect raised per file |
| `unavailable final reading` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-5` | `test_unavailable_is_refused_naming_the_missing_reading` | fixture report recording `Final tests: unavailable` | `match` — exactly one error, containing `Final tests` and "whole-tree reading"; the same report admitted once dated |
| `measurement commit not an ancestor` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-5` | `test_a_measurement_commit_outside_the_result_is_refused` | a real two-commit disposable repository, `later` measured against `base` | `match` — refused with "nor an ancestor"; the reverse direction admitted |
| `red reading still admissible` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-5` | `test_a_red_reading_stays_admissible` | `2392 (2 failed), exit 1, measured at …` | `match` — no error raised |
| `missing terminal record` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-6` | `WaveGateExitStatusTests::test_removing_either_record_fails_the_gate_and_names_that_worker` | remove each of two workers' records in turn from a synthetic wave | `match` — non-zero return code, "missing terminal worker receipt", the worker's own name on stderr, sub-tested per worker |
| `duplicate terminal record` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-6` | `test_a_duplicate_record_is_refused_naming_the_worker` | duplicate `worker:alpha` | `match` — non-zero exit, "duplicate terminal worker receipt", `worker:alpha` named |
| `still-live record` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-6` | `test_a_still_live_record_is_refused_and_a_terminated_one_admitted` | `terminal_state: running` | `match` — non-zero naming "still-live"; unchanged the same wave exits 0 |
| `archive move refused` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-8` | `test_moving_a_committed_artifact_under_archive_is_refused` | `git mv docs/audits/review.md docs/audits/archive/review.md`, committed, clean status | `match` — `docs/audits/review.md: committed lifecycle artifact is immutable; write a new file`. This is the measurement that forced the removal branch. |
| `distinct-day count (closure side)` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-9` | `tests.test_finding_guard.ClosedSideListingTests` | `len(set(dated))` → `len(dated)`, the card's verbatim recipe | `match` — `mutated_exit=1` (was 0 at emission), failing on `closed on 1 distinct days` vs `2` |
| `distinct-day count (emission side)` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-9` | same class | replace **only** `f"emitted on {len(set(dated))} distinct days"` | `match` — `mutated_exit=1`; proves the emission site is independently falsifiable, which the published two-site mutation could not |
| `published IV-31 recipe` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-9` | `tests.test_review_cycle_phase_contract` | the card's verbatim literal `reconstructed = (stored_open - left) \| entered` | **`refused`** — the literal occurs **0** times in the file (the real line is `… - exact_snapshot.left) \| exact_snapshot.entered`, 1 occurrence), so the recorded `mutated_exit=0` measured a no-op. Counts printed and recorded rather than the recipe's result being reported as evidence. |
| `IV-31 intended mutation` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-9` | `test_the_digest_is_compared_against_a_reconstruction_not_the_open_set` | `reconstructed = exact_snapshot.open_set` against the real line | `match` — `mutated_exit=1`; restored, module green at `Ran 185 tests … OK` |
| `not checked, second vocabulary` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-9` | `test_the_staged_blob_parser_admits_every_verification_outcome_word` | delete `not checked` from `_artifact_from_text` | `match` — `mutated_exit=1` |
| `not checked, first vocabulary` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-9` | four named tests | delete `not checked` from `parse_artifact` | `match` — `mutated_exit=1`, four tests reddened; the edge case asks for **either** vocabulary and both hold |
| `five O(n) mutations` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-10` | `test_the_emitting_skill_prints_the_same_bounded_o_n_as_the_machine` | skill instruction, ledger heading, machine field, `left(n)`, `entered(n)` — five, each into one predicate | `match` — all five make the predicate false; mutations 4 and 5 are scoped to the exact-identity sentence, not to the file's first occurrence |
| `first O(n) control draft` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-10` | the control as first drafted | mutation 3 (machine field reverted to a literal enumeration) | **`green-control`** — the first draft searched the whole document and **passed**. Caught by an unrelated probe run and rewritten to slice each document's O(n)-specific text before the card was reported. Not a pass. |
| `E1 / S1 temp rungs` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-11` | `test_the_tmp_rung_alone_decides_the_effective_temporary_root`, `test_the_temp_rung_alone_decides_the_effective_temporary_root` | `os.environ.get("TMP")` → `None` and `os.environ.get("TEMP")` → `None` | `match` — `mutated_exit=1`, `FAILED (failures=2)`, both new tests named |
| `E2 lease is None` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-11` | `test_registry_lock_holders_names_leases_or_refuses_to_claim` | `lease is None` → `False`, first occurrence, the card's verbatim recipe | `match` — `mutated_exit=1`, `FAILED (failures=1, errors=1)` — **and it already did so at the base**, because the first textual occurrence is `_registry_lock_holders` at `:916`, not the `issues` term at `:2970`. See `## Deviations from plan` item 7. |
| `E3 duplicate spec` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-11` | `test_a_spec_also_derived_from_the_diff_is_declared_exactly_once` | `if path not in declared_specs` → `if True` | `match` — `AssertionError: 'dual-spec.json: no probes specified' not found in '…spec and overlay paths must be declared exactly once'` |
| `S2 three mutations, restore` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-11` | `tests.test_scratch_workspace_contract` | the three `scratch_workspace.py` mutations, applied and restored one at a time | `match` — exit 1 each; `git status --porcelain` afterwards listed only the two intended test files |
| `S3 owner directory access` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-11` | `test_owner_directory_access_is_restored_on_directories_alone` | `os.chmod(candidate, restored, follow_symlinks=follow)` → `pass` | `match` — `AssertionError: 320 != 448 : …/lease kept a mode its own owner cannot clean`. This is the half `IV-34` names that genuinely had no test. |
| `IV-35 first occurrence` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-11` | `test_reclaiming_the_last_lease_removes_the_now_empty_repository_root` | `_empty_parent_if_safe(root)` → `None`, first occurrence | `match` — `mutated_exit=1`. The first occurrence is `_reclaim_missing_stale_path` at `:1263`, not the site the card's prose names, so the new test asserts **both** sites in one case. |
| `P1 heading rename` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-12` | `test_source_reading_exposes_eighth_lens_and_heading`, `test_the_located_lens_heading_is_the_pinned_one` | `## The eight lenses and the holistic pass` → `## The eight lenses, reworded` | `match` (managed probe) — those two reddened and the reading-equality test stayed green, so the number did not move under the rename |
| `P4 symbol rename` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-12` | `test_the_published_reader_symbol_is_exported_and_returns_integers` | `def lens_section_metrics(` → `def lens_section_metrics_renamed(` | `match` (managed probe) — exactly two tests reddened |
| `P3 skip instead of fail` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-12` | `test_the_unsupported_major_path_fails_rather_than_skips` | `raise AssertionError(` → `raise unittest.SkipTest(` | `match` (managed probe) — the module failed rather than printing `OK (skipped=3)` |
| `P2 narrowed frozenset` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-12` | `test_the_supported_set_equals_the_named_constants_it_is_built_from` | drop `CURRENT_RELEASE_REQUIRED_NODE_MAJOR` from the `frozenset` | `match` (managed probe) — reader printed `[22, 24]`; test failed with `Lists differ: [22, 24] != [22, 24, 26] … constants {…: 26}` |
| `reader identity` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-12` | — | the corrected reader **is** `sorted(N.SUPPORTED_NODE_MAJORS)` | **`cited, not covered`** — an identity has no falsifying change; the movement half is measured by `P2` above. Not claimed as a runner verdict. |
| `E3 pin without tool` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-13` | `tests.test_dependency_contract` | `"ruff==0.16.2"` → `"ruff==0.16.1"` | `match` — `FAILED (failures=1)`, exit 1, `DEV_DEPENDENCY_MISMATCH: ruff is pinned to 0.16.1 but 0.16.2 is installed`; restored and verified byte-exact by SHA-256 (`e2d0511f…` before and after) |
| `vacuous pin list` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-13` | `tests.test_dependency_contract` | the four-entry `dev = [...]` → `dev = []` | `match` — exit 1, `the manifest-derived dev dependency subject set is empty; there is no toolchain contract to check`. Deleting the pins reddens rather than reading clean. |
| `E1 / E2 / S1 waiver arm` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-13` | — | — | **`skipped`** — route-conditional. All three constrain the waiver arm of an explicit either/or; route A (reconcile) was taken, so no waiver artifact exists to make missing, expire or malform. Recorded as not applicable, never as passes. |
| `E3 runs-at-all sentence` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-14` | `test_the_reading_must_run_at_all_before_the_row_is_committed` | `the reading **runs at all**` → `the reading works` | `match` — that test only |
| `stray quote swallowed` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-14` | `test_the_reader_refuses_the_stray_quote_inside_the_filename`, `test_every_committed_command_shaped_reading_parses` | `read_how_defect` swallows the `shlex` `ValueError` (`return None`) | `match` — both, exactly as predicted |
| `manual-observation gate` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-14` | `test_a_named_manual_observation_is_admitted_unchanged` + the sweep | drop the `READ_HOW_COMMAND_HEADS` gate from `read_how_command` | `match` — both |
| `subject-does-not-exist` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-14` | `test_a_command_whose_subject_does_not_exist_yet_is_admitted` + the sweep | refuse any argv token containing `/` that does not exist on disk | `match` — both |
| `corpus ceiling equality` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-14` | `test_every_committed_command_shaped_reading_parses` | `CORPUS_DEFECTS["docs/audits/code-review-report-v12.md"]` `2` → `3` | `match` — that test only; the entries are asserted by **equality**, so a stale entry fails as loudly as a new defect |
| `always-defective reader` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-14` | four tests | `read_how_defect` returns `"always defective"` before any parsing | `match` — four tests, exactly the predicted set |
| `P1 undeclared gate scope` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-15` | `GateScopeDeclarationTests::test_every_test_declares_exactly_one_gate_class` | remove one test's `@gate_scope` declaration | `match` — exit 1 naming `test_the_evidence_predicate_reads_shape_not_keyword`; the whole-tree selection grows 66 → 67 while staged still contains it — **both** gates, never neither |
| `P2 staged reader moved` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-15` | `CanonicalProbePayloadEvidenceTests::test_staged_reader_barriers_cannot_join_probe_table_lines` | move a real staged-blob reader to `WHOLE_TREE_SCOPE` | `match` — exit 1 |
| `P6 env selector removed` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-15` | `tests.test_lifecycle_gate_dispatch` | remove the report reader's frozen `env` selector | `match` — exit 1 |
| `P5 mixed-role refusal` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-16` | `tests.test_lifecycle_gate_dispatch` | disable the mixed-role refusal in `dispatch_plan` | `match` — exit 1 |
| `P3 from_file disjunct` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-17` | `BasicRegexAlternationInExpectedEffectsTests` | remove the `from_file` disjunct | `match` — exit 1, `FAILED (failures=2)`, both long-form subtests |
| `P3 first attempt` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-17` | same | same payload, first run | **`refused`** — read exit 0, a **non-measurement**: the payload matched twice because a comment the worker had written quoted the source line verbatim, so `str.replace(…, 1)` never touched the code. The comment was reworded — noting it would also have made the finding's own `Read how` ambiguous — and the probe re-run to the row above. |
| `P4 soft-wrapped recipe` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-17` | `InstalledToolkitRecipeSweepTests` | strip `<resolved-toolkit>/` from the soft-wrapped recipe in `outcome-review/SKILL.md` | `match` — exit 1; found by the sentence reader, missed by the line reader |
| `P7 narrow the window back` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-17` | same | narrow the recipe window back to the preceding line | `match` — exit 1 |
| `A claim-set sentence` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-18` | `test_delegated_returned_values_are_a_claim_set_never_evidence` | neuter the claim-set sentence | `match` — exit 1, that test plus two siblings sharing the section guard |
| `B rung rule` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-18` | `test_a_delegated_card_report_cites_the_records_that_prove_its_rung` | `the model and effort **that record actually carries**` → `… the plan requested` | `match` — exit 1, the rung rule's own test; row A's claim-set test **stayed green**, which is what makes the two separately guarded |
| `B first attempt` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-18` | same | same phrase as a literal string | **`refused`** — asserted 0 occurrences and did not apply, so the `exit=0` it printed measured nothing. The phrase is soft-wrapped across two source lines; re-run with a whitespace-normalized replacement, which is the row above. |
| `D sandbox pin` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-19` | `test_the_delegated_launch_contract_pins_one_exact_sandbox_value` | `pins its sandbox explicitly as \`--sandbox read-only\`` → `chooses a sandbox` | `match` — exit 1 (+2 siblings sharing the section guard) |
| `E grant reduced` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-19` | `test_the_delegated_grant_pins_a_sandbox_and_carries_no_absolute_path`, `test_a_delegated_launch_omitting_the_pinned_sandbox_is_not_granted` | grant reduced to `Bash(codex exec --cd .*)` in `.claude/settings.json` | `match` — exit 1, both |
| `C all-unavailable baseline` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-20` | `test_the_delegation_baseline_is_recorded_and_well_formed`, `test_the_no_baseline_statement_is_admitted_and_is_not_a_baseline` | restore an all-`unavailable` table into the baseline block | `match` — exit 1, both |
| `IV-23 clean-ancestor branch` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-21` | `test_isolated_workspace_carries_the_agent_facing_recovery_block` | `report the new HEAD, and **proceed** —` → `… **halt** —` in the recovery block | `match` — before the fix the reddened set was **empty** (`Ran 204 tests … OK`, exit 0); after, exactly that one test, and its message names the ff-only sentence. The block's second, unrelated `proceed` is present on disk during the mutated run and no longer satisfies the guard. |
| `IV-29 obligation clause` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-21` | `test_the_schema_no_longer_makes_headings_only_the_over_bound_read` | delete `, and say in the output which sections were read and which were skipped —`, keeping the em-dash rationale | `match` — before the fix, empty reddened set (`Ran 3 tests … OK`); after, exit 1 naming that test |
| `IV-30 M3a hop-cost sentence` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-21` | `test_each_minting_skill_states_its_own_hop_cost` | delete the hop-cost sentence from `impl-guide/SKILL.md` | `match` — before the fix, M3a **and** M3c together left the module green (empty reddened set, `Ran 4 tests … OK`); after, M3a alone reddens that test's `impl-guide/SKILL.md` subTest |
| `IV-30 M3c ceiling claim` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-21` | `test_every_naming_document_states_the_derived_write_ceiling` | `The ceiling a write actually gets is **229 bytes** per basename` → `… is smaller per basename` | `match` — after the fix, M3c alone reddens that test's `references/review-lifecycle.md` subTest, with the `(229 - 209) // 25` arithmetic still present on disk |
| `IV-30 2255 probe` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-21` | `test_each_minting_skill_states_its_own_hop_cost`, `test_every_naming_document_states_the_derivation` | `` `NAME_MAX` 255 minus `` → `` `NAME_MAX` 2255 minus ``, stacked on M3a | `match` — exit 1; `2255` does not accidentally satisfy the check, which is the DoD's own clause |
| `landed row missing a tail cell` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-22` | `finding_guard.py check` | each of the three mandatory tail cells emptied in turn on the real report | `match` — exit 1 all three times, `row is landed and needs three more cells — delivery commit, read how, value at decision`. The message names all three fields rather than the one emptied; that is the guard's own wording and it is still a refusal by name. |
| `both guides as heads` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-23` | — | — | **`unnameable`** — the record is prose in a decisions report and no reader parses "the head" as a field, so no falsifying change can be named. Repeated in `## Deviations from plan` item 4, as the format requires. |
| `ratio violating the stated rule` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-24` | `test_every_ceiling_clears_the_floor_its_own_headroom_rule_states` | `families.review.ceiling_bytes` 214000 → 158000 | `match` — exit 1, that test plus three siblings; the first message names `review` and both numbers |
| `rule restated as equality` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-24` | `test_restating_the_rule_as_an_equality_reddens_the_reader` | `headroom_rule` set back to the equality form | `match` — in-process; the defect is asserted present, so a green control is absent by construction |
| `stale previous_ceiling_bytes` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-25` | `tests.test_skill_behaviour` | `families.review.flow_speed_remeasurement.previous_ceiling_bytes` 124000 → 115000 | `match` — exit 1, `review: successor records 115000 as the ceiling before it, but the fixture at dc65288 records 124000` |
| `unresolvable measured_at_commit` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-25` | same | `measured_at_commit` → a 40-zero SHA | `match` — exit 1, `measured_at_commit names 0000000, which does not resolve in this repository` |
| `already-answered question` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-26` | — | checked against the open set before filing | **`cited, not covered`** — two independent mechanisms hold it: the pre-filing counts (1 / 1 / 0) and `operator-findings-20260903-2154`'s own explicit refusal to mint a second identity for `#IV-07`. No runner verdict claimed. |
| `stale chain_length` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-27` | `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` | `mandated_delivery_round.chain_length` 4 → 3 | `match` — exit 1, exactly that test, defect naming `mandated_delivery_round.chain_length` |
| `trim route` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-28` | — | — | **`skipped`** — route-conditional and recorded as such: no reference was trimmed, so the card's trim-route falsifying case has no subject. The three routes are alternatives and the trim route was rejected with its reason. |
| `closed ref in a DoD` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-29` | `open_set_dod_defects` | fixture DoD text naming a ref closed at the base, and the open direction | `match` — one defect / none, both directions asserted |
| `base-commit sentence` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-29` | `OpenSetDoDBulletTests` | remove the sentence from a copy of `references/review-lifecycle.md` | `match` |
| `TARGET_BYTES moved alone` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-30` | `test_every_gate_document_publishes_the_live_payload_target` | `TARGET_BYTES = 37_000` → `38_000` | `match` — exit 1, `CLAUDE.md: its budget region publishes target 37,000 bytes while TARGET_BYTES is 38,000` (+2 sibling mutation tests) |
| `one document left behind` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-30` | `test_a_document_left_at_the_old_payload_target_is_detected` | temp tree, `37,000 bytes` → `33,000 bytes` in `AGENTS.md` only | `match` — defect set `== {AGENTS.md}`, message carries both figures |
| `document publishing no figure` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-30` | `test_a_document_publishing_no_payload_target_is_detected` | temp tree, README's figure replaced with prose | `match` — defect set `== {README.md}` |
| `fixture ceiling moved alone` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-31` | `test_the_context_ledger_agrees_with_the_budget_fixture` | `"ceiling_bytes": 214000` → `215000` | `match` — exit 1, `` CLAUDE.md: `review` ceiling 214,000 B, fixture 215,000 B `` |
| `raise commit zeroed` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-31` | `test_a_ledger_naming_another_raise_commit_is_detected` | temp tree, the SHA in `CLAUDE.md` zeroed | `match` — `it names ceiling-raise commit 0000000, which the fixture's headroom_rule does not` |
| `one fence copy reverted` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-32` | `tests.test_version_consistency` | `AGENTS.md` fence reverted to the unconditional line | `match` — exit 1, `quality-gate block copies disagree: AGENTS.md, CLAUDE.md, README.md are not byte-identical` plus the per-document precondition assertion |
| `published sequence runs here` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-32` | `/tmp/impl32_probe.sh` | none (positive probe) | `match` — `cleared_import=FAILED -> restoring`, `post_step_import=ok`, `guard_exit=0` |
| `unconditional form still breaks` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-32` | `/tmp/impl32_control.sh` | none (negative probe) | `match` — `markdown-it-py is required and could not be imported`, exit 1 |
| `mixed-tier wave cell` | `…-1905.md#IMPL-86` | `test_a_wave_carries_its_agent_tiers_in_agent_order`, `test_a_wave_cell_out_of_agent_order_is_a_plan_defect` | revert the wave cell reader to `single_named_value` | `match` — exit 1, both |
| `ordered subsequence` | `…-1905.md#IMPL-86` | `test_a_wave_cell_out_of_agent_order_is_a_plan_defect` | replace the ordered-subsequence check with a set-subset check | `match` — exit 1 |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|
| `P1` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-12` | `session-learnings/SKILL.md` | `probe-payload:v1:eyJhZnRlciI6IlxuIiwiYmVmb3JlIjoiIyMgVGhlIGVpZ2h0IGxlbnNlcyIsIm5ldyI6IiwgcmV3b3JkZWQiLCJvbGQiOiIgYW5kIHRoZSBob2xpc3RpYyBwYXNzIiwidGFyZ2V0Ijoic2Vzc2lvbi1sZWFybmluZ3MvU0tJTEwubWQifQ` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_7594c32a-fe9-5 --ref df55cf578ab10ca0eca7d294135723db995749d6 --owner worker:F-node-recorded-readers --spec probe-impl-12.json --max-live-owners 4 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 900 --json` | match | `test_source_reading_exposes_eighth_lens_and_heading`, `test_the_located_lens_heading_is_the_pinned_one` |
| `P2` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-12` | `tests/node_runtime.py` | `probe-payload:v1:eyJhZnRlciI6IiIsImJlZm9yZSI6IiAgICAgICAgQUNUSVZFX0xUU19SRVFVSVJFRF9OT0RFX01BSk9SLFxuIiwibmV3IjoiIiwib2xkIjoiICAgICAgICBDVVJSRU5UX1JFTEVBU0VfUkVRVUlSRURfTk9ERV9NQUpPUixcbiIsInRhcmdldCI6InRlc3RzL25vZGVfcnVudGltZS5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_7594c32a-fe9-5 --ref df55cf578ab10ca0eca7d294135723db995749d6 --owner worker:F-node-recorded-readers --spec probe-impl-12.json --max-live-owners 4 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 900 --json` | match | `test_the_supported_set_equals_the_named_constants_it_is_built_from` |
| `P3` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-12` | `tests/node_runtime.py` | `probe-payload:v1:eyJhZnRlciI6IihcbiIsImJlZm9yZSI6IiAgICAgICAgcmFpc2UgIiwibmV3IjoidW5pdHRlc3QuU2tpcFRlc3QiLCJvbGQiOiJBc3NlcnRpb25FcnJvciIsInRhcmdldCI6InRlc3RzL25vZGVfcnVudGltZS5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_7594c32a-fe9-5 --ref df55cf578ab10ca0eca7d294135723db995749d6 --owner worker:F-node-recorded-readers --spec probe-impl-12.json --max-live-owners 4 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 900 --json` | match | `test_the_unsupported_major_path_fails_rather_than_skips` |
| `P4` | `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#IMPL-12` | `tests/test_session_learnings_invocation_contract.py` | `probe-payload:v1:eyJhZnRlciI6Iih0ZXh0OiBzdHIgfCBOb25lID0gTm9uZSkgLT4gZGljdFtzdHIsIGludF06XG4iLCJiZWZvcmUiOiJkZWYgbGVuc19zZWN0aW9uX21ldHJpY3MiLCJuZXciOiJfcmVuYW1lZCIsIm9sZCI6IiIsInRhcmdldCI6InRlc3RzL3Rlc3Rfc2Vzc2lvbl9sZWFybmluZ3NfaW52b2NhdGlvbl9jb250cmFjdC5weSJ9` | `python3 references/scratch_workspace.py run-probes --repo /Users/botmateusz/workspaces/claude/claude-skills/.claude/worktrees/wf_7594c32a-fe9-5 --ref df55cf578ab10ca0eca7d294135723db995749d6 --owner worker:F-node-recorded-readers --spec probe-impl-12.json --max-live-owners 4 --max-managed-bytes 2000000000 --min-free-bytes 5000000000 --timeout 900 --json` | match | `test_a_renamed_heading_leaves_the_reading_unchanged`, `test_the_published_reader_symbol_is_exported_and_returns_integers` |

Four rows, one per probe group, all from the round's single managed-probe allocation
(`#IMPL-12`, wave 1). Every `Verdict` and every `Reddened` cell is the runner's own
`observed_reddened_tests` set difference read out of the preserved
`/Users/botmateusz/claude-evidence/round2-loop/wave1/F-probes.json`, never the spec's
`predicted_reddened_tests`; the runner also records `restore_verified: true` for all four groups.
**How the `Payload` cells were produced, stated rather than passed over:** the preserved evidence
holds the runner's spec (`F-probe-spec.json`) with each probe's exact `payload_old` / `payload_new`
byte strings, but not the canonical `probe-payload:v1:` cell text. Each cell above was therefore
re-encoded from those exact preserved bytes through this repository's own encoder
(`tests.test_report_content_contract.encode_probe_payload`), splitting `payload_old`/`payload_new`
at their common prefix and suffix, and each was then round-tripped through `decode_probe_payload`
and replayed with `replay_payload_errors` against the blob at the declared result commit
`575ebfff025b19ae244239676a621460c53844cc` — all four decode to the evidence they were built from
and all four replay with **zero** errors, so each `payload_old` occurs exactly once in its target at
that commit. That is a derivation from preserved bytes, not a reconstruction from memory, and it is
named here so a verifier can redo it.

Every other card of this round used an in-worktree apply/run/restore instead of a managed probe,
which is why this table has four rows and not thirty; those walks are in `## Card walk`, are
labelled there as such, and are not claimed as probes.

## Architectural changes

- **Three named, derivable, fail-closed wave relations.** `impl-guide/SKILL.md` Step 4 now names
  *reads a file it does not own*, *records a measurement over another card's bytes* and *extends an
  artifact a sibling creates this round*, each with a reader in
  `tests/test_runtime_execution_contract.py`, plus a fail-closed disposition for a pair whose
  relation cannot be derived. Composition by file-disjointness **and** logic replaces composition by
  tier: this chapter paid 6 waves for 32 cards where the `-1818` guide paid 34 for 75.
- **Tier is a per-agent property.** `…-1905.md#IMPL-86`, executed in the same agent as `#IMPL-1`,
  makes the execution-plan reader accept a wave whose agents carry different tiers, under the rule
  that the wave cell's named tiers are an **ordered subsequence** of the agent tiers.
- **Derived per-artifact / corpus / reader-control test classification, opted into by the test.**
  `gate_scope(...)` is a decorator the test or its `TestCase` carries; nothing reads a test body, so
  a helper rename cannot silently move a test between classes, and an undeclared test runs in
  **both** gates and reddens a named assertion. `GateCommand` gained a frozen, code-owned `env`
  overlay carried by the report reader alone. This is what makes the staged-role gate proportional.
- **A delegated runtime's returned values are a claim set requiring independent re-measurement.**
  New `## Delegated execution` section in `references/runtime-execution.md`, with a guard reading the
  rule and four clauses separately, plus an explicitly pinned `--sandbox read-only` and a
  repository-relative grant.
- **Gate execution bounded to once per artifact, with the orchestrator's integrated run as the
  verdict of record** — stated in both `references/worker-execution-protocol.md` and
  `start-impl/SKILL.md`, with the breadth permission preserved and separately guarded.
- **The whole-tree reading is a precondition of the implementation report**, with an
  ancestor rule over the measurement commit, and `Final tests: unavailable` refused by name.
- **One decisions/findings report of record per round**, created once and extended in one agent —
  `docs/audits/operator-decisions-20260904-0055.md` and
  `docs/audits/operator-findings-20260904-0055-open-operator-decisions.md`.
- **The retention boundary is removed, not documented.** `RETENTION_PART`, `_admit_deferred`,
  `_outbound_refs` and the deferred split in `_discover` are gone from
  `references/finding_guard.py`, because the boundary's own operator instruction (move a closed
  cohort under `archive/`) is refused by the module's immutability guard and could never be carried
  out.
- **`successor_ceiling_commit`**: a receipt's `previous_ceiling_bytes` is now read from the base
  commit's **own** fixture through `git show`, not copied from the predecessor's copy of it, so one
  wrong link can no longer be carried forward for ever behind a green suite.

## Warnings

- **`references/finding_guard.py` and `tests/test_report_content_contract.py` remain the two slowest
  modules by a wide margin** (≈246 s and ≈236 s), and together they are most of the concurrent
  runner's wall clock. `#IMPL-15` cut the staged-role gate's share of that 8.3x; the whole-tree share
  is untouched. Two occurrences, not yet refactored.
- **`headroom_acknowledgement_defects`'s docstring is stale**: it still ends "two ceilings are
  deliberately below what the 1.10 rule would give", and at `23ecfdf` no ceiling is below that floor.
  Outside every card's scope this round; left alone and recorded.
- **`impl-guide/SKILL.md` has ~1 KB of headroom** — 36,029 B against a 37,000 B target after
  `#IMPL-1` and `#IMPL-86`. The next card that grows that file must check the budget before writing.
- **An apply/run/restore walk that mutates a Python constant to a same-length literal and restores
  it within the same filesystem-mtime second leaves a stale `__pycache__`**, because `.pyc`
  invalidation keys on source mtime in integer seconds plus size. Wave 5 hit exactly this: walk 4's
  first run still saw walk 1's mutated `TARGET_BYTES = 38_000` **after** a byte-identical restore.
  `rm -rf tools/__pycache__` clears it. A walk that mutates a data file is not exposed.
- **A five-line change to a shared reference can move four context-budget family maxima at once.**
  `references/review-lifecycle.md` grew 598 B in wave 1 and reddened ten `ContextCostTests`
  subtests in four families; the fixture is a wave-4 artifact by design, so this is scheduled cost
  rather than a defect — but any future round editing a mandatory-path reference owes the same
  re-record and should plan it into a later wave rather than discover it.

## Findings this round produced that no card ordered

Three, none of them planned, all of them recorded here rather than buried. None is closed by this
report; each is new lineage for the next round to plan.

1. **`IV-23`'s recorded `Read how` in `…-1818-verify-report-20260903-2044.md` passes for the wrong
   reason.** The recipe is a whole-file first-occurrence replace,
   `t.replace('proceed','**halt**',1)`, over `references/runtime-execution.md`. **I re-measured the
   crux myself at the result commit**: the first lowercase `proceed` in that file is at byte offset
   32543, **line 461** — the single-tier launch-call sentence in `## Step 2` — while the recovery
   block's `**proceed**` the finding is about is at **line 604**
   (`grep -n 'report the new HEAD, and \*\*proceed\*\*'`). Wave 3's worker ran the verbatim recipe at
   its own base **before making any change** and it already returned `mutated_exit=1`, reddening
   `test_the_launch_call_is_chosen_by_rule_and_recorded`, an assertion unrelated to the finding. So
   the recorded `Value at emission: mutated_exit=0` does not hold at that base and the non-zero the
   recipe returns comes from the wrong place. This is the nastiest shape an inadmissible observable
   takes: it does not fail loudly, it **passes for the wrong reason**, and a verifier re-running it
   would read a healthy non-zero and conclude the guard works. The finding's *causal story* is
   nonetheless correct — before the fix, flipping the clean-ancestor branch to `**halt**` left all
   204 tests green — so `#IMPL-21` was implemented against the real defect and it is the recipe, not
   the story, that needs rewording. The verification report is committed and immutable, so the
   recipe cannot be edited in place; a re-worded observable targeting the exact string
   `report the new HEAD, and **proceed** —` belongs in whatever artifact next owns it.
2. **The v6 guide ships 15 cards whose `#### Scope` names a gate-reader module with no
   `**Gate reader:**` field, and the guide's own staged-role gate could not see it.** Measured by me
   directly: `python3 -m unittest tests.test_gate_reader_scope_contract` → `Ran 15 tests`,
   `FAILED (failures=1)`, `LiveSweepTests.test_the_subject_is_bounded_by_this_modules_own_adding_commit`
   with **15** defects, every one of them
   `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md`, cards `IMPL-1, 2, 4, 5, 7, 8, 9,
   14, 15, 17, 18, 19, 20, 21, 29`. Provenance re-derived rather than accepted: the module was added
   at `cc38e98` and sweeps guides added after it; the v6 guide's own adding commit is
   `git log --diff-filter=A -- <guide>` → **`5782123`**, which is the guide commit and precedes wave
   1's first commit `91d161c`. So the module went red the moment the guide was committed, before any
   agent ran, and no wave caused it. Why it shipped: the guide's own staged-role gate ran the
   `guide-goal-plan` role set (lossless, finding, goal, report, review-cycle readers), and
   `tests.test_gate_reader_scope_contract` is not in that set — a gate whose scope does not cover
   what it is meant to certify, which is the same species as this round's own `#IMPL-15` subject.
   **Why it was not silenced:** the guide is committed and immutable so it cannot be edited, and the
   module asserts strict zero (`assertEqual(defects, [])`) with no baseline mechanism of its own.
   The repository does have a sanctioned pattern for known defects in immutable guides
   (`tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`, a per-guide ceiling) and
   wave 4 had it to hand; adding it unbidden mid-loop would have been an agent widening a guard's
   tolerance to make its own red go away, with no card and no operator sanction. Left red, and it is
   the single failing module in this report's `Final tests`.
3. **`tools/concurrent_test_run.py` inherits `os.environ` into every module child, so a globally
   exported `LIFECYCLE_GATE_SCOPE` would silently narrow the whole-tree gate** — the one gate that
   must never narrow. Re-measured by me: `child_environment` at
   `tools/concurrent_test_run.py:125-128` returns `{**os.environ, "COVERAGE_FILE": …}` and the file
   never mentions that key, while `tools/lifecycle_gate_dispatch.py:72` defines
   `GATE_SCOPE_ENVIRONMENT = "LIFECYCLE_GATE_SCOPE"`. Nothing in the toolkit exports the variable
   today — the dispatcher sets it per child — so this is **latent, not live**. Wave 2's worker found
   it, said one line in `child_environment` would strip the key, and deliberately did not touch that
   file because it is outside the card's declared set. Flagging rather than widening was the right
   call; the fix needs a card.

### The round's own discipline, recorded because it held

Four **self-caught green controls / non-measurements** — cases where a worker's own falsifiability
evidence was not evidence, the worker noticed it itself, and fixed it *before* reporting rather than
being caught downstream. They are recorded as evidence that the discipline this chapter installs was
being applied to the workers' own work:

1. **Wave 1, Workstream B (`#IMPL-1`).** The first relation-field assertion,
   `assertGreaterEqual(count, 2)`, survived deleting one of three occurrences — a green control. It
   was replaced with a per-ordered-wave assertion and re-measured red.
2. **Wave 1, Workstream D (`#IMPL-10`).** The first draft of the paired O(n) control searched the
   whole document for "digest" and "cardinality" and therefore **passed** under mutation 3. It was
   caught by an unrelated probe run and rewritten to slice each document's O(n)-specific text.
3. **Wave 2, Workstream A (`#IMPL-17`).** Probe P3 first read exit 0 — a non-measurement, because a
   comment the worker had written quoted the mutated source line verbatim, so the single-occurrence
   replace never touched the code. The comment was reworded, with the worker noting it would also
   have made the finding's own `Read how` ambiguous, and the probe re-run to a real redden.
4. **Wave 2, Workstream I (`#IMPL-18`).** A literal-string mutation asserted 0 occurrences and did
   not apply, so the `exit=0` it printed measured nothing; the phrase is soft-wrapped across two
   source lines. Re-run with a whitespace-normalized replacement.

One correction to how these were tallied: the round's own wave log attributes them to "waves 1, 2
and 3". Measured against the preserved per-agent notes, **all four are in waves 1 and 2** — two
each. Two adjacent items belong beside them without being the same thing: wave 3's worker
deliberately measured an **empty** reddened set for all three of `#IMPL-21`'s refs *before* fixing
them, which is a demonstrated green control rather than a self-caught mistake, and wave 5's worker
caught the stale-`__pycache__` non-measurement recorded under `## Warnings`. Naming the difference
is cheaper than letting a count stand that the notes do not support.

## CLAUDE.md Changes Made

Three sections of `CLAUDE.md` were changed this round, all of them by wave 5's cards and all of them
now bound to a reader rather than hand-maintained (`git diff --stat de1c0601..HEAD -- CLAUDE.md` →
`26 +++++++-------`; `AGENTS.md` and `README.md` carry the same two byte-identical fence and
budget-region edits, `9 ++++---` each):

- **The quality-gate fence's PYTHONPATH precondition** is now conditional — clear `VIRTUAL_ENV` and
  `PYTHONPATH`, then confirm `python3 -c "import markdown_it, coverage"` still resolves and restore
  them if it does not — and is byte-identical in all three copies, with
  `tests.test_version_consistency` failing when the copies disagree (`#IMPL-32`).
- **The `SKILL.md` target paragraph** now reads 37,000 bytes, names the raise by its own commit
  `18ede85` instead of by `IMPL-28` (which raised the *previous* value), and is derived from
  `TARGET_BYTES` by a reader rather than typed (`#IMPL-30`).
- **The V3-cutover context-ceiling paragraph** no longer publishes six stale figures. It now
  publishes `review` 144,350 B against 214,000 B and `delivery` 169,069 B against 255,000 B, names
  `3d8e8bf` as the raise commit and `94442c6` as the re-record, and states the headroom rule as the
  **floor** the fixture now describes rather than the equality it used to be. A new reader binds each
  family's maximum, its ceiling and the raise commit to
  `tests/fixtures/skill-behaviour/context-budget.json` (`#IMPL-31`).

**What was not done, and is a deviation rather than an omission:** `start-impl/SKILL.md` makes a
`CLAUDE.md` update mandatory after every guide execution wave, covering new architecture, shared
mechanisms and conventions. The round did **not** write the eight mechanisms listed in
`## Architectural changes` above into `CLAUDE.md`; the only edits it made are the three published-number
and precondition repairs above, which are cards, not the mandatory wave update. See
`## Deviations from plan` item 11.

## Deviations from plan

1. **No canonical worker terminal receipt exists for any worker of this round.**
   `tools/worker_terminal_record.py` was never invoked on a wave; `grep -rl 'worker-terminal-receipt-v1'`
   over the whole preserved evidence tree returns no file, and no wave section of the round's wave
   log records a wave-gate exit status. The consequence is stated in `Ownership result`: per-wave
   ownership was checked by file-set comparison and is disjoint in fact, but the formal
   "global changed set equals the validated union of per-worker sets" equality has no end-of-round
   recomputation. This is sharper than a bookkeeping gap, because `#IMPL-6` of this very guide is the
   card that gave that obligation a reader — the reader shipped and the round did not use it.
2. **The model and effort each reasoning rung resolved to are not recorded anywhere.** The workflow
   journals preserve `{agentId, key, result}` per agent and the `result` object carries no call
   coordinates, so no per-agent `model`/`effort` pair survives. `Reasoning tier applied` names the
   rung the plan asked for and says `unavailable` for the resolution, rather than inferring one from
   the orchestrating session. `references/runtime-execution.md` asks for both halves to be named;
   this round can name one.
3. **The round ends with one red module and it was deliberately not silenced.**
   `tests.test_gate_reader_scope_contract` fails with 15 defects, all in the committed, immutable v6
   guide, and its provenance is re-derived in `## Findings this round produced that no card ordered`
   item 2. Wave 4 had the sanctioned baseline mechanism to hand and did not use it. That is a
   deviation from "green at the end of the round" and it is the right one: widening a guard's
   tolerance with no card and no operator sanction would have hidden the defect rather than fixed it.
4. **`#IMPL-23` DoD bullet 1 is not met, and this report is what makes it meetable.** The card's
   reader still returns 1 critical `not attempted` row for
   `docs/audits/operator-findings-20260901-1850-wave-axis-and-per-card-tier.md#OP-01`, planned as
   `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86`. The work **is** on the
   tree — wave 1's `91d161c` carries it in its own subject and `tests.test_runtime_execution_contract`
   is green with the same-agent packing rule present — but `finding_guard.py` derives attempts from
   implementation reports' card refs, and none had cited it; `git log --grep=IMPL-86` misses the
   commit because its message never spells the literal string. Wave 4's worker could not close it
   from inside its own file scope and recorded the shortfall instead of faking it, which is the right
   call. This report cites `…-1905.md#IMPL-86` as an attempted card in `## Card results`, which is
   the act that supplies the missing attempt — re-measured with the report staged, the reader returns
   **0** and the finding's row reads `not verified` against this exact report path. **Only the
   verifier's own re-run of that reader may say the bullet closed**, and until then the card is
   partial. The card's "both guides as heads" edge
   case has no runner verdict and is recorded `unnameable` in `## Card walk`, repeated here as the
   format requires: the record is prose in a decisions report and no reader parses "the head" as a
   field, so no falsifying change can be named without new machinery no card asked for.
5. **`#IMPL-7`'s stated coverage route no longer existed.** The card says to cover `_admit_deferred`
   and `_discover`'s deferred split; `#IMPL-8`, which the plan makes its blocker for exactly this
   reason, took the **removal** branch, so those functions are deleted. Two further measurements made
   the stated route wrong even before that: both were already fully covered at the base (no missing
   line in either function), so covering them could not have moved the floor, and the removal *lowers*
   the percentage on its own. The coverage the floor actually gained is the CLI printer bodies, which
   scored as dead code while being tested because every existing assertion reached them through
   `run_guard`, a real subprocess whose execution never enters the in-process coverage dataset. It is
   assertion-backed, not import-only.
6. **`#IMPL-9`'s published `IV-31` recipe is inert and was measured as such.** Its literal
   `reconstructed = (stored_open - left) | entered` occurs **0** times in
   `references/review-cycle-phase-contract.py`; the real line is
   `reconstructed = (stored_open - exact_snapshot.left) | exact_snapshot.entered`, 1 occurrence. The
   recorded `mutated_exit=0` therefore measured a no-op, not a surviving mutant. The intended mutation
   was run against the real line instead, and the inertness is reported as a measurement rather than
   the recipe's result being passed off as evidence.
7. **`#IMPL-11`'s `IV-34` mutation already reddened at the guide's base.** The card records
   `mutated_exit=0` and attributes it to `if lease is None or issues:` short-circuiting; measured,
   `t.replace('lease is None','False',1)` hits the **first** textual occurrence,
   `_registry_lock_holders` at `references/scratch_workspace.py:916`, not the `issues` term at
   `:2970`, and at the unmodified base that already exits 1. The DoD bullet is satisfied but was not
   this card's doing. The `Read how` text was **not** rewritten, because both the guide and its source
   verification report are committed and immutable; the worker implemented the half that was a real
   gap — the direct `_restore_owner_directory_access` assertion — and falsified it independently.
   `IV-35`'s first occurrence is likewise not the site its prose names, so the new test asserts both
   sites in one case.
8. **`references/runtime-execution.md` `## Delegated execution` did not exist.** Both `#IMPL-18` and
   `#IMPL-19` cite it; the section was **created**, placed immediately before `## Step 1`, rather than
   edited. `#IMPL-19` also widened its file set to `tests/test_lightweight_contract.py`, which is
   where the allowlist guards live and which the card's own `#### Scope` names even though the
   execution plan's agent line does not, and added a `## NOT included` bullet to
   `references/baseline-allowlist.md` that no DoD bullet demands. `#IMPL-20`'s block fell 563 B while
   the whole file rose 1,231 B, because its two siblings write the same file; the DoD scopes the fall
   to the block. Four pre-existing baseline tests were re-pointed at a synthetic fixture so that
   removing the shipped table would not silently void their assertions.
9. **`…-1905.md#IMPL-86` bullet 4 was read as two rules.** Bullet 1 requires all three mixed-tier
   encodings accepted, and encoding 1 writes cell `standard` over agents `standard`+`high`, which
   strict cell/agent set equality would refuse. The rule implemented is that the cell's named tiers
   must be an **ordered subsequence** of the agent tiers — a cell may resolve a mixed wave to fewer
   names, never to a tier no agent carries and never out of agent order. The heading-vs-table string
   bullet 4 names is a wave-*number* check and is untouched; a tier disagreement keeps the pre-existing
   `… agent assignment … disagrees with wave assignment …` string.
10. **`## Card walk` carries only the rows the workers preserved.** Every attempted bullet is meant to
    have exactly one row; the table above has 87 and the round's 33 cards carry more bullets than
    that. The missing rows are bullets whose workers recorded the DoD outcome in prose without a
    per-bullet apply/run/restore row — chiefly `#IMPL-15`/`#IMPL-16`'s measurement bullets, whose
    evidence is a timing table rather than a mutation, and the "existing tests pass; lint and mypy
    pass" bullet each card carries, which has no falsifying change by construction. A missing row is
    a skipped walk and is not claimed as anything else.
11. **The mandatory `CLAUDE.md` wave update was not performed.** `start-impl/SKILL.md` requires
    `CLAUDE.md` to be updated after every guide execution wave with new architecture, shared
    mechanisms and conventions. The three edits `CLAUDE.md` received are `#IMPL-30`, `#IMPL-31` and
    `#IMPL-32`'s own card work; none of the eight mechanisms in `## Architectural changes` was written
    into it. Recorded as owed work rather than as done.
12. **Two file-set widenings, both sanctioned by the card that widened.** Wave 1's Workstream B added
    one string to `tests/fixtures/runtime-execution/guide-plan-defect-baseline.json`, which `#IMPL-2`'s
    DoD names but the agent's `files:` list does not: making the wave tier cell parse exposed a defect
    a failed parse had been masking in an immutable committed guide
    (`…-20260825-0026.md` wave 6, profile cell `default, promoted, promoted`), and that guide's live
    defect count fell 3 → 1. Nothing else was added, raised or trimmed and `measured_at_commit` is
    unchanged. Wave 1's Workstream D updated one string in
    `tests/test_review_cycle_change_brief_contract.py`, a file no agent in the plan owns, because it
    carried a byte-exact copy of the ledger heading `#IMPL-10` changed and reddened the moment the
    heading moved.
13. **Wave 4 split its work into four commits rather than one, for a correct reason.** Two of its
    cards record a measurement over bytes the same workstream changed, and `measured_at_commit` must
    name a commit whose tree **is** the tree measured — so the mandatory-path edits land at `6c9dc4f`
    and the ledger naming them lands at `94442c6`. The two reports are separate commits because the
    staged-role dispatcher requires `--path` to equal the staged set.
14. **Four of wave 4's cards could not take a `## Finding decisions` row.** `finding_guard.py` admits
    only `rejected`, `discharged` and `landed`, each keyed to a finding, and a `landed` row for a
    finding an active card plans is refused by construction — which `#IV-04` is, planned by `#IMPL-28`
    itself. `#IMPL-23`, `#IMPL-27`, `#IMPL-28` and `#IMPL-29` were therefore written as a
    `## Records that are not finding decisions` section, each stating what it does **not** close. Only
    the three genuinely unplanned, already-fixed findings took real decision rows.
15. **The open set rose 179 → 182 inside the round and is back at 179 at the result commit.**
    `#IMPL-26` filed three genuinely open operator decisions as unplanned findings, which is the
    loop's defer-every-operator-decision rule working as instructed, not drift. The end-of-round
    reading I took myself is `950 findings, 921 cards, 179 open; 841 artifacts, 0 changed`.
16. **`#IMPL-13` took the reconcile route and three of its walk bullets are therefore not applicable.**
    `E1`, `E2` and `S1` all constrain the waiver arm of an explicit either/or; route A was taken, so
    no waiver artifact exists to make missing, expire or malform. They are recorded as not applicable
    rather than as passes. One restore during that card's probes over-reverted, taking the file back
    to `HEAD` and discarding the card's own change with the mutation; it was caught immediately by
    digest comparison, reapplied byte-for-byte, and the module re-run green — recorded because a
    silent over-revert is exactly what would otherwise ship an empty card.
17. **Two `Read how` recipes had to be run wrap-aware rather than as literals.** `#IMPL-18`'s row B
    and `#IMPL-17`'s probe P3 both first produced a `0`-occurrence or double-match no-op whose exit
    code measured nothing. Both were re-run correctly and both are recorded in `## Card walk` with the
    `refused` non-measurement row beside the real one, rather than the first reading being reported.
18. **Wave 5 touched `tests/test_version_consistency.py` from `#IMPL-32`, whose own scope names only
    the three documents.** That module's `PYTHON_RUNTIME_PRECONDITION` constant holds the published
    line byte-for-byte and is ordering-indexed against the first Python gate command, so editing the
    documents without it is a guaranteed red run. The file is inside the same workstream's declared
    ownership through `#IMPL-30`/`#IMPL-31`, so no foreign file was touched. `#IMPL-31` also removed
    six stale figures rather than relabelling them as history, because a stale figure kept under a
    "at the cutover" label still publishes a maximum and a ceiling that do not equal the fixture's,
    which its first DoD bullet forbids. `TARGET_BYTES` is untouched at 37,000 even though its own
    formula would now ask for 40,000 — the card's edge case says the value stands and only its cited
    inputs are refreshed.
19. **Two SHAs in the round's own wave log do not survive re-resolution and are corrected here.**
    Workstream H's worker commit is recorded as `6314287`, which does not resolve; the agent's own
    structured return gives `63142d878023c419ea45b8dc6721434ef93aae23`, which does. Every other SHA
    in this report was resolved with `git cat-file -e <sha>^{commit}` before being written, including
    the ones quoted from agent prose.
20. **Node gates were not run at any point in this round, and no Node result is claimed.** No file
    under `design-prototype/` changed (`git diff --name-only de1c0601..HEAD -- design-prototype/` →
    0 paths), so `npm ci`, `npm audit`, `npm run test`, `npm run test:coverage`, `npm run format:check`
    and `npm run lint` were not executed and their results are absent rather than assumed green.
    `CLAUDE.md`'s own rule is that all Node gates rerun fully and nothing carries a prior result
    forward; this report carries none forward and states the absence.

## Failed / skipped cards

None failed, none was skipped, none was blocked: all 32 cards of the guide were attempted and
delivered work, and `…-1905.md#IMPL-86` was attempted and delivered from its own guide. The round's
one incomplete card is `#IMPL-23`, whose first DoD bullet is not met — its outcome word is
`implemented` only because the vocabulary the guard admits here carries no `partial`, and the
shortfall is stated in its `## Card results` cell, in `Total cards`, in `## Deviations from plan`
item 4, and in the Handoff `State: partial` below.

## Suggested Memory Updates

- **A guide's own staged-role gate cannot certify the guide.** The v6 guide shipped 15 defects its
  own gate could not see, because `tests.test_gate_reader_scope_contract` is not in the
  `guide-goal-plan` role set. Before trusting a gate to certify an artifact, check that the artifact
  is inside that gate's declared scope — the failure mode is silence, not a refusal.
- **A seven-hex SHA of the right shape is not evidence.** One base commit in this round's own wave
  log does not resolve at all; it was caught only by running `git cat-file -e` over every SHA before
  writing it down. Resolve, never transcribe.
- **A `Read how` recipe can pass for the wrong reason.** A whole-file first-occurrence replace lands
  wherever the first occurrence happens to be, which may be hundreds of lines from the subject; the
  non-zero it returns then looks exactly like a healthy guard. Check *which* test the mutation
  reddened, not only that something went red.
- **Check what a walk's restore actually restored.** Two separate classes bit this round: a restore
  from the index that reverted the card's own change along with the mutation, and a stale
  `__pycache__` that kept a mutated same-length constant alive across a byte-identical restore.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-impl-report-20260904-0152.md`
  using this exact implementation-report path; never discover or substitute it. The verifier's first
  job on `#IMPL-23` is to re-run that card's own reader against the tree this report is committed on.
- Run `/redo-code-review` after a major wave.

## Handoff
- Source: `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md`
- Scope: `docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md#{IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8, IMPL-9, IMPL-10, IMPL-11, IMPL-12, IMPL-13, IMPL-14, IMPL-15, IMPL-16, IMPL-17, IMPL-18, IMPL-19, IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24, IMPL-25, IMPL-26, IMPL-27, IMPL-28, IMPL-29, IMPL-30, IMPL-31, IMPL-32}`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1905.md#IMPL-86`
- State: `partial`
- Evidence: `575ebfff025b19ae244239676a621460c53844cc`; strongest test `python3 tools/concurrent_test_run.py` → `Ran 2494 tests in 236.1s across 51 modules (1 failed)`, measured at that exact commit, with all five coverage floors and `python3 references/finding_guard.py check --root . --base HEAD` (`950 findings, 921 cards, 179 open; 841 artifacts, 0 changed`) exit 0 beside it
- Next: `/impl-verify docs/impl-guides/merged-review-v6-impl-guide-20260903-2234.md docs/impl-guides/merged-review-v6-impl-guide-20260903-2234-impl-report-20260904-0152.md`
