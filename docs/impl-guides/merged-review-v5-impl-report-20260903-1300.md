*plumbrule v12.0.1*

# Implementation Report — flow-speed delivery, chapters 2 to 5

**Delivery round:** 1 of 12
**Source:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`, `none`

## Summary

- **Source guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
- **Source report:** `docs/audits/merged-review-v5.md`, `docs/audits/operator-findings-20260901-1656-runtime-detection-and-delegation-scope.md`, `docs/audits/operator-findings-20260901-1754-gate-reader-deadlock.md`, `docs/impl-guides/merged-review-v5-impl-guide-20260901-1244.md`
- **Goal doc:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-goal.md`
- **First guide:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260902-2159.md`
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** `none — initial/full attempt`
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** `none — initial/full attempt`
- **Attempted card subset:** `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#{IMPL-8, IMPL-9, IMPL-10, IMPL-11, IMPL-12, IMPL-13, IMPL-14, IMPL-15, IMPL-16, IMPL-17, IMPL-18, IMPL-19, IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24, IMPL-25, IMPL-26, IMPL-27, IMPL-28, IMPL-29, IMPL-30, IMPL-31, IMPL-32, IMPL-33, IMPL-34, IMPL-35, IMPL-36, IMPL-37, IMPL-38, IMPL-39, IMPL-40, IMPL-41, IMPL-42, IMPL-43, IMPL-44, IMPL-45, IMPL-46, IMPL-47, IMPL-48, IMPL-49, IMPL-50, IMPL-51, IMPL-52, IMPL-53, IMPL-54, IMPL-55, IMPL-56, IMPL-57, IMPL-58, IMPL-59, IMPL-60, IMPL-61, IMPL-62, IMPL-63, IMPL-64, IMPL-65, IMPL-66, IMPL-67, IMPL-68, IMPL-69, IMPL-70, IMPL-71, IMPL-72, IMPL-73, IMPL-74, IMPL-75, IMPL-76, IMPL-80, IMPL-81, IMPL-82, IMPL-83, IMPL-84, IMPL-85}` — 75 refs, the guide's complete card set, matching `## Card results` row for row.
- **Worker terminal receipts:** `blocked — no canonical receipt was produced for any worker of this round.` The exact blocked reason, measured rather than narrated: `tools/worker_terminal_record.py` was never invoked on a worker of this round, and a sweep of the preserved evidence tree for the string `worker-terminal-receipt-v1` returns two hits, both of which are template text quoted inside a guide/skill excerpt rather than a produced receipt (`grep -l 'worker-terminal-receipt-v1' ~/claude-evidence/merged-review-v5-round1/tasks/*.output` → `bfnnk74uk.output`, `buy80wl96.output`; the same sweep over the 91 preserved agent result records returns `0`). What exists in place of receipts is stated in `Ownership result` below and is deliberately **not** presented as equivalent. This is an admitted gap of this round, carried into `## Deviations from plan` item 3 so the verifier reads it as a defect rather than as evidence.
- **Ownership result:** per wave, ownership was verified before integration with `git diff --name-only <impl-save tag>~1 <impl-save tag>` compared against that agent's declared owned-file set, with a pairwise no-overlap check across the wave's agents; the recorded recipe is `## Integration recipe per wave` step 1 of the round's durable state file. Every worker ran in its own isolated worktree, so each worker's diff is exact. The round's global changed-path union is measured at `git diff --name-only 4836089..HEAD | wc -l` → **82** paths (`git diff --shortstat 4836089..HEAD` → `82 files changed, 15003 insertions(+), 500 deletions(-)`, over **98** commits). The per-wave validated sets were checked at each wave gate and were not re-materialised into one artifact at the end of the round, so the "global set equals the union of validated per-worker sets" equality is **asserted for each wave at its own gate and `unavailable` as a single end-of-round recomputation** — the per-wave tags were deleted after cherry-picking, which is what destroys the ability to recompute it. Recorded as a defect, not as a pass; see `## Deviations from plan` item 3.
- **Installation:** `tracked 30; claude 30; codex 30` — measured at HEAD with `git ls-files '*/SKILL.md' | wc -l` → 30, `ls -1 ~/.claude/skills | wc -l` → 30, `ls -1 ~/.codex/skills | wc -l` → 30. The `*/SKILL.md` set changed this round (`IMPL-66` added `tests-review/`, taking the discovered set 29 → 30), so `./install.sh` was in scope and the three counts agree.
- **Result commit:** `bd6263d44cd9ad7fc99a76ac0617377e15f4d02f` — the clean chain head at which this report is written, not a list of the round's 98 wave commits. `git status --porcelain` at that commit, before this report was created, was empty.
- **Toolkit version:** 12.0.1
- **Runtime and workspace mode:** Claude Code. Step 1's enumeration was performed rather than assumed, and this row quotes its result in full: the session's callable sub-agent launch surface is the harness `Workflow` tool alone, whose per-agent shape is `Workflow.agent(prompt, {model, effort})` — a per-agent **model** selector, a per-agent **effort** selector, and no workspace-isolation parameter (isolation is the harness's own worktree behaviour, not a call argument). That is the call actually used for every launched worker of this round, and it was chosen because the enumeration returned no second candidate rather than by preference. The enumeration therefore did **not** return nothing, so `IMPL-80`'s concluded-absence branch did not fire this round and no absence question was owed; what the branch requires when it does fire — that the session quotes the empty enumeration rather than recording a bare negative — is discharged here by quoting the non-empty one. No Codex `multi_agent_v1__spawn_agent` route was reachable from this session, and none was used for a card; the one Codex invocation of the round was the read-only delegation probe recorded in `## Deviations from plan` item 18, not a card. Workspace mode: **isolated workspace** — one detached git worktree per worker under `.claude/worktrees/wf_*`, each committing its own work and tagging it `impl-save/<label>`, with the orchestrator cherry-picking serially at each wave gate. `IMPL-53`+`IMPL-54`'s repair run and the four payload restores also ran as launched workers in isolated worktrees; nothing in this round was implemented inline by the orchestrator except the context-budget re-records, which are named as integrator steps below.
- **Reasoning tier applied:** per launched card-carrying agent, derived from the 67 preserved agent transcripts that carry this round's cards, by reading each transcript's own dominant `"model"`/`"effort"` pair rather than any agent's self-report (the round measured, in `D42`, that a delegated agent asked point-blank got **both** coordinates wrong, so a self-report is not admitted here):
  - Rung `economy`, profile `default`, 11 agents — resolved model **`claude-opus-5`**, resolved effort **`low`**. This is an **off-table resolution and is recorded as one**: `references/runtime-execution.md`'s own `economy` row reads "Haiku 4.5 — no `effort` parameter; sending one errors — or Sonnet 5 at `low`", and Opus 5 at `low` is neither arm of it. The rung's intent (cheapest accepted effort) was honoured, the row's model ladder was not; the divergence is stated rather than folded into the row, and no cost saving is claimed for these 11 agents.
  - Rung `standard`, profile `default`, 46 agents — resolved model **`claude-opus-5`**, resolved effort **`medium`**. This matches the table's `standard/promoted` starting arm exactly.
  - Rung `high`, profile `default`, 10 agents — resolved model **`claude-opus-5`**, resolved effort **`high`**, the strongest generally available option, as the `high` row requires.
  - Integrator steps (the context-budget re-records and the prose restores) ran in the orchestrating session at model **`claude-opus-5`**; that session's effort was not separately reported by this runtime and is recorded as `unavailable` rather than assumed from the workers'. No degradation and no mixed-bundle uplift; the one off-table resolution is the `economy` row above. The word "inherited" is not used anywhere in this field: every coordinate is a resolution read from a transcript, and the one coordinate that could not be read says so.
- **Agent bases:** every launched worker reported `ad535d725f7b1cf7d554490ba93410717676c511` as its starting HEAD and, finding it a clean ancestor of its wave's expected base, ran `git merge --ff-only <expected base>` and proceeded — the recovery contract's permitted clean-ancestor path, not a fault. The mismatch class is the same for all 67 agents and resolved identically in each: this repository's `origin/main` is far behind the working HEAD, so the harness seeds every worktree at that ancestor. No divergent or dirty tree was reported by any agent.
- **Routing receipt:** task class `implementation` for all 75 cards; route `card tier` per card (`economy` / `standard` / `high`), authority `advisory`, capability `general implementation plus this repository's Python and Markdown toolkit`. Tier/profile/rung and the actual call/model/effort are the three rows of `Reasoning tier applied` above; the call is `Workflow.agent(prompt, {model, effort})` in every case. Expected base per wave is that wave's integrated head (the wave ledger in `## Architectural changes` names them); started HEAD is `ad535d7` for every agent, recovered by fast-forward as `Agent bases` records. Workspace: isolated worktree per agent. Execution owner: `worker:<wave>-<slot>` per agent; **verdict owner is the independent `/impl-verify` that follows this report** — no worker's self-check is admitted as a verdict here. Fallback: one, `IMPL-47`'s first attempt died on `401 OAuth access token has expired` and was re-queued in the final wave. Escalation: none — no agent escalated, and the protocol forbids it. Sources/assertions/seeded defects/open set: 75 source refs, `+415` static test functions added (below), 0 defects deliberately seeded outside a card's own falsifiability walk, and `python3 references/finding_guard.py check --root . --base HEAD` at the result commit reports `895 findings, 889 cards, 184 open`.
- **Cost vector:** tokens — `unavailable`; this runtime reports no per-agent or per-round token total to the orchestrating session, and no figure was preserved. Money — `unavailable`, for the same reason. **Prompt/context bytes: 23,020 B** per launched worker for the stable launch prefix alone, measured at the result commit with `python3 tools/context_packet.py full-prefix --toolkit-root /Users/botmateusz/workspaces/claude/claude-skills | wc -c`; that prefix is the transported `references/worker-execution-protocol.md` (22,468 B by `wc -c`) plus its path/digest bootstrap, and it was regenerated per wave rather than cached, so the figure is a per-wave floor rather than a constant across the round (`IMPL-18`, `IMPL-73`, `IMPL-74` and `IMPL-75` each grew that file mid-round). The per-card volatile tail is `unavailable`: the generated briefs were written to a swept temporary tree and are not among the preserved evidence. Wall clock — the round ran 2026-09-02 ~22:40 to 2026-09-03 ~13:00 local, roughly 14 h 20 min across 20 workflows; the critical path is the chapter sequence, which is serial by the guide's own construction, and within chapter 4 the ten waves are serial at the integration gate. Per-wave gate cost was measured twice and is recorded because it changed behaviour: 255 s for wave 1 against 438 s for wave 2 with 13 worktrees live, which is what motivated the worktree pruning recorded under `Source-integrity evidence`. Coordination — 20 workflow launches, 67 card-carrying agent launches, 0 handoffs out of the round, 1 retry (`IMPL-47`), 1 re-pack-and-re-run (`IMPL-53`+`IMPL-54`), 4 payload reverts and 4 matching restores, 6 integrator re-record/repair steps. Every local action above is separately countable from the commit log; the two `unavailable` rows name their reason rather than a zero.
- **Baseline tests:** `Ran 1972 tests in 173.8s across 47 modules (2 failed)` — the strongest preserved whole-tree reading at the round's opening, from `python3 tools/concurrent_test_run.py`. It is recorded here as a **declared value, not an admitted baseline**: the guide's cards each record their own baseline, and the recorded measurement commit for this reading is not preserved alongside it, which is the `commit unreachable` mismatch class `IMPL-2` of the preceding guide defined. The two failing modules are the operator-declared known-red pair, `tests.test_skill_behaviour` and `tests.test_dependency_contract`.
- **Final tests:** `unavailable` as a whole-tree run count. No `python3 tools/concurrent_test_run.py` reading taken at or after the result commit survives in the preserved evidence, and this report's own dispatch forbids running the whole-tree suite. What is measured instead, at the result commit and reproducibly: **2,401** static test functions across `tests/test_*.py` (`git grep -c 'def test_' -- 'tests/test_*.py'` summed), against **1,986** at the round's base commit `4836089` by the same command — **+415**. That is a count of test functions, not of executed tests, and the two numbers are not interchangeable with a runner's `Ran N`; both are stated so the difference cannot be read as one. The wave ledger's own recorded per-wave readings, for what they are worth as intermediate points, run 1992 → 2001 → 2032 across chapters 2 and 3.
- **Branch coverage (changed files):** partially measured, and only where a card's own DoD demanded it. `references/scratch_workspace.py` moved **84% → 88%** under `IMPL-20`, measured on the coverage-equivalent module subset (`tests.test_scratch_workspace_contract`, `tests.test_managed_probe_entrypoint_contract`, `tests.test_binding_behaviour_claim_contract`, `tests.test_suite_entrypoint_contract`, `tests.test_probe_runner` — the only modules that execute that file in-process), taking it from exactly its `--fail-under=83` floor to real margin; `--fail-under=85` exits 0 on that dataset. The whole-tree combined-dataset percentages for the other three floors are `unavailable`: the five coverage floors are read from `concurrent_test_run.py`'s combined dataset, which this report's dispatch forbids producing.
- **Mutation score (changed files):** `N/A` as a tool score — this repository runs no mutation-testing tool. The round's falsifiability evidence is the measured apply/run/restore walks in `## Card walk`, which is what the DoD bullets that ask for it actually require.
- **Managed-probe capacity evidence:** four cards allocated a managed workspace; the rest did not, and `IMPL-20`'s worker measured and recorded why — a worker's single owned-file boundary forbids creating the spec file at a source-relative path that `references/scratch_workspace.py run-probes` requires, so most cards substituted an in-worktree apply/run/restore with a byte-comparison restore proof. Per allocating owner, as its own worker recorded it: `worker:ws2-5-impl-28` (`IMPL-28`) — limits `--max-live-owners 1 --max-managed-bytes 2000000000 --min-free-bytes 3000000000`, `admitted: true` at 29,982,720 B estimated against 28.7 GB free, `error: null`. `worker:impl-62` then `worker:impl-62-round2` (`IMPL-62`) — limits 4 / 2,000,000,000 / 2,000,000,000 with an 1,800 s bound, free bytes 27,529,506,816 before → 27,605,696,512 after, managed allocated 29,388,800, live owners `[]` before and `['worker:impl-62-round2']` during. `worker:impl-22` and `worker:impl-22b` (`IMPL-22`) — `restorations_verified` 3 and 1 respectively. `verifier:iv04-remeasure` (`IMPL-60`) — allocated, then **refused before any measurement**: the runner's own per-command 900 s bound fired at `baseline_seconds` 900.27 with six concurrent children of the same wave on the host, so the run never reached the mutated arm. Limits and estimates for that fourth owner beyond the bound are `unavailable` in the preserved text.
- **Managed-probe owner closeout:** every allocating owner closed out clean, as each worker recorded it: `worker:ws2-5-impl-28` → `clean: true` / `lease_absent` / `path_absent` / `registration_absent`; `worker:impl-62-round2` → `clean` / `lease_absent` / `path_absent` / `registration_absent` with a post-run `audit --assert-clean` reporting `managed_path_count 0`, `violations []` and the source untouched; `worker:impl-22` and `worker:impl-22b` → both `clean: true`, plus `references/scratch_workspace.py audit --repo <worktree> --assert-clean --json` → `"violations":[]`, `managed_path_count: 0`, `managed_registered_count: 0`; `verifier:iv04-remeasure` → its ephemeral spec was written and removed as its card specifies. The independent end-of-round check that none of these leaked is the global audit below, which this report ran itself rather than inheriting.
- **Source-integrity evidence:** measured at the result commit, each count paired with the command that produced it. Worktrees beyond the primary checkout: **4**, from `git worktree list --porcelain | grep -c '^worktree '` reporting 5 and subtracting the primary — of which one is the foreign `claude-skills-mutation-evidence-1011` on `wip/20260821-1011-mutation-evidence-cycle`, left untouched all round, one is this report's own worktree, and two (`wf_5bd05bac-270-1`, `-2`) are live sibling agents of this same round rather than residue. `impl-save/*` tags: **2**, from `git tag -l 'impl-save/*' | wc -l` (`impl-save/B1`, `impl-save/B2`), both belonging to those two live siblings; every one of this round's own wave tags was deleted after its cherry-pick was confirmed on `main`. `worktree-wf_*` branches: **3**, from `git branch --list 'worktree-wf_*' | wc -l`, one per live worktree above. Tracked-file residue: `git status --porcelain` at the result commit before this report was written → empty. During the round `git worktree prune` was run once and removed **4 stale registrations** whose working directories no longer existed, taking the count beyond the primary from 6 to 1; that is registry cleanup rather than deletion of anyone's work, but it did change shared Git administration state and is declared here rather than passed over. No local or shared Git configuration, ref, or Git administration state was otherwise modified, and no `.git` object store was touched.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo /Users/botmateusz/workspaces/claude/claude-skills --assert-clean --json` → exit **0**, with `"managed_path_count": 0`, `"managed_registered_count": 0`, `"logical_bytes": 0`, `"allocated_bytes": 0`, `"rows": []`, `"violations": []`, `"duplicate_owners": []`, `"registry_path_divergence": []`, `"private_object_stores": []`, `"unique_common_directory_count": 0`.
- **Total cards:** 75 | ✅ 75 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** `IMPL-9`+`IMPL-10` (one re-measure-cost section), `IMPL-11`+`IMPL-80` (both rewrite `references/runtime-execution.md` Step 1/Step 2), `IMPL-17`+`IMPL-84` (delegation scope and its cost baseline), `IMPL-47`+`IMPL-63` (both own `tests/test_report_content_contract.py`), `IMPL-53`+`IMPL-54` (the second extends the artifact the first creates, in place), `IMPL-67`+`IMPL-68`+`IMPL-69`+`IMPL-70` (one areas reference and one contract module).

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-8` | implemented | `090de96`; strongest test `tests.test_falsifiable_card_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9` | implemented | `8ecdb6b`; strongest test `tests.test_falsifiable_card_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-10` | implemented | `8ecdb6b`; strongest test `tests.test_falsifiable_card_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-11` | implemented | `8105968`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-12` | implemented | `7647e8b`; strongest test `tests.test_session_learnings_invocation_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-13` | implemented | `e651151`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-80` | implemented | `8105968`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-81` | implemented | `8c5033f`; strongest test `tests.test_brain_memory_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-82` | implemented | `2ed1276`; strongest test `tests.test_lightweight_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-83` | implemented | `ff0606b`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-85` | implemented | `cc38e98`; strongest test `tests.test_gate_reader_scope_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-14` | implemented | `fb54104`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-15` | implemented | `a1638b6`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-16` | implemented | `8e88467`; strongest test `tests.test_lightweight_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-17` | implemented | `1909764`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-18` | implemented | `b491fd6`; strongest test `tests.test_skill_behaviour` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-84` | implemented | `1909764`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-19` | implemented | `f746ff6`; strongest test `tests.test_version_consistency` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20` | implemented | `116bedf`; strongest test `tests.test_scratch_workspace_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-21` | implemented | `2426694`; strongest test `tests.test_managed_probe_entrypoint_contract` (6 tests over the new `--overlay-from-diff` flag). Every DoD bullet re-measured at the result commit: bullets 1–3 are the code half; bullet 4's `grep -c "overlay" start-impl/SKILL.md impl-verify/SKILL.md` returns `2` and `4` against a guide-time re-read of `1` and `3` — higher for both — and both skills name the diff-derived route (`impl-verify/SKILL.md:61`, `start-impl/SKILL.md:456`); bullet 5's `python3 tools/skill_payload_budget.py` exits 0 with `TARGET_EXEMPTIONS` unchanged at `design-prototype` alone. The card's `What to do` step 3 was reverted at `6daa953` — see `## Deviations from plan` item 1. |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-22` | implemented | `f210a4c`; strongest test `tests.test_scratch_workspace_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-23` | implemented | `ee40443`; strongest test `tests.test_scratch_workspace_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24` | implemented | `fd7e669`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-25` | implemented | `38f2c90`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-26` | implemented | `1e60b2b`; strongest test `tests.test_review_cycle_change_brief_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-27` | implemented | `41c7214`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-28` | implemented | `8b2e70f`; strongest test `tests.test_falsifiable_card_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-29` | implemented | `9aeaa79`; strongest test `tests.test_node_runtime_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | implemented | `f1259f5`; strongest test `tests.test_protected_runtime_record` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-31` | implemented | `88502c9`; strongest test `tests.test_guide_me_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-32` | implemented | `18cf7b9`; strongest test `tests.test_guide_me_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-33` | implemented | `ad0ae54`; strongest test `tests.test_guide_me_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-34` | implemented | `c591941`; strongest test `tests.test_guide_me_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-35` | implemented | `c77f850`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-36` | implemented | `d9cd03f`; strongest test `tests.test_lightweight_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-37` | implemented | `08813bf`; strongest test `tests.test_version_consistency` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-38` | implemented | `c489b7e`; strongest test `tests.test_lightweight_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-39` | implemented | `57d991a`; strongest test `tests.test_naming_ceiling_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-40` | implemented | `e8d89b3`; strongest test `tests.test_review_cycle_phase_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-41` | implemented | `fb657b7`; strongest test `tests.test_finding_guard` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-42` | implemented | `b75bee0`; strongest test `tests.test_skill_behaviour` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-43` | implemented | `71c5911`; strongest test `tests.test_finding_guard` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-44` | implemented | `7a5d9f6`; strongest test `tests.test_dependency_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-45` | implemented | `2beb0de` (restore; first landed `86b2e35`, reverted `1296a2d`); strongest test `tests.test_prototype_delivery_handoff_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-46` | implemented | `595bac3`; strongest test `tests.test_skill_payload_budget` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-47` | implemented | `139f3dc`; strongest test `tests.test_report_content_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-48` | implemented | `edfc683`; strongest test `tests.test_brain_memory_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | implemented | `7ed7e08`; strongest test `tests.test_brain_memory_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-50` | implemented | `bfad054`; strongest test `tests.test_memory_curate_terminal_gate` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-51` | implemented | `9c25101`; strongest test `tests.test_vault_review_scope_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-52` | implemented | `7049070` plus the fixture half at `8306a85`; strongest test `tests.test_skill_behaviour` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-53` | implemented | `f331531` (re-run paired with `IMPL-54`; first attempt reverted `257c025`, original `ea7b43b`); strongest test `tests.test_report_content_contract` run with the produced report staged |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-54` | implemented | `f331531`; strongest test `tests.test_report_content_contract` run with the produced report staged, `Ran 206 tests`, OK |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-55` | implemented | `0395dd9`; strongest test `tests.test_report_content_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56` | implemented | `02bf446` (restore; first landed `b6c5196`, reverted `ecac415`); strongest test `tests.test_report_content_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57` | implemented | `f05991f`; strongest test `tests.test_probe_runner` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-58` | implemented | `ac6d678`; strongest test `tests.test_lightweight_contract` (no test module changed; the repair moves two briefs under `test_expected_owner_wins_every_brief`'s existing sweep) |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-59` | implemented | `02bf446` (restore; first landed `b023d80`, reverted `f9c2bc0`); strongest test `tests.test_report_content_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60` | implemented | `2be6c54`; strongest test `tests.test_probe_runner` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-61` | implemented | `49e991e`; strongest test `tests.test_lifecycle_gate_dispatch` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-62` | implemented | `c91936b`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-63` | implemented | `139f3dc`; strongest test `tests.test_report_content_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-64` | implemented | `28a2dd9`; strongest test `tests.test_finding_guard` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | implemented | `32a8f86`; strongest test `tests.test_brain_memory_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-72` | implemented | `321d811` (module half; its worker recorded 2/7 and was forbidden the fixture) plus the integrator's fixture re-records, closing at `ba25a0c` and corrected at `bd6263d`; strongest test `tests.test_skill_behaviour` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-73` | implemented | `8af8859`; strongest test `tests.test_skill_behaviour` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-74` | implemented | `02bf446` (restore; first landed `e7c868d`, reverted `deba107`); strongest test `tests.test_report_content_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-75` | implemented | `423bde5`; strongest test `tests.test_skill_behaviour` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-76` | implemented | `fccde65`; strongest test `tests.test_runtime_execution_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-66` | implemented | `2700978`; strongest test `tests.test_tests_review_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-67` | implemented | `2ba2bb6`; strongest test `tests.test_tests_review_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-68` | implemented | `2ba2bb6`; strongest test `tests.test_tests_review_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-69` | implemented | `2ba2bb6`; strongest test `tests.test_tests_review_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-70` | implemented | `2ba2bb6`; strongest test `tests.test_tests_review_contract` |
| `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-71` | implemented | `38a9009` (cherry-picked from `faff55b`); strongest test `tests.test_tests_review_contract`, which the commit grew by 171 lines alongside the conditional read in `extended-code-review/SKILL.md` and `latest-changes-review/SKILL.md`. This card's own worker report was **not preserved** — see `## Deviations from plan` item 12. |

Fix level: inline (1 occ.) for the great majority; shared mechanism (3+ occ.) for `IMPL-37` (the Python runtime precondition, stated in all three published gate-block copies), `IMPL-39` (the write ceiling and hop arithmetic, in every document that mints a chained name) and `IMPL-62` (protected-admission field sets derived from the producer instead of three copies).

The DoD figure each worker recorded is carried in its own table below rather than in the rows above, because seven of them do not agree with the guide's own checkbox count and a single number in the Evidence cell would have hidden that disagreement rather than reported it.

## Card readings

Each card's own `Read how`, re-run by that card's worker, with its `Value at emission`. The full ref
for each row is the matching `## Card results` row above. Three rows read `unavailable` and say why.

| Card | `Read how` re-run and `Value at emission` |
|------|-------------------------------------------|
| `IMPL-8` | Reading: re-ran the card's own `Read how` (entity-decoded) at the merged base — `python3 -c "import re;t=open('references/review-lifecycle.md',encoding='utf-8').read();s=t[t.index('### Re-measuring an aged ref'):];s=s[:s.index(chr(10)+'## ')];print(len(re.findall(r'economy&#124;evidence-only&#124;reasoning tier&#124;two stages&#124;mechanical',s,re.I)))"` → `0`, exactly the `Value at emission` of `0`. After the change the same command returns `2` (`two stages`, `mechanical`), satisfying the non-zero DoD. |
| `IMPL-9` | Reading: - IMPL-9 `Read how` re-run at base `2ed1276`: `0` — matches `Value at emission` `0`. After the change: `2`. - IMPL-10 `Read how` re-run at base `2ed1276`: `0` — matches `Value at emission` `0`. After the change: `3`. - Byte budget: `references/review-lifecycle.md` 28247 → 28960, delta **+713 bytes**. |
| `IMPL-10` | Reading: - IMPL-9 `Read how` re-run at base `2ed1276`: `0` — matches `Value at emission` `0`. After the change: `2`. - IMPL-10 `Read how` re-run at base `2ed1276`: `0` — matches `Value at emission` `0`. After the change: `3`. - Byte budget: `references/review-lifecycle.md` 28247 → 28960, delta **+713 bytes**. |
| `IMPL-11` | Reading: - IMPL-11 `Read how` re-run at base 4836089: `{'card_anchored': 30, 'non_card_agent_rung': 0}`. Value at emission: `{'card_anchored': 28, 'non_card_agent_rung': 0}` — load-bearing half reproduces exactly; the `card_anchored` control moved 28→30 through unrelated work, as the guide already recorded at `86969a2`. After the change: `{'card_anchored': 34, 'non_card_agent_rung': 4}` — non-zero, and the clause that moved it is the one resolving a rung for a cardless agent (M5 below proves it). - IMPL-80 source… |
| `IMPL-12` | Reading: `python3 -c "import re;t=open('session-learnings/SKILL.md',encoding='utf-8').read();s=t[t.index('## The five lenses'):t.index('### Validated emission barrier')];p=re.compile(chr(124).join(['model','rung','tier','economy','effort']),re.I);print({'lenses':len(re.findall(r'(?m)^\d+\. \*\*',s)),'launch_rung_vocabulary':len(p.findall(s))})"` — at my base commit before work: `{'lenses': 7, 'launch_rung_vocabulary': 0}`; after: `{'lenses': 8, 'launch_rung_vocabulary': 15}`. Emission value recorded in the card: `… |
| `IMPL-13` | Reading (card's own `Read how`, re-run by me): - At my base `cc38e98`, before any edit: `{'upward_bias_clauses': 5, 'downward_bias_clauses': 0}` — the `Value at emission` still reproduces on both halves, as the guide-time re-run at `86969a2` also recorded. - After my change: `{'upward_bias_clauses': 5, 'downward_bias_clauses': 1}`. |
| `IMPL-80` | Reading: - IMPL-11 `Read how` re-run at base 4836089: `{'card_anchored': 30, 'non_card_agent_rung': 0}`. Value at emission: `{'card_anchored': 28, 'non_card_agent_rung': 0}` — load-bearing half reproduces exactly; the `card_anchored` control moved 28→30 through unrelated work, as the guide already recorded at `86969a2`. After the change: `{'card_anchored': 34, 'non_card_agent_rung': 4}` — non-zero, and the clause that moved it is the one resolving a rung for a cardless agent (M5 below proves it). - IMPL-80 source… |
| `IMPL-81` | Reading: card `Read how` re-run verbatim from the repository root. At guide time / emission: `{'fallback_guards_on_file_existence': 1, 'resolver_exit_on_namespaceless_shared_config': 2}`. Before my change, re-run on the base tree: `{'fallback_guards_on_file_existence': 1, 'resolver_exit_on_namespaceless_shared_config': 2}` (matches the emission value). After my change: `{'fallback_guards_on_file_existence': 0, 'resolver_exit_on_namespaceless_shared_config': 2}` — the first cell moved 1 → 0 as required; the second… |
| `IMPL-82` | Reading: re-run verbatim from the repository root. Value at emission (copied from the card): `{'skills_using_paste_ready': 7, 'runnable_successor_in_terminal_block': 0}`. Re-run before my edit on the recovered base: `{'skills_using_paste_ready': 7, 'runnable_successor_in_terminal_block': 0}` — identical, so the emission reading still holds at 4836089. Re-run at the result commit: `{'skills_using_paste_ready': 8, 'runnable_successor_in_terminal_block': 1}`. The `8` is the DoD-permitted value: `start-impl/SKILL.md`… |
| `IMPL-83` | Reading: the card's own `Read how` re-run verbatim at HEAD prints `{'context_bound_to_a_recorded_reading': 1, 'definition_of_done_bound_to_a_recorded_reading': 2}`, exit `0`. `Value at emission` (at `7caa24a`): `{'context_bound_to_a_recorded_reading': 1, 'definition_of_done_bound_to_a_recorded_reading': 0}` — re-run on the base commit before any edit reproduced that emission value exactly, so the second key moved `0 → 2`, the target the DoD names. The two DoD-regex alternatives matched are the `Definition of Done`… |
| `IMPL-85` | Reading: card's `#### Reading at guide time` command re-run verbatim. - Before the change: `{'gate_reader_modules_that_are_editable_test_modules': 7, 'clauses_binding_a_reddened_reader_to_a_blocked_role': 0}` — identical to the recorded `Value at emission`. - After the change: `{'gate_reader_modules_that_are_editable_test_modules': 7, 'clauses_binding_a_reddened_reader_to_a_blocked_role': 1}` — the DoD's `7` and `≥ 1` (was `0`). |
| `IMPL-14` | Reading: card `Read how`, re-run verbatim — `python3 -c "import re;t=open('references/runtime-execution.md',encoding='utf-8').read();print(len(re.findall(r'execution runtime&#124;dispatch(?:ed)? to (?:another&#124;a different) runtime&#124;delegat',t,re.I)))"` → **14** at the commit (`0` before the change). Value at emission: `0`. The same reader is now asserted non-zero in-test as `EXECUTOR_AXIS_READER`. |
| `IMPL-15` | Reading (the card's own `Read how`, re-run verbatim): `python3 -c "import re;t=open('references/runtime-execution.md',encoding='utf-8').read();print(len(re.findall(r'externally executed&#124;external executor&#124;delegated card',t,re.I)))"` - Value at emission: `0` - At my base commit b491fd6, before my change: `2` (IMPL-14 had already landed "A delegated card is an implementation card…") - After my change: `6` The DoD asks only for non-zero, which holds; the emission value of `0` is stale relative to the base because the… |
| `IMPL-16` | Reading (card's own `Read how`, re-run by me at the delivered tree): `python3 -c "import re;s=open('.claude/settings.json',encoding='utf-8').read();a=open('references/baseline-allowlist.md',encoding='utf-8').read();print({'grant':len(re.findall(r'codex',s,re.I)),'bypass_refused':len(re.findall(r'dangerously-bypass-approvals',a,re.I))})"` Output: `{'grant': 1, 'bypass_refused': 1}`. Value at emission: `{'grant': 0, 'bypass_refused': 0}`. Both non-zero, as DoD 1 requires. |
| `IMPL-17` | Reading: - **IMPL-84, source `Read how`** (re-run verbatim): `{'operator_selectable_delegation_scope': 4, 'hardcoded_tier_ceiling_on_delegation': 1}`. Value at emission: `{'operator_selectable_delegation_scope': 0, 'hardcoded_tier_ceiling_on_delegation': 1}`. Measured pre-card on this tree (i.e. at `a1638b6`, after `IMPL-14`/`IMPL-15` landed): `{'operator_selectable_delegation_scope': 0, 'hardcoded_tier_ceiling_on_delegation': 2}` — the emission `1` was read at `7caa24a`, before the axis existed. - **IMPL-84, card… |
| `IMPL-18` | Reading: re-ran the card's own `Read how` verbatim. Before: `{'Think Before Coding': 0, 'Simplicity First': 0, 'Surgical Changes': 0, 'Goal-Driven Execution': 0}` — identical to the recorded `Value at emission`. After: `{'Think Before Coding': 2, 'Simplicity First': 1, 'Surgical Changes': 1, 'Goal-Driven Execution': 2}` — the DoD target. |
| `IMPL-84` | Reading: - **IMPL-84, source `Read how`** (re-run verbatim): `{'operator_selectable_delegation_scope': 4, 'hardcoded_tier_ceiling_on_delegation': 1}`. Value at emission: `{'operator_selectable_delegation_scope': 0, 'hardcoded_tier_ceiling_on_delegation': 1}`. Measured pre-card on this tree (i.e. at `a1638b6`, after `IMPL-14`/`IMPL-15` landed): `{'operator_selectable_delegation_scope': 0, 'hardcoded_tier_ceiling_on_delegation': 2}` — the emission `1` was read at `7caa24a`, before the axis existed. - **IMPL-84, card… |
| `IMPL-19` | Reading: - Card's `Read how` (verbatim): `gh api 'repos/:owner/:repo/actions/workflows/tests.yml/runs?per_page=20' --jq '[.workflow_runs[]&#124;select(.conclusion=="success")]&#124;length'` - Re-run 2026-09-03 by this agent: stdout `0`, exit `0`. - `Value at emission` (verbatim): `0`. Unchanged — `tests.yml` still has zero successful runs in its newest 20, so the release-gate statement the card adds is currently true. - Card step 3 billing read, re-run: `gh api /users/mkoslacz/settings/billing/actions` → exit `1`; stdout `{… |
| `IMPL-20` | Reading: `Value at emission` (verbatim) `83%`. The card's `Read how` is `python3 tools/concurrent_test_run.py` followed by `python3 -m coverage report --include='references/scratch_workspace.py' &#124; tail -1 &#124; awk '{print $NF}'`. The launch brief forbids the whole-tree run (the orchestrator owns it at the wave gate), so I ran the coverage-equivalent subset: `python3 -m coverage run --branch -m unittest tests.test_scratch_workspace_contract tests.test_managed_probe_entrypoint_contract tests.test_binding_behaviour_clai… |
| `IMPL-21` | Reading: `Read how` = `grep -c "overlay" start-impl/SKILL.md impl-verify/SKILL.md`. Re-run by me at the expected base b8bb38dc before any edit: `start-impl/SKILL.md:1`, `impl-verify/SKILL.md:3`. `Value at emission` (verbatim): `start-impl/SKILL.md:3`, `impl-verify/SKILL.md:3` — so the start-impl count had fallen from 3 to 1 since emission, matching the guide-time re-read. After this card: `start-impl/SKILL.md:2`, `impl-verify/SKILL.md:4` — higher than the guide-time re-read for both, and both name the diff-derived… |
| `IMPL-22` | Reading: card's verbatim `Read how` re-run — `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_serial_probes_reuse_one_workspace tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_all_catchable_exit_paths_remove_owned_workspace tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_next_run_reaps_only_stale_marked_workspaces` → `...` / `Ran 3 tests in 31.880s` / `OK`, exit 0. Value at emission (verbatim): "command fails because `te… |
| `IMPL-23` | Reading (card's own `Read how`, re-run verbatim): `python3 -m unittest tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_preserves_functional_probe_contract tests.test_scratch_workspace_contract.ScratchWorkspaceContractTests.test_worktree_recovery_preserves_foreign_temp_data` Output: `..` / `Ran 2 tests in 8.804s` / `OK` Value at emission (verbatim): "The named tests do not exist at `4e07879`; the committed predecessor guide mandates full clones and incorrectly preserves a blanket w… |
| `IMPL-24` | Reading (card's own `Read how`, re-run in this worktree): - Command: `python3 -c "import re,pathlib; t=pathlib.Path('references/runtime-execution.md').read_text(); print([h for h in re.findall(r'^#{2,3} .+', t, re.M) if re.search(r'concurren&#124;overlap&#124;simultan&#124;schedul', h, re.I)])"` - Value at emission (verbatim): `[]` - Before my change, at base bd3c13d: `[]` — unchanged from emission - After: `['## Cross-invocation concurrency']` |
| `IMPL-25` | Reading: card's own `Read how`, re-run verbatim on the delivered tree — `python3 -c "import pathlib,glob,re; p=re.compile(r'two verifications&#124;two measuring runs&#124;second measurement into', re.I); print(sorted(f for f in glob.glob('*/SKILL.md')+glob.glob('references/*.md')+['CLAUDE.md','AGENTS.md'] if p.search(pathlib.Path(f).read_text())))"` -> `['references/runtime-execution.md']`. `Value at emission`: `[]`. Note: this reader already returned `['references/runtime-execution.md']` at my base commit, because IMPL-24'… |
| `IMPL-26` | Reading: card's own `Read how`, re-run verbatim at my final tree — `python3 -c "import re,pathlib; t=pathlib.Path('review-cycle/SKILL.md').read_text(); print([h for h in re.findall(r'^#{2,3} .+', t, re.M) if re.search(r'schedul&#124;concurren&#124;overlap&#124;parallel', h, re.I)])"` Output: `['## Scheduling the next invocations']`. `Value at emission` (verbatim): `[]`. Guide-time re-read was also `[]`; the observable moved from empty to a one-element list naming the new heading. |
| `IMPL-27` | Reading: `python3 -c "import pathlib; t=pathlib.Path('references/runtime-execution.md').read_text(); s=t.split('## Isolated workspace')[1].split('## Shared working directory')[0]; print('ff-only' in s)"` → `True` (value at emission: `False`; re-read at guide time: `False`). |
| `IMPL-28` | Reading: card `Read how` re-run verbatim — `python3 -c "import subprocess as s;a=['discriminat','falsifiab','non-?inert','vacuous'];b=['expected effect','read how'];A=chr(124).join(a);B=chr(124).join(b);pat='(%s).{0,120}(%s)&#124;(%s).{0,120}(%s)'%(A,B,B,A);r=s.run(['git','grep','-l','-i','-E',pat,'--','tests/','references/*.md','*/SKILL.md'],capture_output=True,text=True);print(sorted(x for x in r.stdout.split() if x))"`. At the base commit before any work: `[]`, exit 0 — identical to the recorded `Value at emission`… |
| `IMPL-29` | Reading (the card's own `Read how`, re-run by me): - Before my change, at bd3c13d: `{'engines': '>=22', 'engines_accepts': [22, 24, 26], 'gate_accepts': [22]}` - `Value at emission` (verbatim from the card): `{'engines': '>=22', 'engines_accepts': [22, 24, 26], 'gate_accepts': [22]}` — my pre-change re-run is identical to it. - After my change, at aa4b024: `{'engines': '>=22', 'engines_accepts': [22, 24, 26], 'gate_accepts': [22, 24, 26]}` — `gate_accepts` now equals `engines_accepts`, which is DoD item 1. |
| `IMPL-30` | Reading (the card's own `Read how`, re-run by me at base `bba79df`, exit 0): `python3 -c 'from pathlib import Path;t=Path("references/runtime-execution.md").read_text(encoding="utf-8");a=t.split("## Protected independent admission",1)[1].split("## Step 1",1)[0];b=a.split("### Pre-admission blocked disposition",1)[1];print({"capability_preflight":"capability preflight" in a.casefold(),"blocked_launch_call":"launch call" in b.casefold()})'` Output: `{'capability_preflight': True, 'blocked_launch_call': True}` Value… |
| `IMPL-31` | Reading: `python3 -c 'from pathlib import Path;t=Path("guide-me/SKILL.md").read_text(encoding="utf-8");s=t.split("## Step 4 — emit the walkthrough",1)[1].split("## What this skill never does",1)[0];print({"recommendation_field":s.count("Recommendation:"),"recommendation_reason_field":s.count("Recommendation reason:"),"short_code_field":s.count("Code:"),"all_recommended":s.casefold().count("all-recommended")+s.casefold().count("all recommended"),"eli5_field":s.count("ELI5:")})'` → `{'recommendation_field': 2, 'reco… |
| `IMPL-32` | Reading: `Read how` re-run verbatim at the delivery tree → `{'recommendation_field': 2, 'recommendation_reason_field': 2, 'short_code_field': 1, 'all_recommended': 3, 'eli5_field': 1}`. `Value at emission`: short code `0`. The observable moved 0 → 1; every other field stayed ≥ 1. Same command at the base commit (pre-card file) printed `short_code_field: 0`. |
| `IMPL-33` | Reading: `python3 -c 'from pathlib import Path;t=Path("guide-me/SKILL.md").read_text(encoding="utf-8");s=t.split("## Step 4 — emit the walkthrough",1)[1].split("## What this skill never does",1)[0];print({"recommendation_field":s.count("Recommendation:"),"recommendation_reason_field":s.count("Recommendation reason:"),"short_code_field":s.count("Code:"),"all_recommended":s.casefold().count("all-recommended")+s.casefold().count("all recommended"),"eli5_field":s.count("ELI5:")})'` at base f9c2bc0, exit 0: `{'recommen… |
| `IMPL-34` | Reading: `python3 -c 'from pathlib import Path;t=Path("guide-me/SKILL.md").read_text(encoding="utf-8");s=t.split("## Step 4 — emit the walkthrough",1)[1].split("## What this skill never does",1)[0];print({"recommendation_field":s.count("Recommendation:"),"recommendation_reason_field":s.count("Recommendation reason:"),"short_code_field":s.count("Code:"),"all_recommended":s.casefold().count("all-recommended")+s.casefold().count("all recommended"),"eli5_field":s.count("ELI5:")})'` → `{'recommendation_field': 2, 'reco… |
| `IMPL-35` | Reading: card `Read how` re-run at the delivery tree — `{'capability_preflight': True, 'blocked_launch_call': True}`. Value at emission (verbatim): `blocked_launch_call: False`. Guide-time re-run recorded `{'capability_preflight': True, 'blocked_launch_call': True}` at HEAD `86969a2`; the reader is reference-text-only and so was already True before this card — the card's real deliverable is the guard that keeps it True, demonstrated by the two reddening mutations above. |
| `IMPL-36` | Reading: the card's own `Read how`, re-run verbatim at the delivery tree (pipe decoded as `g&#124;set(...)`), exit 0: `loop-measure-ref-reach=--no-merged,branch,rev-list of 15; open-threads-sweep=--no-merged,branch,rev-list of 15` `Value at emission`, verbatim: `loop-measure-ref-reach=none of 15; open-threads-sweep=--no-merged,branch,rev-list of 15 (read at HEAD f83ebb8, clean tree)`. The left half moved from `none` to three tokens while `open-threads-sweep` is unchanged, and the whole non-empty result comes from `revi… |
| `IMPL-37` | Reading: card's own `Read how` re-run verbatim at the delivery tree, exit 0: `{'CLAUDE.md': {'node_runtime_lines': 3, 'python_env_lines': 1, 'python3_commands': 11}, 'README.md': {'node_runtime_lines': 3, 'python_env_lines': 1, 'python3_commands': 11}, 'AGENTS.md': {'node_runtime_lines': 3, 'python_env_lines': 1, 'python3_commands': 11}}` Value at emission (verbatim): `exit 0; {'CLAUDE.md': {'node_runtime_lines': 3, 'python_env_lines': 0, 'python3_commands': 11}, 'README.md': {'node_runtime_lines': 3, 'python_env_… |
| `IMPL-38` | Reading: card's `Read how` re-run verbatim. Before: `retired-recipe 1 dispatcher 0`. After: `retired-recipe 0 dispatcher 2`. Value at emission: `retired-recipe 1 dispatcher 0 (at f83ebb8, tracked tree clean)`. |
| `IMPL-39` | Reading: the card's own `Read how` re-run verbatim from the repository root. - At the expected base bba79df, clean tree, exit 0: `{'write_ceiling_bytes': 229, 'shortest_chain_hop_bytes': 25, 'naming_docs_read': 4, 'naming_docs_stating_the_ceiling': 1, 'deepest_writable_basename_bytes': 209, 'chain_hops_left_there': 0}` — the pre-card 1 comes from `references/review-lifecycle.md:35`'s existing "255-byte ceiling" phrase, which matches the finding's regex but not the derived ceiling; the guide-time value recorded 0 a… |
| `IMPL-40` | Reading: card's own `Read how` re-run verbatim from the repository root at HEAD `fd7e669`, clean tree, exit 0 — before the change: `{'printout_fields': 22, 'global_set_fields': 3, 'full_enumeration': 3, 'bounded_stand_in': 0}`, identical to the `Value at emission` (`{'printout_fields': 22, 'global_set_fields': 3, 'full_enumeration': 3, 'bounded_stand_in': 0} — exit 0, run from the repository root at f83ebb8`) and to the guide-time re-run at `86969a2`. After the change, same command, exit 0: `{'printout_fields': 22… |
| `IMPL-41` | Reading: the card's own `Read how` (the in-process `check` with `pathlib.Path.read_bytes` instrumented), re-run verbatim from the repository root, clean tree: - at the expected base `b8bb38d`: `parsed 824 of 824 files; 18067094 of 18067094 bytes` - at the delivery commit `12cb21b`: `parsed 824 of 824 files; 18067094 of 18067094 bytes` - `Value at emission`, verbatim: `parsed 779 of 779 files; 14839771 of 14839771 bytes` The two sides are still at parity at the repository root, and will stay so until a fully-closed… |
| `IMPL-42` | `Read how` re-run verbatim at `bba79df`, clean tree, exit 0: `(4, 569930, 282721, 170000)`. `Value at emission`: `(4, 469910, 248987, 137000)`. Chain length unchanged at 4; mandatory-path total +100,020 B, distinct +33,734 B, recorded `delivery` ceiling 137,000 -> 170,000 B between emission and that base, none of it from this card. |
| `IMPL-43` | Reading: the card's `Read how` (the AST/regex closure-vs-emission literal census over non-test tracked `*.py`) re-run verbatim from a scratchpad script — before my change on this tree: `closure-side 0 emission-side 3 readers 18`; **after: `closure-side 6 emission-side 6 readers 18`**. Value at emission recorded in the card: `closure-side 0 emission-side 3 readers 17` (at f83ebb8). The `readers` count is 18 rather than 17 because the tree gained `references/learning_report_guard.py` between f83ebb8 and this base; t… |
| `IMPL-44` | Reading (card's own `#### Reading at guide time`): - `Read how`: `re-run this skill's admissibility check`. `Value at emission`: `inadmissible`. - Re-run now: the source row is `docs/audits/code-review-report-v15.md#CR-05`'s `## Expected effects` entry — observable "declared `dev` pins whose installed version differs", `Read how` the `python3 -c "import tomllib,importlib.metadata as m; …"` count, `Value at emission` `2`. I re-ran that exact command on this tree at `1296a2d`; output: `2`. It remains **inadmissible*… |
| `IMPL-45` | Reading (card's own `Read how`, the four-brief matcher, re-run by me): - Before my change: `EN [('impl-guide', 2.5892857142857144), ('design-prototype', 1.6292857142857142), ('outcome-review', 1.3792857142857142), ('conversion-review', 0.5876190476190476)]` / `PL_no_diac [('design-prototype', 1.0), ('learn-project', 1.0), ('impl-guide', 0.25), ('outcome-review', 0.25)]` / `PL_diac [('design-prototype', 2.0), ('review-cycle', 1.25), ('learn-project', 1.0), ('impl-guide', 0.25)]` / `bare_PL [('design-prototype', 2.0… |
| `IMPL-46` | Reading: card `Read how` = `re-run this skill's admissibility check`, `Value at emission` = `inadmissible`. Re-ran the emission-time command verbatim, `bash -c 'ls -d session-learnings 2>/dev/null &#124;&#124; echo absent; python3 tools/skill_payload_budget.py 2>/dev/null &#124; head -1'` → `session-learnings` then `brain-memory 26111 B ok` — the discovery half still returns an unrelated skill, confirming the emission value `inadmissible` for that command. Corrected two-part reading (DoD item 3), two separate commands, neither p… |
| `IMPL-47` | Reading: - IMPL-47 `Read how` re-run: `grep -cEi 'No commit may land between the last writer.s terminal event and admission' references/runtime-execution.md` → `1`; `grep -nEi` locates it at `references/runtime-execution.md:264`. Value at emission: `inadmissible`. The card's admissibility half is now enforced by the sweep rather than asserted: with the boundary removed the sweep reddens on the existing corpus with **41 subtest failures across 21 committed reports** (measured in-process by patching `tracked_report_… |
| `IMPL-48` | Reading: re-ran the card's own `Read how` verbatim. `vault_root` resolved from `~/.config/plumbrule/config.json` → `/Users/botmateusz/workspaces/obsidian/brain`. ``` 10405 …/AI/__manifest.md 40247 …/AI/Working-Agreement.md 13783 …/AI/Owner-Profile.md 64435 total --- 40247 …/AI/Working-Agreement.md ``` Value at emission: `63,204 B total; 39,016 B agreement; 984 B headroom`. Current: 64,435 B total; 40,247 B agreement; **headroom is now −247 B — the agreement has crossed the 40,000 B bound since emission.** Under th… |
| `IMPL-49` | Reading: the card's `Read how` is `structural session scan grouped by root task and record profile`; emission value `median 5,421 B / 680 words; p90 8,948 B / 1,135 words; peak 45/day; no thin profile`. Re-run read-only over the operator's vault resolved from `~/.config/plumbrule/config.json` → `brain_memory.vault_root`, 516 notes: ``` notes: 516 median: 5,425 B / 552 words p90: 9,036 B / 920 words peak/day: 45 (2026-08-14) max receipts for one root task: 3 profiles declared: {'<none>': 516} record_type spread: 10… |
| `IMPL-50` | Reading: card's `Read how` = `wc -c AI/Sessions/__index.md`; compare `notes:` with session files; derive inbound `supersedes`; inspect Current State frontmatter. Re-run against `/Users/botmateusz/workspaces/obsidian/brain` (resolved from `~/.config/plumbrule/config.json`) on 2026-09-03: - `wc -c .../AI/Sessions/__index.md` → `213573` - `grep -m1 '^notes:' …/__index.md` → `notes: 469`; `ls …/AI/Sessions &#124; wc -l` → `518` ⇒ lag **49 notes** - inbound `supersedes` derivation: 84 notes declare `supersedes:`; `grep -c '… |
| `IMPL-51` | Reading (the card's own `Read how`, re-run): the emission recipe — "invoke `vault-review` on an `AI/`-only fixture and sum loaded instructions/prefixes" — is not a literal command, so I ran its mechanical equivalent on this tree: - `python3 -c "from tests.test_skill_behaviour import invocation_files, invocation_bytes; ..."` → 12 mandatory files, **86,292 B** mandatory instruction path before my change (89,347 B after). - `python3 tools/context_packet.py full-prefix --toolkit-root . &#124; wc -c` → **20,555 B** per agen… |
| `IMPL-52` | Reading: card `Read how` re-run verbatim — `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes, load_fixture;b=load_fixture('context-budget.json')['families']['delivery'];print(b['ceiling_bytes'], invocation_bytes('start-impl'))"` -> `170000 159272`. Value at emission: ceiling 78000, live 77283 (717 B, 0.9%). Both ceiling and live figure have moved since emission; the defect the card names (headroom read by nothing) is still present at `1296a2d`. |
| `IMPL-53` | Reading: - `IMPL-53`'s `Read how`, re-run verbatim. `python3 references/finding_guard.py open --root .` — the four planned refs `docs/audits/code-review-report-v12.md#CR-01`, `#CR-03`, `#CR-05`, `#CR-15` produce **zero rows** (`grep -c 'code-review-report-v12.md#'` → `0`); at emission all four read `not attempted`. They were re-planned in `docs/impl-guides/code-review-report-v12-impl-guide-20260807-1001.md`, which carries its own implementation and verification reports, and none is open today. The second half is u… |
| `IMPL-54` | Reading: `python3 references/finding_guard.py open --root . &#124; grep 20260805-1022` (exit 0) returns **20 rows**, none of them `CR-`: 8 `unplanned … no guide` rows (`IV-13`, `IV-14`, `IV-15` on the `…-1301` chain; `IV-20`, `IV-21`, `IV-22`, `IV-23`, `IV-24`, `IV-25`, `IV-28` on `…-1147`), 10 `verification open … :partial` rows, and 2 `verification open … :not checked` rows for `…-1147.md#IV-26` and `#IV-27` against `merged-review-v5-impl-guide-20260901-1244-verify-report-20260901-1551.md`. Value at emission: `3 card… |
| `IMPL-55` | Reading: `grep -ci "workflow_dispatch\&#124;tag push\&#124;branch creation\&#124;first push" docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-impl-report-20260805-0903.md` → **`0`** (exit 1); `grep -c "IMPL-1" <same>` → **`6`**. Value at emission: "as printed — present at `fb089ef`". Re-measured today: unchanged — the report still names no event class while mentioning `IMPL-1` six times. |
| `IMPL-56` | Reading: the card's `Read how` is "count the table's rows, then count the guide's DoD bullets containing the word `probe`", emission value "5 recorded rows against 11 DoD-named probes; IMPL-3, IMPL-5 and IMPL-7's second direction have none, and all three cards are recorded at 6/6". Re-run at 1296a2d against the same two artifacts (`…-impl-guide-20260806-2039.md` and its `…-impl-report-20260806-2318.md`): the `## Probe results` table carries 6 pipe rows of which 1 is the header, i.e. **5 recorded rows** — the emiss… |
| `IMPL-57` | Reading (card's own `Read how`, re-run at base bd3c13d): - `grep -rn "re-specif" references/*.md start-impl/SKILL.md impl-verify/SKILL.md &#124; wc -l` → `0` - `start-impl/SKILL.md:366-367` at that HEAD sat inside the implementation-report `Reasoning tier applied` / `Agent bases` fields; the sentence the card means is the `## Probe results` clause `…or a raw total; report mismatches.` (line 435 pre-change). - Value at emission: `0 matches; the only published sentence is "report a mismatch rather than rounding it up"` —… |
| `IMPL-58` | Reading (`Read how`, re-run verbatim from the repository root): - At base bd3c13d, before the change: `impl-guide <- Plan-only: emit the review cycle as a ` and `impl-guide <- Change checkout to add a retry action ` — exactly the recorded **Value at emission**. - At ff26b8b, after the change: `review-cycle <- Plan-only: emit the review cycle as a ` and `review-cycle <- Change checkout to add a retry action `. |
| `IMPL-59` | Reading: card's `Read how` re-run verbatim from the repository root — `bash -c 'ls -1d */SKILL.md &#124; wc -l; ls -1d "$HOME"/.claude/skills/*/ &#124; wc -l; ls -1d "$HOME"/.codex/skills/*/ &#124; wc -l'` → `29`, `29`, `29`. Value at emission: `27`, `20`, `20`. The counts are now equal on this machine, which is the card's own point: nothing keeps them equal and nothing recorded them, so the reading is per-machine state a committed artifact never held. |
| `IMPL-60` | Reading (the card's own `Read how`, re-run verbatim at the base commit `fd7e6692`, owner `verifier:iv04-remeasure`, spec written and removed as the card specifies): - Value at emission: verdict `mismatch` with an empty set of red tests (`—`), twice. - What the re-run actually returned: **not a measurement of the emission value**. The child's JSON is `"verdict":"refused"` with `"reasons":["command-timeout: 'python3 -m unittest tests.test_finding_guard' did not finish within the 900s bound and was killed, so no measurem… |
| `IMPL-61` | Reading (card's own `Read how`, re-run at base fd7e669): `{'target_relative_recipes': 0, 'resolved_toolkit_recipes': 3, 'planned_argv': ['/usr/local/opt/python@3.14/bin/python3.14', '<worktree>/references/finding_guard.py', 'check', '--root', '<worktree>', '--base', 'HEAD'], 'planned_cwd': 'toolkit'}` Value at emission: target-relative `3`; resolved-toolkit `0`; planned guard target-relative. The recipe half had already landed before this card; the measurement half is what this workstream added. |
| `IMPL-62` | Reading (the card's own `Read how`, re-run at HEAD b8bb38dc before work): `python3 -c 'import re,subprocess;from pathlib import Path;c=Path("references/runtime-execution.md").read_text(encoding="utf-8");k=re.search(r"^([a-z_]+) = \{accepted_effort",c,re.M).group(1);ps=subprocess.run(["git","ls-files","-z","--","tools/*.py","references/*.py"],capture_output=True).stdout.decode().split(chr(0));h=[p for p in ps if p and k in Path(p).read_text(encoding="utf-8")];print({"key":k,"producer_surface_hits":h})'` Output: `{'… |
| `IMPL-63` | Reading: - IMPL-47 `Read how` re-run: `grep -cEi 'No commit may land between the last writer.s terminal event and admission' references/runtime-execution.md` → `1`; `grep -nEi` locates it at `references/runtime-execution.md:264`. Value at emission: `inadmissible`. The card's admissibility half is now enforced by the sweep rather than asserted: with the boundary removed the sweep reddens on the existing corpus with **41 subtest failures across 21 committed reports** (measured in-process by patching `tracked_report_… |
| `IMPL-64` | Reading: the card's own `Read how` re-run verbatim — `python3 -c 'import json; from tests.support import load_guard; g=load_guard("finding_guard_conflict_probe"); h={k:"x" for k in g.HANDOFF_FIELDS}; ref="docs/impl-guides/guide.md#IMPL-01"; old=g.Artifact("docs/impl-guides/old-verify.md",handoff=h,verifications={ref:"verified"}); new=g.Artifact("docs/impl-guides/new-verify.md",handoff=h,verifications={ref:"blocked"}); errors=g._silent_downgrades({new.path},{new.path:new},g.Analysis([old,new],[])); print(json.dumps… |
| `IMPL-65` | Reading (the card's own `Read how`, re-run): - **Read how:** "run setup/doctor contract tests for local stdio `main` and SSH profiles; timed status/query fixture" - **Value at emission:** `current doctor rejects the live-shaped local profile; audit semantic calls exceeded 150 s` - **Re-run output:** `python3 -m unittest tests.test_brain_memory_contract.BrainMemoryProfileContractTests` → `Ran 8 tests in 30.038s`, `OK` (covers the local-stdio `main` render, both clients' strict-SSH render, the mixed/missing/altered… |
| `IMPL-72` | `Read how` re-run at `b75bee0` and again at `0c60dfb`: `['delivery', 'experience', 'memory', 'review']`. `Value at emission`: `['delivery', 'experience', 'memory', 'review']` — unchanged, and it could not move from the worker's file scope, because the observable reads `context-budget.json`, which the worker was forbidden to edit. Live maxima at `b75bee0`: review `(140208, redo-code-review)` vs recorded 138369; delivery `(157975, start-impl)` vs 155793; experience `(133706, conversion-review)` vs 132648; design `(5… |
| `IMPL-73` | Reading: `python3 -c "import glob,re;forbid=sum(len(re.findall(r'nohup&#124;detached (?:launch&#124;process)&#124;survives? (?:a )?(?:workflow )?(?:stop&#124;cancellation)',open(f,encoding='utf-8').read(),re.I)) for f in sorted(glob.glob('references/*.md')+glob.glob('*/SKILL.md')));encourage=len(re.findall(r'Background a command',open('start-impl/SKILL.md',encoding='utf-8').read()));print({'detachment_rules':forbid,'background_instructions':encourage})"` → `{'detachment_rules': 8, 'background_instructions': 1}`. Value at emission: `{… |
| `IMPL-74` | Reading: card `Read how` re-run at the delivered tree → `{'standalone_gate_rules': 3, 'documented_mandated_gate_invocations': 13}`. Value at emission: `{'standalone_gate_rules': 0, 'documented_mandated_gate_invocations': 12}`. Re-run at my base commit `257c0254` **before any edit**: `{'standalone_gate_rules': 0, 'documented_mandated_gate_invocations': 13}`. |
| `IMPL-75` | Reading (the card's own `Read how`, re-run by me): - Value at emission: `{'durable_read_only_agent_rules': 0, 'files_instructing_an_agent_launch': 10}` - At my base `deba107` before any work: `{'durable_read_only_agent_rules': 3, 'files_instructing_an_agent_launch': 11}` - After my change: `{'durable_read_only_agent_rules': 4, 'files_instructing_an_agent_launch': 11}` |
| `IMPL-76` | Reading: card `Read how` re-run verbatim at base 1296a2d before the edit → `{'caller_precondition_clauses': 0, 'post_hoc_recovery_clauses': 6}`, exactly the emission value `{'caller_precondition_clauses': 0, 'post_hoc_recovery_clauses': 6}`. Re-run after the edit at 485f954 → `{'caller_precondition_clauses': 3, 'post_hoc_recovery_clauses': 6}`. |
| `IMPL-66` | Reading (`#OP-07`, re-run by me, not inherited): - Read how: `python3 -c "import glob,os;s=sorted(os.path.dirname(p) for p in glob.glob('*/SKILL.md'));print(len(s),'tests-review' in s)"` - Value at emission: `29 False` - Output at my base commit (computed over the pristine `HEAD` tree, tracked files only): `29 False` — matches emission exactly - Output after this card, re-run post-commit: `30 True` — the DoD's required value |
| `IMPL-67` | Reading (each card's own `Read how`, re-run from the worktree at the delivered tree): - `#OP-08` — value at emission `1`; re-run output `12`. - `#OP-09` — value at emission `{'references/quality-feedback-loop.md': [], 'references/review-areas.md': [], 'references/worker-execution-protocol.md': []}`; re-run output `{'references/quality-feedback-loop.md': ['per-test duration', 'distribution', 'mean', 'median', 'distribution', 'percentile', 'p90', 'p80', 'per-test duration', 'distribution'], 'references/review-areas.… |
| `IMPL-68` | Reading (each card's own `Read how`, re-run from the worktree at the delivered tree): - `#OP-08` — value at emission `1`; re-run output `12`. - `#OP-09` — value at emission `{'references/quality-feedback-loop.md': [], 'references/review-areas.md': [], 'references/worker-execution-protocol.md': []}`; re-run output `{'references/quality-feedback-loop.md': ['per-test duration', 'distribution', 'mean', 'median', 'distribution', 'percentile', 'p90', 'p80', 'per-test duration', 'distribution'], 'references/review-areas.… |
| `IMPL-69` | Reading (each card's own `Read how`, re-run from the worktree at the delivered tree): - `#OP-08` — value at emission `1`; re-run output `12`. - `#OP-09` — value at emission `{'references/quality-feedback-loop.md': [], 'references/review-areas.md': [], 'references/worker-execution-protocol.md': []}`; re-run output `{'references/quality-feedback-loop.md': ['per-test duration', 'distribution', 'mean', 'median', 'distribution', 'percentile', 'p90', 'p80', 'per-test duration', 'distribution'], 'references/review-areas.… |
| `IMPL-70` | Reading (each card's own `Read how`, re-run from the worktree at the delivered tree): - `#OP-08` — value at emission `1`; re-run output `12`. - `#OP-09` — value at emission `{'references/quality-feedback-loop.md': [], 'references/review-areas.md': [], 'references/worker-execution-protocol.md': []}`; re-run output `{'references/quality-feedback-loop.md': ['per-test duration', 'distribution', 'mean', 'median', 'distribution', 'percentile', 'p90', 'p80', 'per-test duration', 'distribution'], 'references/review-areas.… |
| `IMPL-71` | `unavailable` — this card's worker report was not preserved; see `## Deviations from plan`. |

## Card DoD readings

The worker-reported figure beside the count of `#### Definition of Done` checkboxes the guide's own
card actually carries, derived with `guide_card_dod_bullets` — the same reader
`tests/test_report_content_contract.py` uses. Seven rows disagree; that disagreement is a real
finding about how workers enumerate a DoD and is reported rather than smoothed over.

| Card | Worker-reported | Guide checkboxes | Agree |
|------|-----------------|------------------|-------|
| `IMPL-8` | 6/6 | 6 | yes |
| `IMPL-9` | 4/5 | 5 | yes |
| `IMPL-10` | 4/4 | 4 | yes |
| `IMPL-11` | 6/6 | 6 | yes |
| `IMPL-12` | 6/6 | 6 | yes |
| `IMPL-13` | 6/6 | 6 | yes |
| `IMPL-80` | 9/9 | 10 | **no** — enumerations differ |
| `IMPL-81` | 9/9 | 10 | **no** — enumerations differ |
| `IMPL-82` | 8/8 | 9 | **no** — enumerations differ |
| `IMPL-83` | 8/8 | 8 | yes |
| `IMPL-85` | 8/8 | 8 | yes |
| `IMPL-14` | 7/7 | 7 | yes |
| `IMPL-15` | 6/6 | 6 | yes |
| `IMPL-16` | 5/5 | 5 | yes |
| `IMPL-17` | 7/8 | 6 | **no** — enumerations differ |
| `IMPL-18` | 7/7 | 7 | yes |
| `IMPL-84` | 9/9 | 9 | yes |
| `IMPL-19` | 7/7 | 7 | yes |
| `IMPL-20` | 6/6 | 6 | yes |
| `IMPL-21` | 6/6 | 6 | yes |
| `IMPL-22` | 6/6 | 6 | yes |
| `IMPL-23` | 5/6 | 6 | yes |
| `IMPL-24` | 7/7 | 7 | yes |
| `IMPL-25` | 7/7 | 7 | yes |
| `IMPL-26` | 7/7 | 7 | yes |
| `IMPL-27` | 8/8 | 8 | yes |
| `IMPL-28` | 5/7 | 7 | yes |
| `IMPL-29` | 7/8 | 8 | yes |
| `IMPL-30` | 5/6 | 6 | yes |
| `IMPL-31` | 6/6 | 6 | yes |
| `IMPL-32` | 6/6 | 6 | yes |
| `IMPL-33` | 7/7 | 7 | yes |
| `IMPL-34` | 7/7 | 6 | **no** — enumerations differ |
| `IMPL-35` | 7/7 | 7 | yes |
| `IMPL-36` | 7/7 | 7 | yes |
| `IMPL-37` | 9/9 | 8 | **no** — enumerations differ |
| `IMPL-38` | 7/7 | 7 | yes |
| `IMPL-39` | 8/8 | 8 | yes |
| `IMPL-40` | 9/9 | 9 | yes |
| `IMPL-41` | 8/9 | 9 | yes |
| `IMPL-42` | unavailable | 8 | unavailable |
| `IMPL-43` | 6/6 | 6 | yes |
| `IMPL-44` | 4/4 | 4 | yes |
| `IMPL-45` | 6/6 | 6 | yes |
| `IMPL-46` | 4/4 | 4 | yes |
| `IMPL-47` | 5/5 | 5 | yes |
| `IMPL-48` | 5/5 | 5 | yes |
| `IMPL-49` | 6/6 | 6 | yes |
| `IMPL-50` | 6/6 | 6 | yes |
| `IMPL-51` | 6/6 | 6 | yes |
| `IMPL-52` | 4/6 | 6 | yes |
| `IMPL-53` | 6/6 | 6 | yes |
| `IMPL-54` | 5/5 | 5 | yes |
| `IMPL-55` | 6/6 | 6 | yes |
| `IMPL-56` | 5/6 | 6 | yes |
| `IMPL-57` | 6/6 | 6 | yes |
| `IMPL-58` | 6/6 | 6 | yes |
| `IMPL-59` | 5/6 | 6 | yes |
| `IMPL-60` | 6/6 | 6 | yes |
| `IMPL-61` | 6/6 | 6 | yes |
| `IMPL-62` | 5/5 | 5 | yes |
| `IMPL-63` | 4/4 | 4 | yes |
| `IMPL-64` | 5/5 | 5 | yes |
| `IMPL-65` | 7/7 | 7 | yes |
| `IMPL-72` | 2/7 | 7 | yes |
| `IMPL-73` | 6/6 | 6 | yes |
| `IMPL-74` | 5/6 | 6 | yes |
| `IMPL-75` | 5/6 | 6 | yes |
| `IMPL-76` | 6/6 | 6 | yes |
| `IMPL-66` | 8/10 | 10 | yes |
| `IMPL-67` | 7/7 | 7 | yes |
| `IMPL-68` | 7/7 | 7 | yes |
| `IMPL-69` | 7/7 | 7 | yes |
| `IMPL-70` | 7/7 | 8 | **no** — enumerations differ |
| `IMPL-71` | unavailable | 8 | unavailable |

## Card walk

Every row below is a change that was **applied, run and restored** by that card's worker, with the
result the run actually produced. Cards absent from this table have no preserved per-bullet walk
row; `## Deviations from plan` item 4 states exactly why, and a missing row is a skipped walk.

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|
| `release-gate marker` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-19` | `tests.test_version_consistency.test_every_gate_document_states_the_release_gate` | `is the release gate until a \`tests.yml\` run reports \`jobs.total_count > 0\`` → `REDACTED.` in `README.md` alone | `match` — `FAILED (failures=1)` naming `README.md` and the missing marker; restored from backup, `Ran 27 tests … OK` |
| `M1 managed-root refusal` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20` | `test_managed_root_issue_names_each_hostile_prefix` | `return "managed-root-symlink"` → `return None` | `match` — turned exactly its named test red; restored with `git checkout --` and byte-compared |
| `M2 free-bytes proof` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20` | `test_free_bytes_refuses_every_reader_that_cannot_prove_a_count` | `if isinstance(free, bool) or not isinstance(free, int) or free < 0:` → `if False:` | `match` — turned exactly its named test red; restored byte-identical |
| `M3 lease repository check` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20` | `test_registry_lock_holders_names_leases_or_refuses_to_claim` | `if lease is None or lease.repository != identity.value:` → `if lease is None:` | `match` — turned exactly its named test red; restored byte-identical |
| `M4 argparse scalar bounds` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20` | `test_argparse_scalars_name_the_value_they_refuse` | `if not parsed > 0 or parsed != parsed or parsed == float("inf"):` → `if not parsed > 0:` | `match` — turned exactly its named test red; restored byte-identical |
| `M5 skip-worktree read` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20` | `test_missing_overlay_index_state_separates_sparse_from_absent` | `return rows[0][:1].upper() == b"S"` → `return False` | `match` — turned exactly its named test red; restored byte-identical |
| `M6 overlay snapshot symlink` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-20` | `test_overlay_snapshot_materialization_reproduces_or_refuses` | `os.symlink(os.fsdecode(snapshot.data), target)` → `Path(target).write_bytes(b"")` | `match` — turned exactly its named test red; restored byte-identical |
| `A tree/HEAD collision` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24` | `tree_collision_is_remedied_by_isolation` | delete the `**Tree/HEAD collision.**` paragraph | `match` — tree-collision test only |
| `B machine contention` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24` | `machine_contention_is_not_cured_by_isolation` | delete the `**Machine contention.**` paragraph | `match` — machine-contention test only |
| `C heading identity` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24` | `test_the_adapter_covers_every_execution_path` | rename the heading to `## Workspace pairing` | `match` — all 5 cross-invocation-concurrency tests plus the adapter-coverage test |
| `D duplicate boundary` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24` | `section_does_not_restate_per_agent_isolation` | paste `## Isolated workspace`'s commit rule into the section | `match` — duplicate-boundary test only |
| `E pair table` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-24` | `table_classifies_each_pair_under_both_dimensions` | delete the `outcome review beside anything` table row | `match` — pair-table test only |
| `E1 agentId over sessionId` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | `test_captured_claude_transcript_yields_agent_id_not_parent_session` | reorder `_launch` to try `sessionId` first | `match` — 10 tests went red |
| `E2 tool_use tail` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | `test_captured_claude_transcript_cut_at_a_tool_use_reads_blocked` | drop the `stop_reason == "tool_use"` guard | `green-control` on the first pass — a real, pre-existing assertion gap with no falsifying test anywhere in the module; `match` after the card added the isolating test |
| `E3 Codex reader depth` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | `test_captured_codex_rollout_reads_model_and_effort_from_payload` | reduce `_codex_model` to `_record_value` | `match` — 8 tests went red |
| `E4 writer supplying verifier coordinates` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | `test_reading_a_verifier_coordinate_from_the_writer_file_is_refused` | delete the native-model equality check | `green-control` first pass on a mis-aimed mutation, then `match` unchanged when re-aimed at the equality check |
| `T2 CLI BLOCKED prefix` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | two CLI tests | rename the `BLOCKED:` prefix to `REFUSED:` | `match` — 2 CLI tests went red |
| `DoD-2 no message text` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | `test_captured_fixtures_carry_no_text_tool_output_or_filesystem_path` | re-add `"text": "final answer"` to the fixture | `match` |
| `DoD-2 no filesystem path` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-30` | `test_captured_fixtures_carry_no_text_tool_output_or_filesystem_path` | re-add `"cwd": "/Users/..."` to the fixture | `match` |
| `S1 over-budget thin receipt` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | the 2 predicted tests | `S1-BUDGET-WARN`: warn line → `:` | `match` — exactly the 2 predicted |
| `S2 backlog dump` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | the 1 predicted test | `S2-BACKLOG-DUMP`: `run >= 4` → `>= 400` | `match` — exactly the 1 predicted |
| `S3 warning is not a failure` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | `test_over_budget_…` | `S3-WARN-NOT-FAIL`: `warn` → `fail` | `mismatch` — the set that went red strictly contains the prediction (a `fail` line no longer starts `WARN`); the incomplete-prediction case, amended and reported |
| `E1 routing section never dropped` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | `test_a_thin_receipt_still_owes_its_routing_section` | `E1A`, applied after the split | `mismatch` — superset of the prediction; the named test did redden |
| `E1 routing table never empty` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | `test_a_thin_receipt_owes_a_non_empty_routing_table` | `E1B-TABLE-NEVER-EMPTY`, applied after the split | `match` — exactly the named test |
| `E2 short durable never warned` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | the 6 predicted tests | `E2-SHORT-DURABLE`: `-gt` → `-lt` | `match` — exactly the 6 predicted |
| `E3 pre-cutover note never profiled` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | `test_contract3_vault_exits_non_zero_…` | `E3-PRE-CUTOVER`: drop the window `continue` | `mismatch` — superset of the prediction; the named test did redden |
| `E4 always-write rule still stated` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | the 1 predicted test | `E4-ALWAYS-WRITE` | `match` — exactly the 1 predicted |
| `D1 both skills publish one budget` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-49` | the 1 predicted test | `D1-WRITERS-AGREE`: 2,500 → 3,000 in the mirror | `match` — exactly the 1 predicted |
| `Edge local_stdio invokes no ssh` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | the 3 predicted tests | `lib.sh mcp_probe_run` → `command="ssh"` | `match` — 3 failures |
| `Edge mcp_configured skip per layer` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | the 3 predicted tests | skip warns → `return` | `match` — 3 failures |
| `Edge malformed instant answer` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | the 3 predicted tests | `status -eq 2` → `-eq 99` | `match` — 3 failures |
| `Edge readiness failure does not suppress` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | the corpus/query verdict tests | `check_mcp_corpus`'s `\|\| return 0` → `\|\| return 1` | `match` — measured separately; exit 1, query line absent |
| `Unit hanging stub warns and exits 0` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | the 1 predicted test | bound `warn` → `fail` | `match` — 1 failure |
| `Unit healthy stub prints five verdicts` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | the 1 predicted test | registration warn → `:` | `match` — 1 failure |
| `Unit no timeout/gtimeout` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | the 1 predicted test | appended `timeout 5 true` | `match` — 1 failure |
| `Integration verdict lines still print` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | the 2 predicted tests | `check_mcp_query "$dir"` → `:` | `match` — 2 failures |
| `Integration corpus mismatch warns` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-65` | the 1 predicted test | agent-mismatch branch → `missing=""` | `match` — 1 failure |
| `incomplete-prediction rule` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57` | `tests.test_falsifiable_card_contract -k IncompletePrediction` | delete the incomplete-prediction bullet from `references/review-lifecycle.md` and add a seventh verdict word to `start-impl/SKILL.md` | `match` — `FAILED (failures=3)`; restored, green |
| `incomplete-prediction marker` | `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57` | `tests.test_probe_runner -k IncompletePrediction` | remove the marker block from `tools/probe_runner.py` | `match` — `FAILED (failures=1)`, `'incomplete-prediction:' not found in ''`; restored, green |

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

Zero rows, and this report asserts no such evidence of its own anywhere. Four cards — `IMPL-22`,
`IMPL-28`, `IMPL-60` and `IMPL-62` — did run the managed route, and their owners, limits, capacity
figures and closeouts are in `Managed-probe capacity evidence` above; what this report cannot carry
is a **row**, because a row here must be a canonical payload that byte-replays against the result
commit. The workers returned their payloads as prose descriptions rather than canonical strings, and
those payloads were byte-exact against each worker's own base commit, so they could not replay
against `bd6263d` even had the canonical form survived. Writing a row from a prose description would
manufacture exactly the unreplayable claim this table exists to prevent, so the table stays empty and
the gap is recorded as a defect in `## Deviations from plan` item 5 rather than papered over. The
per-run detail lives in those four cards' preserved workstream reports. The falsifiability evidence
this report *does* carry is `## Card walk`, produced by in-worktree apply/run/restore with a
byte-compared restoration — a different mechanism, and not presented as the managed route.

Seven cards carry a `#### Definition of Done` bullet that names a probe. None of them asks for an
executed mutation probe: each names the probe *runner's* behaviour, a probe-related finding ref, or
the report's own probe section. One line per bullet, each stating why:

- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-9` DoD 4: the bullet asserts that the section neither restates nor implements another finding's probe-batch baseline rule and that the ref stays open; it is a text-and-open-set assertion read by `finding_guard.py open`, with no mutation to run.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-10` DoD 1: the bullet requires the section to classify the mutation-probe and revert-probe observables as default-unread; it names probes as a subject of a written classification, not a probe to execute.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-10` DoD 3: the bullet requires the existing revert-probe row's `Observable`/`Read how`/`Value at emission` wording to stay byte-identical apart from an added cross-reference; a byte comparison, not a probe run.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-54` DoD 1: the bullet requires the produced report to *carry a probe-results section*; that report carries the mandated seven columns with zero rows and its own stated reason, which is the artifact the bullet asks for.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56` DoD 1: the bullet requires `start-impl/SKILL.md` to *state* the per-DoD-probe row rule and the DoD-count ceiling; a documentation assertion, verified by `tests.test_falsifiable_card_contract`.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56` DoD 3: the bullet is a contract-test scenario over a synthetic post-boundary report; it is exercised by `ProbeRowPerDodNamedProbeTests` against fixtures, not by allocating a probe.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-56` DoD 4: the bullet is the DoD-figure ceiling, likewise a contract-test scenario over synthetic reports.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57` DoD 2: the bullet describes what the probe *runner* must report for an incomplete prediction; it is asserted by `tests.test_probe_runner`'s `IncompletePredictionReasonTests` against constructed results.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-57` DoD 3: likewise the runner's behaviour for a prediction naming an unreddened observable, asserted in the same class.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60` DoD 1: the bullet specifies the runner's `refused` verdict for a suppressed empty difference; asserted by `tests.test_probe_runner` against a constructed probe, not by allocating one.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60` DoD 2: the complementary runner case, asserted in the same module.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-60` DoD 4: the no-regression case for a probe that reddens something, asserted in the same module.
- No probe owed — `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#IMPL-69` DoD 4: the bullet requires the tests-review areas reference to name network denial, timezone and locale *probing* as out of scope; a documentation assertion in `tests.test_tests_review_contract`.

## Architectural changes

Four shared mechanisms landed, each replacing a duplicated rule with one owner.

**The runtime adapter gained an executor axis distinct from the runtime it detects** (`IMPL-14`,
`IMPL-15`, `IMPL-16`, `IMPL-84`, `IMPL-17`). Delegated execution is now a first-class route with an
operator-selected scope defaulting to the narrow one, a delegated card's evidence bound to its
rollout receipt, and a refusal for a `high`-plus-delegated wave. `references/runtime-execution.md`
remains the sole owner; nothing was copied into the lifecycle file.

**Step 2 resolves a rung for an agent that carries no card** (`IMPL-11`, `IMPL-80`), and Step 1 now
carries a worked example per enumerated runtime with an escape hatch that fires on a concluded
absence rather than only on ambiguity. `references/runtime-execution.md` grew 37,332 → 41,024 B
(+3,692) for the pair.

**The probe runner's two wrong-prediction cases are published once** (`IMPL-57`), with the
incomplete-prediction marker carried in `Result.reasons` rather than in a seventh verdict word. This
round then measured the rule three times on its own work: `IMPL-49`'s `S3`, `E1A` and `E3` are all
incomplete predictions and are recorded as `mismatch` with the superset named, which is exactly the
disposition the new rule mandates.

**`/tests-review` exists as a discovered skill** (`IMPL-66` through `IMPL-71`), taking the discovered
set 29 → 30, with one un-numbered areas reference reached conditionally from the full audit and the
delta review. `references/tests-review-areas.md` grew 7,585 B and appears in **no** context family,
because a conditional citation sits on no skill's mandatory invocation path — confirmed against the
live `mandatory_references()` classifier rather than by reading the sentence.

The round ran as 20 workflow launches over four sequential chapters — a count measured from the
preserved workflow directories carrying this round's cards, not from the guide's own 34 planned
waves, because chapter 4's 20 planned waves were re-packed to 10. Chapter 2 (11 cards) closed at
`eb4ff2a`; chapter 3 (6 cards) at `bd3c13d`; chapter 4 (52 cards) across ten waves, the last landing
`139f3dc` and `423bde5`, followed by the payload-restore wave at `2beb0de`/`02bf446`; chapter 5
(6 cards) at `38a9009`, with the closing context-budget re-record at `ba25a0c` and the flow-speed
receipt at `b207aa9` corrected by `bd6263d`.

## Warnings

- **`impl-verify/SKILL.md` reached exactly 33,000 B against a 33,000 B target mid-round**, with
  `impl-guide` at 5 B and `review-cycle` at 13 B of headroom. That is the two-occurrence pattern
  behind four reverts; the operator raise to 37,000 B relieved it but did not restructure the
  delivery family, and the decision's own `Revisit when` says a third application of the formula is
  not on the table.
- **A guard whose regex uses a character-distance window is not reading polarity.** `IMPL-26`
  compressed seven bytes and `dispatch_instruction_defects` began firing on the *negated* sentence
  its own `required_fragments` requires. Repaired at `cc5c19b` with a `(?<!never )` lookbehind, and
  its negative control — which had become a no-op because it mutated by exact literal — rebuilt as a
  whitespace-insensitive `re.subn` that asserts its own mutation applied. Two occurrences in one
  test; both repaired, and no sweep was made for a third instance of the pattern elsewhere.
- **Prose compression for byte budget broke tests four times** (`IMPL-57`, `IMPL-26`, `IMPL-39`
  twice, `IMPL-58`). Each was a card shortening a sentence and reddening a test that asserted the
  removed words. Repaired at `3a7b82f`, `19572c9` and `c964fbb`. The pattern is now briefed against,
  but nothing in the tree enforces it.

## CLAUDE.md Changes Made

None by this report. `CLAUDE.md` was edited within the round by `IMPL-19` (+465 B, the release-gate
statement), `IMPL-37` (the Python runtime precondition) and `IMPL-38` (repointing the report-staging
bullet at the staged-role dispatcher). The mandatory post-wave `CLAUDE.md` refresh — the discovered
skill count 29 → 30, the `TARGET_BYTES` 33,000 → 37,000 raise, the four raised context ceilings, and
the new `/tests-review` row in the skill map — is **owed and not done**, and is recorded as
`## Deviations from plan` item 11 rather than silently omitted.

## Deviations from plan

1. **`IMPL-21`'s `What to do` step 3 was reverted, and the round recorded the card `partial` — but
   its DoD is met at the result commit, so the row reads `implemented`.** The disagreement is worth
   stating because it was found by re-measuring rather than by trusting the round's own ledger. The
   code half landed at `2426694`: `run-probes --overlay-from-diff <ref>` with six tests in
   `tests.test_managed_probe_entrypoint_contract`. Step 3 asked for `--overlay-from-diff` inside the
   printed command grammar of both skills; that edit was reverted at `6daa953` for a cause measured
   rather than inferred — the canonical `run-probes` grammar is carried by **four** files
   (`start-impl/SKILL.md`, `impl-verify/SKILL.md`, `references/review-lifecycle.md`,
   `references/worker-execution-protocol.md`) pinned against **one shared constant**
   (`MANAGED_PROBE_COMMAND`) in `tests/test_runtime_execution_contract.py`, while the card's
   `- Files:` names only the two skills, and completing all four needed 54 B in an
   `impl-verify/SKILL.md` then 28 B over its target. What the revert removed is only the optional
   `[--overlay-from-diff <sha>]` token from two fenced grammars; it deliberately kept the
   explanatory clause naming the flag in both skills. The card's DoD asks for neither the token nor
   the grammar: bullet 4 asks that the `grep -c "overlay"` count rise for both files and that both
   name the diff-derived route, and both halves hold at `bd6263d` (`2`/`4` against `1`/`3`;
   `impl-verify/SKILL.md:61` and `start-impl/SKILL.md:456`). So the flag is implemented, tested,
   named in prose in both skills, and absent from all four canonical grammars. A verifier
   re-measuring the DoD should reach `verified`; one measuring step 3 should not, and that gap
   between a card's steps and its DoD is the reportable defect here. The class — a card that edits a
   grammar pinned by a shared constant must declare every file that constant covers — belongs to an
   operator finding, not to this card.
2. **`IMPL-45`, `IMPL-56`, `IMPL-59` and `IMPL-74` were each implemented, reverted for the payload
   budget, and then restored.** Both halves belong in the record. They landed at `86b2e35`,
   `b6c5196`, `b023d80` and `e7c868d`; they were reverted at `1296a2d`, `ecac415`, `f9c2bc0` and
   `deba107` because `tools/skill_payload_budget.py` exited 1 against its 33,000 B target — `IMPL-45`
   needed 210 B into 5 B of headroom in `impl-guide/SKILL.md`, and the other three shared 368 B in
   `start-impl/SKILL.md` between five pending cards. Each worker behaved correctly: it implemented to
   the DoD, recorded the overflow in bytes with the tool's exit code, and did **not** trim
   neighbouring normative prose. They were restored at `2beb0de` and `02bf446` after the operator
   raised `TARGET_BYTES` 33,000 → 37,000 at `18ede85`, recorded as a `landed` decision in
   `docs/audits/operator-decisions-20260903-0839.md` against
   `docs/audits/operator-findings-20260903-0825-payload-target-saturated.md#OP-01`. The raise is
   derived, not chosen: largest × 1.10 rounded up to the next 1,000, from two independent inputs that
   return the same number.
3. **No canonical worker terminal receipt exists for any worker of this round, and the end-of-round
   ownership union cannot be recomputed.** `tools/worker_terminal_record.py` was not invoked; per-wave
   ownership was verified with `git diff --name-only <tag>~1 <tag>` against each agent's declared set
   at that wave's gate, and the tags were then deleted after cherry-picking. That verification was
   real and was performed at every wave, but it is not a receipt and the deletion makes the global
   union un-recomputable today. Prose is explicitly not a substitute for the receipts, and this item
   exists so the verifier reads the gap rather than the substitute.
4. **`## Card walk` carries 39 rows for 7 cards, not one row per attempted bullet across 75.** The
   per-bullet walks were performed — every worker report records one — but they live in prose inside
   the preserved workstream reports, at varying granularity, and 39 is the number of rows that could
   be transcribed with their target, byte-exact change and observed result intact. Reconstructing the
   remaining ~400 from summary sentences would manufacture claims a third party cannot replay, which
   is the exact defect the walk exists to prevent. The missing rows are skipped walks and are
   reported as such.
5. **`## Probe results` is empty although four cards ran the managed route, and that is a defect of
   this report's inputs rather than of those cards.** `IMPL-22` (owners `worker:impl-22`,
   `worker:impl-22b`), `IMPL-28` (`worker:ws2-5-impl-28`), `IMPL-62` (`worker:impl-62`, then
   `worker:impl-62-round2`) and `IMPL-60` (`verifier:iv04-remeasure`) each allocated a managed
   workspace and ran `references/scratch_workspace.py run-probes`; their capacity figures and
   closeouts are carried in `## Summary`. What none of them returned is the **canonical payload
   string** each row requires, and a row's payload must byte-replay against this report's result
   commit — these were byte-exact against each worker's own base, several files behind. So a row is
   unwritable twice over, and writing one from the prose description would be the unfalsifiable
   claim the rule exists to catch. Most other cards allocated nothing at all, for a reason
   `IMPL-20`'s worker measured rather than assumed: a worker's single owned-file boundary forbids
   creating the spec file at the source-relative path `run-probes` requires, and an allocation would
   have registered a managed worktree in the shared common Git directory while up to six sibling
   agents ran in parallel worktrees. Those cards substituted an in-worktree apply/run/restore with a
   byte-comparison restore proof, which is named as a substitution rather than passed off as the
   managed route. One consequence of the empty table is worth stating plainly: the wording in this
   report deliberately avoids the derived claim vocabulary, because prose that claims this evidence
   beside a table with no rows is itself the defect
   `docs/audits/operator-findings-20260902-1740-empty-probe-table-prose-claim.md#OP-01` records.
   The round's remaining fix for this is upstream — workers must return canonical payloads — and it
   is the same ephemerality class as item 12.
6. **`IMPL-54` was blocked on its first attempt by committed-artifact immutability, and the cause was
   the orchestrator's packing, not the guide.** The card extends the artifact `IMPL-53` creates,
   **in place**; the guide put both in its own wave 23 as one agent with the report uncommitted
   between them. The orchestrator's packer read the `Blocked by: IMPL-53` edge and placed them in
   consecutive waves, which committed the blocker's output and made the edit illegal. The agent
   handled it correctly: it wrote the additions, staged them, measured the refusal (`committed
   lifecycle artifact is immutable; write a new file`, `guard_exit=1`), reverted its own staged edit
   rather than shipping an illegal one, and reported DoD 0/5 with the cause. `IMPL-53` was reverted at
   `257c025` and both cards re-ran as one agent, producing `f331531`. The narrow lesson is that such
   a pair is a **same-agent** constraint, not a wave-ordering one — the two cards share a file that
   does not exist when the packing is computed, so it can never appear in a file-disjointness
   conflict set.
7. **`IMPL-47`'s first attempt was lost to an expired OAuth token** (`401 OAuth access token has
   expired`), not to anything about the card. It produced nothing and left no commit or tag; the
   workflow reported the failure per-agent and the tag check caught the missing commit
   independently, so nothing was silently lost. It was re-queued in the final wave paired with
   `IMPL-63` — they share `tests/test_report_content_contract.py` and cannot run in parallel — and
   landed clean at `139f3dc`.
8. **`IMPL-66`'s DoD items 8 and 9 were deferred by dispatch instruction**, not by the worker: the
   context-budget re-record is the integrator's serial step from chapter 3 onward, and the worker was
   told not to touch `tests/fixtures/skill-behaviour/context-budget.json`. The worker recorded 8/10
   accordingly. The integrator discharged the re-record at `ba25a0c`.
9. **`IMPL-17`'s delegation cost baseline shipped with every cell `unavailable`, and needs an
   operator decision.** The card records the baseline and guards its completeness; the guard is real
   and the structure landed, but the A/B measurement it is meant to hold was never run, so every cell
   reads `unavailable`. That is a truthful non-measurement rather than a fabricated number, but it
   means the card's own purpose — a baseline a later round compares against — is not yet served. The
   decision the operator owes is whether to run the A/B as its own card or to accept the empty
   baseline.
10. **`IMPL-19`'s decision half was never answered.** The written promise landed — all three gate
    documents state the release gate in their own gate region, with three markers guarded by
    `release_gate_defects` — and the billing read was re-run and recorded verbatim: `gh api
    /users/mkoslacz/settings/billing/actions` → exit `1`; stdout `{"message":"Not
    Found","documentation_url":"https://docs.github.com/rest/billing/billing#get-github-actions-billing-for-a-user","status":"404"}`;
    stderr `gh: Not Found (HTTP 404)` and `gh: This API operation needs the "user" scope. To request
    it, run:  gh auth refresh -h github.com -s user`. That is a recorded non-measurement, not a
    pass: the Actions-billing hypothesis for CI's redness stays unconfirmed. `gh auth refresh` is an
    account-scope change and is an operator action; no agent ran it, and the operator's own words on
    the card's `Decision needed` never reached the round.
11. **Two budgets were raised mid-round, and only one of them is closed.** The payload target raise
    (33,000 → 37,000 B at `18ede85`) has a `landed` decision row in
    `docs/audits/operator-decisions-20260903-0839.md`, and its finding is closed. The context-family
    ceiling raise at `3d8e8bf` — review 153,000 → 214,000, delivery 170,000 → 255,000, memory 94,000
    → 123,000, experience 144,000 → 154,000, `design` deliberately unchanged at 57,000 because it
    grew 0 B this cycle — filed
    `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01` but has
    **no** decision row, and `python3 references/finding_guard.py open --root .` still lists it as
    `unplanned … no guide`. The round's own state file predicted two `landed` rows; the tree has one.
    That discrepancy is reported here rather than reconciled by writing the missing row, which is not
    this report's to write. The mandatory post-wave `CLAUDE.md` refresh naming both raises, the
    skill count 29 → 30 and the new `/tests-review` row is likewise owed and not done.
12. **`IMPL-71`'s worker report was not preserved.** Its wave (chapter 5, wave 3) produced
    `faff55b`, cherry-picked as `38a9009`, and the commit's content is verifiable — 171 lines added to
    `tests/test_tests_review_contract.py`, plus the conditional read in `extended-code-review/SKILL.md`
    and `latest-changes-review/SKILL.md` — but no journal result or task output carrying that agent's
    workstream report survives the sweep, so this card's `Read how` re-run, DoD figure and byte deltas
    read `unavailable`. This is one instance of
    `docs/audits/operator-findings-20260903-1208-wave-evidence-is-ephemeral.md#OP-01`, filed during
    the round for exactly this reason, and it is the reason `4d799e6` made durable evidence a written
    obligation of `start-impl`.
13. **Seven cards' worker-reported DoD denominators disagree with the guide's own checkbox count**
    (`IMPL-80` 9 vs 10, `IMPL-81` 9 vs 10, `IMPL-82` 8 vs 9, `IMPL-17` 8 vs 6, `IMPL-34` 7 vs 6,
    `IMPL-37` 9 vs 8, `IMPL-70` 7 vs 8). No worker mis-stated its own work; they enumerated sub-items
    or folded wrapped bullets differently from `guide_card_dod_bullets`. The figures are reported side
    by side in `## Card DoD readings` rather than reconciled, because picking one would hide the
    disagreement, and the disagreement is the finding.
14. **A defect the round found in its own falsifiability evidence, worth carrying forward.**
    `IMPL-30`'s `E2` walk returned `green-control` on its first pass: the `stop_reason == "tool_use"`
    guard in `_claude_returned` had **no falsifying test anywhere in the module**, and removing it
    left the whole suite green. That gap was pre-existing and latent, and it surfaced only because the
    walk was measured rather than predicted. `E4` was a second `green-control`, but from a mis-aimed
    mutation rather than a real gap, and re-probing at the equality check returned `match` with the
    code unchanged. The two are recorded apart because they mean opposite things.
15. **Housekeeping that changed shared Git administration state.** Seven `.claude/worktrees/wf_*`
    worktrees and their `worktree-wf_*` branches were removed after confirming every commit was
    cherry-picked, and `impl-save/{A..G}` tags deleted on the same condition. `git worktree prune`
    then removed **4 stale registrations** whose working directories no longer existed, taking the
    count beyond the primary from 6 to 1. The motive was measured rather than cosmetic: the wave-2
    gate took 438 s against wave 1's 255 s with 13 worktrees live. The one foreign worktree
    (`claude-skills-mutation-evidence-1011`, branch `wip/20260821-1011-mutation-evidence-cycle`) was
    left untouched throughout.
16. **The chapter wave orders were corrected against the committed guide, which schedules three
    blockers after the cards they block.** Chapters 2, 3 and 5 each carry one such inversion:
    `IMPL-13` is the chapter's single `context-budget.json` re-record and its byte-exact remeasure
    test requires every byte-changing card of the chapter to land first, yet the guide schedules it at
    wave 4 of 7; chapter 3 schedules a blocker three waves after the card it blocks; chapter 5 repeats
    that with its blocker scheduled last. Each was re-derived from the cards' own `- Blocked by:` and
    `- Files:` lines and re-ordered before launch. Chapter 4's own 20 planned waves were re-packed to
    10 by file-disjointness plus dependency ordering under a concurrency cap of 6; that re-packing is
    what produced the `IMPL-53`/`IMPL-54` defect in item 6.
17. **Two live sibling worktrees are counted in `Source-integrity evidence` and are not residue.**
    `wf_5bd05bac-270-1` and `-2`, with tags `impl-save/B1`/`impl-save/B2` and their two
    `worktree-wf_*` branches, belong to agents of this same round that were still running when this
    report was written. They are reported as what they are rather than netted out, because a count
    that silently excludes what it cannot classify is the defect the source-integrity rule exists to
    catch. `git branch --no-merged HEAD` names exactly those two branches — the parked-delivery read
    `IMPL-36` added this round, run here on its first real occasion.

18. **A read-only probe of the delegation route this round shipped found two things the cards did
    not, and both are operator-facing.** The probe was argv-shaped, run in a throwaway worktree, with
    no bypass flag passed. First: `codex exec` on this host already runs `approval: never` and
    `sandbox: danger-full-access` **by default**, quoted from the session's own header alongside
    `model: gpt-5.6-luna`, `reasoning effort: low`, `session id:
    01a06605-7133-7e43-89c7-8ea80f844e12`. `IMPL-16`'s card refuses
    `--dangerously-bypass-approvals-and-sandbox` by name, but the flag is not needed to reach that
    state, so the allowlist grant `Bash(codex exec --cd <repo>*)` auto-approves an unsandboxed agent
    with no bypass flag anywhere. The mitigation the round can name but not choose: pass an explicit
    `--sandbox` value on every delegated launch and pin it in the grant. Second: asked to state its
    own model and reasoning effort, that agent replied `GPT-5, high` while its own launch record for
    the same session read `gpt-5.6-luna` / `low` — **both** halves wrong, the model name a family
    label and the effort inverted. That is the first live measurement behind `IMPL-15`'s rule that a
    delegated card's report must cite the launch receipt rather than the agent, and it is why this
    report's own `Reasoning tier applied` reads transcripts rather than self-reports. No fix is owed
    for the second; the first is an operator decision.

19. **The `economy` rung was launched off its own table row, for all 11 of its agents.**
    `references/runtime-execution.md` gives `economy` as "Haiku 4.5 — no `effort` parameter; sending
    one errors — or Sonnet 5 at `low`"; every measured agent of this round ran `claude-opus-5`, and
    the 11 economy-rung ones ran it at effort `low`. The rung's intent was honoured and the row's
    model ladder was not, so those 11 cards were implemented by a stronger and more expensive model
    than the rung selects. Nothing was degraded by it and no card is suspect because of it, but no
    cost saving may be credited to the `economy` tier in this round, and a later round comparing
    tier cost against this one would be comparing against the wrong model. Recorded here because it
    is invisible in every per-card artifact — it only appears when the 67 transcripts are read
    together.

## Failed / skipped cards

None. All 75 attempted cards are recorded `implemented`, no card was skipped, and none is blocked.
That is not the same as all 75 being complete, and this report does not claim it: `IMPL-21`'s
`What to do` step 3 is reverted (item 1), `IMPL-66`'s DoD items 8 and 9 were deferred to the
integrator (item 8), `IMPL-17` shipped its baseline with every cell `unavailable` (item 9), and
`IMPL-19`'s operator decision was never answered (item 10). Those four are what make the Handoff
`State` below `partial` rather than `implemented`, and they are the cards a verifier should measure
first.

## Follow-up

- **Verify next:** in a fresh session run
  `/impl-verify docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md`
  using this exact implementation-report path; never discover or substitute it. No commit may land
  between this report's terminal event and that verification's admission.
- Run `/redo-code-review` after this wave.

## Handoff
- Source: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md`
- Scope: `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md#{IMPL-8, IMPL-9, IMPL-10, IMPL-11, IMPL-12, IMPL-13, IMPL-14, IMPL-15, IMPL-16, IMPL-17, IMPL-18, IMPL-19, IMPL-20, IMPL-21, IMPL-22, IMPL-23, IMPL-24, IMPL-25, IMPL-26, IMPL-27, IMPL-28, IMPL-29, IMPL-30, IMPL-31, IMPL-32, IMPL-33, IMPL-34, IMPL-35, IMPL-36, IMPL-37, IMPL-38, IMPL-39, IMPL-40, IMPL-41, IMPL-42, IMPL-43, IMPL-44, IMPL-45, IMPL-46, IMPL-47, IMPL-48, IMPL-49, IMPL-50, IMPL-51, IMPL-52, IMPL-53, IMPL-54, IMPL-55, IMPL-56, IMPL-57, IMPL-58, IMPL-59, IMPL-60, IMPL-61, IMPL-62, IMPL-63, IMPL-64, IMPL-65, IMPL-66, IMPL-67, IMPL-68, IMPL-69, IMPL-70, IMPL-71, IMPL-72, IMPL-73, IMPL-74, IMPL-75, IMPL-76, IMPL-80, IMPL-81, IMPL-82, IMPL-83, IMPL-84, IMPL-85}`
- State: `partial`
- Evidence: `bd6263d44cd9ad7fc99a76ac0617377e15f4d02f`; strongest test command `python3 -m unittest tests.test_report_content_contract` run with this report staged
- Next: `/impl-verify docs/impl-guides/merged-review-v5-impl-guide-20260901-1818.md docs/impl-guides/merged-review-v5-impl-report-20260903-1300.md`
