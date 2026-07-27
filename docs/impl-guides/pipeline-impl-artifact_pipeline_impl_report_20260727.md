# Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide:** `artifact_pipeline_plan_20260727` @ `sha256:d284f9ad6d06f02e3ffb195f127cdeb3e9e63d5c24dcb16719bcd31bc7bd7d38`, run `run_pipeline_planning_20260727`; guide cases — all 22; outstanding — **none**
- **Graph frontier:** `evt_r3_integration`
- **Attempts:** one entry per attempt, in the order they were opened:
  - **Attempt:** `att_r3_carryforward_20260727`; cases `case_9c23882cc1a5a775b6be0c59`; hypothesis `hyp_2aab0dc5d1bd7d2e` (`sha256:2aab0dc5…`); root cause `sha256:e32997cd…`
    **Base / expected / result refs:** `sha256:55c312bb…` / `sha256:55c312bb…` / `sha256:72e03cdf…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `att_r3_cliflag_20260727`; cases `case_b8c7aeeac886622583362a14`; hypothesis `hyp_c369c304b60ca31b` (`sha256:c369c304…`); root cause `sha256:264d038d…`
    **Base / expected / result refs:** `sha256:55c312bb…` / `sha256:55c312bb…` / `sha256:72e03cdf…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `att_r3_contractvocab_20260727`; cases `case_6c9bf88a7070d0c09810cc66`, `case_912cd9b660292ca51dd47997`, `case_b0433bdebaa03bd2fba94f24`; hypothesis `hyp_c7bba65b2cb45ae0` (`sha256:c7bba65b…`); root cause `sha256:e819365a…`
    **Base / expected / result refs:** `sha256:55c312bb…` / `sha256:55c312bb…` / `sha256:72e03cdf…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `att_r3_attemptunit_20260727`; cases `case_bcf32984fab665876684660f`, `case_e4f26f80d681a7f1987a0c82`, `case_31fe8a442e724b32ef624fbb`, `case_04bff217d3ef50c9589d31c9`; hypothesis `hyp_30b3cc7b6f2c7754` (`sha256:30b3cc7b…`); root cause `sha256:e96f6a39…`
    **Base / expected / result refs:** `sha256:72e03cdf…` / `sha256:72e03cdf…` / `sha256:5054dcbb…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `att_r3_guidehygiene_20260727`; cases `case_43fa5aa63968f1b0fad34b0a`, `case_cb2723e4bc74890dd1cce968`, `case_03176fdcbc4bd2ca24179d28`, `case_5b52732d4fcdd34c0d8514a9`; hypothesis `hyp_18c34592a56d207f` (`sha256:18c34592…`); root cause `sha256:1800ac29…`
    **Base / expected / result refs:** `sha256:72e03cdf…` / `sha256:72e03cdf…` / `sha256:5054dcbb…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `att_r3_snapshothygiene_20260727`; cases `case_0534c4affce87fd8ffb6f2fe`, `case_05d25a2a7ef6dc63ed06e08f`; hypothesis `hyp_22416ceb2f095fca` (`sha256:22416ceb…`); root cause `sha256:a890b79a…`
    **Base / expected / result refs:** `sha256:5054dcbb…` / `sha256:5054dcbb…` / `sha256:dc80d9d7…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `att_r3_mergepreconditions_20260727`; cases `case_13f27e7c06ff5aee3f1ca7e6`, `case_c9a9f4d5cf52c63a3196ba75`; hypothesis `hyp_416040d1ebc7a1ec` (`sha256:416040d1…`); root cause `sha256:f3a59d0b…`
    **Base / expected / result refs:** `sha256:5054dcbb…` / `sha256:5054dcbb…` / `sha256:dc80d9d7…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `att_r3_staleinstructions_20260727`; cases `case_cabf3a4071215114f860ae4d`, `case_cc867b945c6465294ec650ba`, `case_8638b5049b00dd7932af88ef`, `case_2d22be039935b0ce82e73541`, `case_bf6e6fb6ea6622c19039336c`; hypothesis `hyp_8d85e081dc02d462` (`sha256:8d85e081…`); root cause `sha256:4153ef91…`
    **Base / expected / result refs:** `sha256:5054dcbb…` / `sha256:5054dcbb…` / `sha256:dc80d9d7…`
    **Work state:** implemented; **integration state:** cherry-picked
  - **Attempt:** `att_r3_deferral_contractrow_20260727` — **the round's deferral attempt**; cases `case_6c9bf88a7070d0c09810cc66`; hypothesis `hyp_7df0014b2a3f372f` (`sha256:7df0014b…`); root cause `sha256:9a5ff917…`
    **Base / expected / result refs:** `sha256:5054dcbb…` / `sha256:5054dcbb…` / `sha256:dc80d9d7…`
    **Work state:** implemented; **integration state:** cherry-picked
- **Integrations:** one entry per `integration_recorded` that bound an attempt, in the order they were appended:
  - **Integration:** `evt_r1_integration`; operation `cherry_pick`
    **Heads:** `sha256:55c312bb…` → `sha256:72e03cdf…`
    **Attempts bound:** `att_r3_carryforward_20260727`, `att_r3_cliflag_20260727`, `att_r3_contractvocab_20260727`; **cases:** 5 — the exact union of those attempts' scopes
    **Integration proof:** `run_r1_integration_20260727` / `artifact_r1_integration_20260727` at `sha256:615fc636…`
  - **Integration:** `evt_r2_integration`; operation `cherry_pick`
    **Heads:** `sha256:72e03cdf…` → `sha256:5054dcbb…`
    **Attempts bound:** `att_r3_attemptunit_20260727`, `att_r3_guidehygiene_20260727`; **cases:** 8 — the exact union
    **Integration proof:** `run_r2_integration_20260727` / `artifact_r2_integration_20260727` at `sha256:30dcffc0…`
  - **Integration:** `evt_r3_integration`; operation `cherry_pick`
    **Heads:** `sha256:5054dcbb…` → `sha256:dc80d9d7…`
    **Attempts bound:** `att_r3_snapshothygiene_20260727`, `att_r3_mergepreconditions_20260727`, `att_r3_staleinstructions_20260727`, `att_r3_deferral_contractrow_20260727`; **cases:** 10 — the exact union
    **Integration proof:** `run_r3_integration_20260727` / `artifact_r3_integration_20260727` at `sha256:5d735dab…`
- **Movement records:** `none`. The run opened on an apparent `STALE_CODE_HEAD` and did **not** record a movement — see `## Findings` row 3.
- **Evidence/release boundary:** unverified; committed to local `main`, not pushed, not deployed, not live-verified. All 22 cases remain `open`; never infer live state.

---

# Implementation Report — pipeline review

## Semantic retrieval
- **Semantic summary:** All 22 cases from the scoped pipeline review implemented across three rounds and nine attempts — the lineage admission surface now admits findings at any carried-forward ref, and the four pipeline skills were rewritten against evidence produced by executing them, with the suite going 164 → 315 and every case still `open` pending `/impl-verify`.
- **Delivery state:** implemented. Not verified, not merged to any remote, not deployed.
- **Provenance:** guide `docs/impl-guides/pipeline-review-20260727-impl-guide-artifact_pipeline_plan_20260727.md`@`sha256:d284f9ad…`; changes commits `a862200`, `e042142`, `47eeba9`, `3c5e178`, `7726169`, `a8ebe48`, `c6e4979`, `f47dd02`, `c07ab3e`, `a250797`, `074c764`; verification `python3 -m unittest discover -s tests -t .` → 315 tests OK, `./install.sh` OK, 16/16 skill `references` symlinks intact.
- **Live/deployment boundary:** committed to local `main`; not pushed, not deployed.
- **Retrieval terms:** carry-forward findings admission, attempt is one repair strategy, digest inputs double-encoding trap, snapshot follows last in-scope write, cherry-pick defeats ancestry check, vacuous exact-string assertion, deferral attempt timing rule

## Summary
- **Source guide:** `docs/impl-guides/pipeline-review-20260727-impl-guide-artifact_pipeline_plan_20260727.md`
- **Source report:** `docs/audits/pipeline-review-20260727.md`
- **Toolkit version:** 1.17.0 (bumped from 1.16.0 this round, operator-approved)
- **Baseline tests:** 164
- **Final tests:** 315 (+151)
- **Branch coverage (changed files):** N/A — tier 1 repository, no coverage tooling
- **Mutation score (changed files):** N/A automated. Agents hand-mutated 79 load-bearing assertion sites across four workstreams; 79 failures observed, 1 vacuous test and 2 vacuous assertions found and fixed.
- **Total cards:** 22 | ✅ 22 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none merged away — the guide's eight attempt groups already grouped by shared cause, and the run added a ninth (the deferral attempt).

## Results

| IMPL | Title | Status | Root cause | Fix level | Files changed | New tests | Notes |
|------|-------|--------|------------|-----------|---------------|-----------|-------|
| 1 | Admit findings the head chain carries forward | ✅ | currency expressed as ref equality at two sites written before `heads_carried_into` existed | shared mechanism (3 occ.) | `lineage/model.py`, `lineage/ingress.py` | 7 | Card's "only widens" claim was wrong; a pre-existing hardening test caught it. Third site left unfixed on purpose — see Findings 1 |
| 3 | Define what carrying a finding forward means | ✅ | contract documents stored shapes, not enforced preconditions | inline | `references/lineage-v4.md`, `impl-verify/SKILL.md` | 8 | Also documents that the fingerprint covers the producer, so a verbatim copy admits as `related` |
| 6 | Define the digest inputs | ✅ | same | inline | `references/lineage-v4.md` | 7 | Test recomputes the worked example *from the document*. `case_ids` deliberately dropped — see Findings 5 |
| 8 | Reconcile `--expect` with `expected_graph_heads` | ✅ | flag named for brevity; contract standardised elsewhere | shared mechanism (4 occ.) | `lineage/cli.py` | 6 | Alias extended to a fourth writer found by grep |
| 17 | State the integration `case_ids` union rule | ✅ | "all affected" reads as judgement; code demands set equality | inline | `references/lineage-v4.md` | 4 | `INTEGRATION_CASE_SCOPE_MISMATCH` had zero coverage before |
| 2 | Route for the planning run's own observations | ✅ | `impl-guide` specified as a pure planner | inline | `impl-guide/SKILL.md` | 6 | `CASE_OPENING_ARTIFACT_TYPES` untouched, verified by empty `git diff -- lineage/` |
| 4 | Shorten the guide naming rule | ✅ | name composed from the source's filename | inline+warning (2 occ.) | `impl-guide/SKILL.md` | 5 | 131 → 50 chars on the chained case; third site in `goal-loop.md` fixed by orchestrator |
| 5 | Source the guide digest from its registration event | ✅ | skill asked for a value the artifact cannot contain | inline+warning (2 occ.) | `impl-guide/SKILL.md` | 4 | Second site: the retrieval header asked too, and the previous guide silently dropped it |
| 7 | Collect process findings before finalization | ✅ | no step collected what the planning run learned | inline | `impl-guide/SKILL.md` | 3 | |
| 10 | Emit hypotheses in the attempt unit | ✅ | two skills disagreed on what a hypothesis belongs to | inline | `impl-guide/SKILL.md` | 7 | Implemented by Workstream E under attempt D — see the ownership note below |
| 9 | State the unit of an attempt | ✅ | no document defined what an attempt is a unit of | shared mechanism | `start-impl/SKILL.md` | 6 | Behavioural test proves one blocked card burns a shared hypothesis |
| 11 | Name the deferral attempt as a round shape | ✅ | same | inline | `start-impl/SKILL.md` | 7 | Written as a **timing** rule; the review's deadline was wrong — see Findings 4 |
| 21 | Put the attempt lifecycle into the round procedure | ✅ | same | inline | `start-impl/SKILL.md` | 5 | |
| 12 | Last snapshot follows the last in-scope write | ✅ | steps ordered by narrative phase, not by effect on the tree | inline | `start-impl/SKILL.md` | 9 | Two tests assert against the live `DEFAULT_EXCLUSIONS`, not against prose |
| 13 | Remove worktrees after each round | ✅ | creation specified without teardown | inline | `start-impl/SKILL.md` | 4 | `lineage/snapshot.py` unchanged |
| 14 | State the committed-tree precondition | ✅ | tree assumed trivially a valid base | inline | `start-impl/SKILL.md` | 6 | Both halves verified in a throwaway repo; untracked-input half not named by the card |
| 15 | Verify each agent commit's base before picking | ✅ | recovery priority addresses a missing commit, never a wrong-base one | inline | `start-impl/SKILL.md` | 10 | 6-of-7 measured rate; also fixed the stale-tag sweep — Findings 2 |
| 16 | Replace event-log parsing with `project-cases` | ✅ | instruction predates the command | inline | `start-impl/SKILL.md` | 8 | Distinguishes the three answers that are not history |
| 18 | Make the report Lineage block repeatable | ✅ | one slot per axis, three axes with independent cardinality | inline | `start-impl/SKILL.md` | 7 | This report is the proof: 9 attempts, 3 integrations, movement slot at `none` |
| 19 | Tell agents the ledger is not theirs | ✅ | nothing agent-facing said so, and a worktree `lint` succeeds | inline | `start-impl/SKILL.md` | 8 | Also disambiguates the project linter from the graph `lint` |
| 20 | Detect the quality tier once | ✅ | step 5 and final check written for a fully-tooled project | inline+warning (2 occ.) | `start-impl/SKILL.md` | 8 | |
| 22 | Collect process findings before finalizing the report | ✅ | correct by design, no cue | inline | `start-impl/SKILL.md` | 8 | Wired to the new `## Findings` table |

## Architectural changes

**One predicate for "does this code still exist".** `ref_set_is_current_or_carried_forward` (`lineage/model.py:307`) composes the existing `heads_carried_into` walk with the current-head test, and both `ingest_findings` and `_apply_observation` call it. Two copies of that rule is how the contradiction it repairs got in, so there is deliberately one.

**One definition of an attempt, consumed by two skills from the contract.** `references/lineage-v4.md` owns *one coherent repair strategy — in practice one workstream* and the three digest inputs; `impl-guide` emits them on the attempt-group header and `start-impl` reads them there. Neither skill defines it, which is why the two agents that implemented the halves needed nothing from each other.

**`OBSERVING_RUN_TYPES`** replaces two disagreeing literals for which run types observe code.

## Warnings

Three 2-occurrence patterns fixed inline rather than extracted; watch for a third occurrence of each:
- guide-name composition from a source filename (`impl-guide` step 6.2, `goal-loop.md`)
- a skill asking for a digest the artifact cannot contain (NEXT STEP, retrieval header)
- unconditional quality-tooling mandates (`start-impl` step 5, `### Final check`)

## CLAUDE.md Changes Made

- Corrected the `_apply_observation` gotcha, which this round made materially false: admission now carries forward, planning still does not, and the asymmetry is stated with the empirical check that established it.
- Replaced the `PROC-1…15` section with a pointer to the 22 cases and `project-cases`, since those findings are now graph cases rather than a report-local list.
- Added nine demonstrated-but-caseless defects to *Not graph cases*, each also carried as a row in `## Findings` below.
- Added two gotchas: the vacuous cross-referenced `assertIn`, and `merge-base --is-ancestor` being unable to answer whether cherry-picked work landed.
- Current State: 315 tests, and a paragraph on what the four pipeline skills now specify.

## Deviations from plan

1. **IMPL-10's ownership.** The guide required a decision before Round 2. The case stayed in attempt D (D's hypothesis says "in both skills"), while Workstream E made the edit because it owns `impl-guide/SKILL.md`. Attempt scope and file ownership are orthogonal; only the second is a concurrency constraint. Neither agent needed the other's output because Round 1 had already pinned the unit in the contract.
2. **IMPL-6 dropped `case_ids` from the digest input**, against the guide's own header convention, because including it lets a narrowed retry mint a fresh digest for an unchanged strategy — the exact bypass the guard exists to prevent. Card conflicts with code → code wins. The guide's eight published digests were still used verbatim for its own attempts, so one guide's attempts stay comparable.
3. **IMPL-11 written as a timing rule** rather than "cross-file work always needs a deferral attempt", on evidence from this run's own Rounds 1 and 2.
4. **Round 3 ran as two sequential agents** (F+G, then H) after the first nine-card agent died to an API stall. Same file, so sequential; split along attempt boundaries that already existed.
5. **The stale-tag sweep fix was not a planned card.** Found by IMPL-15's "find all occurrences" step, in the same file, same problem class. Flagged rather than buried.

## Failed / skipped cards

None. All 22 implemented.

## Findings

| # | Type | Severity | Location | Problem | Recommendation |
|---|------|----------|----------|---------|----------------|
| 1 | Design defect | medium | `lineage/resolver.py:285` | IMPL-1 names two currency gates; there is a third. `_resolve_guide` gates `source_ref_set` through `_current_ref_gate` (strict equality), so after admission succeeds at a carried-forward ref, `/impl-guide` on that same report still returns `stale`/`STALE_CODE_HEAD:source_ref_set`. Verified empirically. The card's stated goal — unblocking `PROC-1…15` in practice — is half delivered: those findings can now be admitted but not planned from. | Decide whether the planning window should relax; it is a design decision the contract made deliberately, not an obvious bug. If yes, change only that call site — `_current_ref_gate`'s other three callers (`expected_head_set`, `verified_ref_set`, `audited_ref_set`) must stay strict. |
| 2 | Process defect | medium | `start-impl/SKILL.md` step 7 | The stale-tag sweep classified a leftover `impl-save/*` tag with `git merge-base --is-ancestor {tag} main`, but the merge protocol is `cherry-pick`, which mints new hashes — so the check returns NO for a perfectly merged tag and NO for an abandoned one, and cannot discriminate. Measured on all five Round 1–2 tags: `ancestor-of-main=no`, `patch-on-main=yes`. Any run ending before its own tag cleanup makes the next run stop and ask about already-merged work. | Fixed this round under IMPL-15 with `git cherry`. Recorded because the same misuse can recur wherever "did this land" is asked; note that a naive probe appears to prove ancestry works, because cherry-picking onto an unchanged parent reproduces the identical hash. |
| 3 | Design defect | medium | `lineage/snapshot.py`, `lineage/model.py` ref sets | Nothing records which exclusion set produced a given ref. This run's `current_refs` was `sha256:55c312bb…` while a default-exclusion snapshot returned `sha256:c7852cf4…`; they agree only under a project convention (defaults ∪ `docs/audits` ∪ `docs/impl-guides`) that lives in no event. The manifest holds the exclusions, the ref set does not. Distinguishing "the code moved" from "I snapshotted differently" therefore depends on a human knowing the convention — and getting it wrong appends a permanent identity movement to an append-only ledger. | Carry the exclusion set (or its digest) in the ref set or the registering event, so a later reader can reproduce the snapshot that produced a head. |
| 4 | Contract defect | medium | source review finding #11; `lineage/model.py` `allowed_transitions` | The review states leftover cross-file DoD "can never be recorded against it" once an attempt is *integrated*. `allowed_transitions["implemented"]` is empty, so the attempt closes at its **progress event**, before any integration exists. Proved behaviourally against a ledger holding zero integration events. The stated deadline is later than the real one, which makes the merge-time window look optional when it is the only window. | The card was implemented against the code rather than the finding. Recorded so the discrepancy is not rediscovered as a contradiction between the report and the skill. |
| 5 | Contract defect | medium | `docs/impl-guides/pipeline-review-20260727-impl-guide-artifact_pipeline_plan_20260727.md` header | The guide's published digest formula `sha256(canonical_json({…}))` double-encodes, because `lineage.model.sha256` applies `canonical_json` itself; following it literally reproduces nothing. Its published *values* are correct. Separately, the guide digests `case_ids`, which lets a narrowed retry produce a fresh digest for an unchanged strategy — the bypass `BLIND_RETRY_REQUIRES_NEW_HYPOTHESIS` exists to prevent. | Both fixed for future guides by IMPL-6 and IMPL-10. A formula one call from correct is worse than a vague one: it looks executable, so a reader gets a plausible wrong answer instead of a question. |
| 6 | Process defect | medium | `start-impl/SKILL.md` worktree commit rule | The rule says to commit "when you are DONE with all your work". An agent lost to an API stall mid-task had committed nothing, so the recovery order (tag → hash → branch → worktree path) found nothing at every step. Instructing per-card commits then collides with the documented recovery `git cherry-pick impl-save/{letter}`, which takes exactly one commit and would silently take only the last of several. | Pick one and state it: recover with a range (`{base}..impl-save/X`), or mandate commit-often-then-squash-before-tag. An agent guessing differently from the orchestrator loses work either way. |
| 7 | Test defect | medium | `tests/test_lineage_v4_routing_contract.py` and every contract-test module | An unscoped `assertIn` is vacuous for any sentence the file also cross-references: deleting the real instruction leaves the pointer behind and the test stays green. Found by mutation sweep in tests written the same session — one vacuous test and two vacuous assertions across two agents. These skills deliberately cite their own rules, so this is a hazard for the whole exact-string convention, not one bad test. | Scope every such assertion between two anchors, and mutation-check new pins. Document the requirement wherever the contract-test convention is described. |
| 8 | Process defect | medium | source review cards generally | Three Round 2 cards named one site and had two (IMPL-4, IMPL-5, IMPL-10). Each DoD is phrased against whichever site the reviewer looked at, so satisfying the DoD leaves the defect live. `start-impl`'s "find all occurrences" step caught all three. | Have review findings state the occurrence count they measured, or have card DoDs phrase completion as "no occurrence remains" rather than naming a site. |
| 9 | Design defect | medium | `lineage/resolver.py` `_resolve_guide` | `_resolve_guide` accepts source artifact types `{review, merged_review, verification_report, legacy}` while `CASE_OPENING_ARTIFACT_TYPES` includes `implementation_report`. After IMPL-1 such a report can open cases but can never be named as `/impl-guide`'s source. | Decide whether an implementation report should be plannable; adjacent to the source review's finding #2. |
| 10 | Process defect | low | `start-impl/SKILL.md` incident template | The `WORKTREE LOSS` template's fields ("Reported changes", "Time wasted") assume work existed and was lost. An agent that crashes before committing produced none, and the template cannot express that without a false claim. Only the first state justifies hunting for partial results. | Give the two states separate reports. |

## Suggested Memory Updates

### Feedback

- **When a stated convention does not reproduce, suspect the recipe before the values.** The guide's digest formula was one surplus `canonical_json` from correct; the published digests were right all along. The orchestrator concluded the convention was unreproducible and said so, and a workstream agent found the real cause. **Why:** a formula that looks executable gets executed, and a plausible wrong answer is harder to notice than an obviously vague one. **How to apply:** before reporting that a documented procedure is broken, check whether the documented step composes with what the called function already does.

## Follow-up
- Run `/impl-verify` with guide `artifact_pipeline_plan_20260727`, all 22 case IDs, the nine attempt IDs, verified ref `sha256:dc80d9d7812f0ce7235ad85164a2256d5b2e1dd71bd0edced5fe7e9f36007f84`, and graph frontier `evt_r3_integration`. It is the only thing that can turn any of these into `verified_resolved`.
- The ten rows in `## Findings` have no case. They need a review that observes them — `/redo-code-review` against `artifact_pipeline_review_20260727`, or a scoped review — before `/impl-guide` can plan any of them.
