# Implementation Verification Report

## Lineage
- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`
- **Guide / attempts / cases:** `artifact_pipeline_plan_20260727` @ `sha256:d284f9ad6d06f02e3ffb195f127cdeb3e9e63d5c24dcb16719bcd31bc7bd7d38`, run `run_pipeline_planning_20260727` / nine attempts — `att_r3_carryforward_20260727`, `att_r3_cliflag_20260727`, `att_r3_contractvocab_20260727`, `att_r3_attemptunit_20260727`, `att_r3_guidehygiene_20260727`, `att_r3_snapshothygiene_20260727`, `att_r3_mergepreconditions_20260727`, `att_r3_staleinstructions_20260727`, `att_r3_deferral_contractrow_20260727` / all 22 guide cases; guide scope 22; outstanding before this run 22, after it **none**
- **Verification run / artifact:** `run_pipeline_verify_20260727` / `artifact_pipeline_verify_report_20260727`
- **Verified ref set:** `repo_claude_skills`/`toolkit` @ `sha256:dc80d9d7812f0ce7235ad85164a2256d5b2e1dd71bd0edced5fe7e9f36007f84` (head = tree = content digest)
- **Graph frontier:** `evt_pipeline_impl_artifact` before the verify events
- **Authority:** only this report's passed `verification_recorded` event may set
  listed cases to `verified_resolved`; it is not merge, deploy, or live proof.

## Semantic retrieval
- **Semantic summary:** All 22 cases of the scoped pipeline review verified `resolved` at `sha256:dc80d9d7…` — every DoD point met, the 315-test suite green from a 164-test baseline, and nineteen of the markdown contract pins independently mutation-checked rather than trusted, with the run's own residual defects (a third strict currency gate, an implementation report that cannot be planned from) confirmed live and left as findings rather than counted against their cards.
- **Delivery state:** verified. This report's checks passed at the named ref; nothing here is merged to a remote, pushed, deployed, or live-verified.
- **Provenance:** guide `docs/impl-guides/pipeline-review-20260727-impl-guide-artifact_pipeline_plan_20260727.md`@`sha256:55c312bb…` (registered ref); implementation report `docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md`@`artifact_pipeline_impl_report_20260727`; verification — `python3 -m unittest discover -s tests -t .` → **315 tests, OK, exit 0**; `./install.sh` → 32 links across 2 agents, exit 0; 16/16 skill `references` symlinks intact; `snapshot` under the run's exclusion convention → `sha256:dc80d9d7…` equal to `current_refs`; `lint` → `complete`, 0 errors, 0 warnings; 19 hand-mutation probes over pinned contract sentences.
- **Live/deployment boundary:** not checked — no deployment was made and none is claimed. Commits are on local `main`, not pushed.
- **Retrieval terms:** carry-forward findings admission verified, attempt unit pinned in both skills, digest worked example reproduces from the document, mutation probe of markdown contract pins, snapshot follows last in-scope write, third strict currency gate still live, guide-name composition survives in two skills

## Verification moment
- **Date:** 2026-07-27 16:29:54
- **Branch:** `main`
- **Commit:** `1261c660a3e585338a8ae75de52b92ee51fd1dab` — chore: round 3 integration receipt, implementation report, lineage events
- **Impl guide:** `docs/impl-guides/pipeline-review-20260727-impl-guide-artifact_pipeline_plan_20260727.md`
- **Source reports:** `docs/audits/pipeline-review-20260727.md`; `docs/impl-guides/pipeline-impl-artifact_pipeline_impl_report_20260727.md`
- **Reviewer:** Claude (impl-verify skill)
- **Toolkit version:** 1.17.0

## Dashboard

| Metric | Value |
|--------|-------|
| Total cards | 22 |
| ✅ Implemented | 22 (100%) |
| ⚠️ Partial | 0 |
| ❌ Not implemented | 0 |
| 🔀 Differently than plan | 0 (three recorded deviations, all inside their card's DoD — see notes) |
| 🗑️ No longer needed | 0 |
| Total DoD points | 76 |
| DoD points met | 76 (100%) |
| Tests required | 22 cards, 16 requiring a named contract/behavioural test |
| Tests existing | 22/22 (100%) |
| Tests passing | 315 / 315 |
| Branch coverage (changed files) | N/A — quality tooling not configured (tier 1) |
| Mutation score (changed files) | N/A automated; 19/19 hand-mutation probes caught by the suite |
| New findings (holistic audit) | 4 |

## Completion score: 100%

`(22 × 1.0 + 0 × 0.5) / (22 − 0) × 100`

---

## Per-card verification

### IMPL-1: Admit findings whose ref set the head chain carries forward — ✅

**Status:** Both named gates now share one predicate, and the widening is bounded exactly where the card required.

**DoD checklist:**
- [x] A carried-forward report admits its findings, case opens `open` — `tests/test_lineage_v4_findings_ingress.py:193`
- [x] A ref reachable only through `revert` is refused with the same error string — `:216` asserts `["STALE_CODE_HEAD:artifact.ref_set"]` verbatim
- [x] Both gates exercised — `:193` through `ingest_findings`, `:236` through `load_graph` after a second head move
- [x] The real case as a test — `:372` admits 15 `PROC-n` rows from an `implementation_report` registered four carry-forward moves back; all 15 open `new`
- [x] Suite passes — baseline 164 confirmed at `c1c70e6` in a throwaway worktree; now 315

**Tests:** Unit ✅ 7/7 exist and pass. Integration ✅ — `:236` and `:372` are replay/end-to-end through `load_graph` + `lint`. E2E N/A.

**Edge cases:** ✅ `revert` chain refused (`:216`, `:292`); ✅ standalone `observation_recorded` relaxes identically (`:261`); ✅ a carried-forward observation cannot reopen a `verified_resolved` case (`:320`).

**Architecture:** ✅ `ref_set_is_current_or_carried_forward` (`lineage/model.py:307`) composes `heads_carried_into` with the current-head test; `lineage/ingress.py:330` and `lineage/model.py:1192` both call it. One implementation, as the card demanded.

**Notes:** "What to do" item 3 — decide whether standalone `observation_recorded` relaxes too — is answered in writing at `lineage/model.py:1189-1191` and pinned by `:261`. The card's stated safety property ("the change only widens what is accepted") turned out to be wrong and a pre-existing hardening test caught it; the implementation added the `verified_resolved` condition rather than shipping the card's claim. That is the card being implemented against the code, which is the right resolution.

---

### IMPL-3: Define what carrying a finding forward means — ✅

**DoD checklist:**
- [x] Rule and column set appear once in the contract — `references/lineage-v4.md:630` states the row rule; `:621-623` pins `{"type", "severity", "location", "problem"}` and `:631` refers back rather than repeating it
- [x] A contract test pins the column set — `test_the_column_set_is_pinned_exactly_once`; mutation probe on `:630` → **CATCHES**
- [x] The `start-impl` sentence stated for Workstream H, not applied by C — applied later by H at `start-impl/SKILL.md:1128`
- [x] Suite passes

**Tests:** ✅ 8 tests, including `test_prose_outside_the_table_is_named_as_carrying_nothing` and `test_the_producer_is_really_part_of_the_digested_object` (a behavioural check, not a string pin).

**Architecture:** ✅ `impl-verify/SKILL.md:516` points at the contract rule instead of restating the columns.

---

### IMPL-6: Define the digest inputs — ✅

**DoD checklist:**
- [x] Each of the three digests has one stated input — `references/lineage-v4.md:918-923`
- [x] A contract test pins the definition — mutation probe on `:918` → **CATCHES**
- [x] Consistent with IMPL-9's attempt unit, cross-checked explicitly — `:948-952` ("The unit is the attempt, not the card")
- [x] Suite passes

**Tests:** ✅ 7, including `test_the_worked_example_reproduces_from_the_document`.

**Notes:** Independently reproduced outside the suite — `sha256({"hypothesis": "An attempt is one coherent repair strategy."})` = `sha256:0852b470842e29a6…` → `hyp_0852b470842e29a6`, exactly as the document prints. The double-encoding trap is real and was confirmed: the guide's own published formula yields `sha256:a1560a82…`, while its published values reproduce under `sha256({...})` without the surplus `canonical_json`. Deviation 2 of the implementation report — dropping `case_ids` from the digested object — is the correct call and is *required* by the contract's own anti-bypass argument at `:954-957`.

---

### IMPL-17: State the integration `case_ids` union rule — ✅

**DoD checklist:**
- [x] Rule and ordering consequence in the contract — `references/lineage-v4.md:968-980`; mutation probe on `:968` → **CATCHES**
- [x] The `start-impl` sentence recorded for Workstream H — applied at `start-impl/SKILL.md:668`
- [x] Suite passes

**Tests:** ✅ 4, including `test_the_rule_the_sentence_describes_is_the_rule_the_code_enforces` — a behavioural check against `INTEGRATION_CASE_SCOPE_MISMATCH`, which had zero coverage before.

---

### IMPL-8: Reconcile `--expect` with `expected_graph_heads` — ✅

**DoD checklist:**
- [x] Both spellings work; both with different values is an error — `resolve_expected_heads` (`lineage/cli.py:77`) raises `CONFLICTING_EXPECTED_HEADS`, pinned by `test_conflicting_spellings_are_refused_rather_than_silently_resolved`
- [x] Help text names `expected_graph_heads` — `test_help_text_names_the_canonical_field_on_every_cas_subcommand`
- [x] Suite passes

**Tests:** ✅ 6, including a real CAS chain exercising both spellings interchangeably.

**Notes:** The card named three subcommands; the implementation covered four — `impl-verify-record` was found by grep and included. Wider than the card, correctly.

---

### IMPL-9: State the unit of an attempt — ✅

**DoD checklist:**
- [x] Definition appears once; preflight and append steps refer to it — `start-impl/SKILL.md:62`, referenced from steps 1 (`:102`), 4 (`:136`) and 5
- [x] Report template's Lineage block is a list — `:1022-1026`
- [x] A contract test pins the definition sentence — mutation probe on `:62` → **CATCHES**
- [x] Suite passes

**Tests:** ✅ 6, including `test_one_attempt_over_the_whole_run_burns_the_worked_cards_hypothesis` — behavioural, not a string pin.

---

### IMPL-10: Make `impl-guide` emit hypotheses in that unit — ✅

**DoD checklist:**
- [x] Card template carries no hypothesis; workstream header does — `impl-guide/SKILL.md:317-327` (header) and `:360-400` (card)
- [x] Digest convention matches IMPL-6 — `:334-347` reproduces the contract's inputs and both traps
- [x] A contract test pins the template shape — verified by the decisive mutation: inserting `**Hypothesis ID:**` back into the fenced card block → **CATCHES**
- [x] Suite passes

**Notes:** The guide required an ownership decision before Round 2. Attempt scope and file ownership are orthogonal, and the run split them correctly: the case stayed in attempt D while Workstream E made the edit in the file it owns. Deviation 1 of the implementation report, recorded and sound. A first mutation probe on the *prose* sentence at `:357` did not fail the suite; the DoD asks for the template shape, and that is pinned.

---

### IMPL-11: Name the deferral attempt as a normal round shape — ✅

**DoD checklist:**
- [x] Named step with its scoping rule — `start-impl/SKILL.md:404-410`; mutation probe → **CATCHES**
- [x] Rejected alternative recorded with its reason — `:416-421`
- [x] A contract test pins the step — `test_the_deferral_attempt_is_a_named_step_with_its_scoping_rule`
- [x] Suite passes

**Notes:** Written as a **timing** rule (deadline = the `implemented` progress event, not integration) rather than the card's framing. The card inherited its deadline from the source review, and the run proved that deadline wrong behaviourally against a ledger holding zero integration events — `test_implemented_closes_the_attempt_before_any_integration`. Deviation 3, and the stronger answer: `allowed_transitions["implemented"]` is empty, so the window closes earlier than the review claimed. The card's DoD is met in letter and in intent.

---

### IMPL-21: Put the attempt lifecycle into the round procedure — ✅

**DoD checklist:**
- [x] The round procedure names when attempts come into existence and why — `start-impl/SKILL.md:370-387`; mutation probe → **CATCHES**
- [x] Suite passes

**Tests:** ✅ 5, including `test_an_attempt_opened_before_the_previous_integration_cannot_be_integrated` — the head precondition proved, not asserted.

---

### IMPL-2: Give the planning run a route for what it observes — ✅

**DoD checklist:**
- [x] The skill names the receiving run and the required structure — `impl-guide/SKILL.md:269-285`; mutation probe on `:270` → **CATCHES**
- [x] Rejected option and its reason recorded — `:287-295`
- [x] `CASE_OPENING_ARTIFACT_TYPES` unchanged — verified directly: byte-identical at `c1c70e6` and `HEAD` (`{"review", "verification_report", "implementation_report"}`), and pinned by an equality test at `tests/test_lineage_v4_planner_contract.py:141`
- [x] A contract test pins the instruction
- [x] Suite passes

---

### IMPL-4: Shorten the guide naming rule — ✅

**DoD checklist:**
- [x] Produces a name under ~60 characters for a chained source — `impl-guide/SKILL.md:196-215`; the worked chained case goes 131 → 50 chars
- [x] Existing guides are not renamed — `:216-218`, with the `document_ref` binding as the reason
- [x] Suite passes

**Notes:** Third occurrence in `references/goal-loop.md:34` was also fixed. The card's scope was `impl-guide/SKILL.md`, and within that scope the DoD is fully met — but the same composition pattern survives in two other skills (holistic finding 2, below), which is a new finding, not a gap in this card.

---

### IMPL-5: Source the guide digest from its registration event — ✅

**DoD checklist:**
- [x] NEXT STEP no longer asks the guide to contain its own digest — `impl-guide/SKILL.md:511-513`
- [x] The skill prints the digest after registration — step 7.7 at `:235-240`; mutation probe → **CATCHES**
- [x] Suite passes

**Notes:** Two sites, not one — the retrieval header asked for the same impossible value and is now explicitly disclaimed at `:435-438`. The card named one.

---

### IMPL-7: Collect process findings before finalization — ✅

**DoD checklist:**
- [x] The step exists before finalization and names what to capture — `impl-guide/SKILL.md:170-191` (Step 6, ahead of Step 7's registration)
- [x] It points at IMPL-2's route — `:190`
- [x] Suite passes

---

### IMPL-12: The last snapshot must follow the last in-scope write — ✅

**DoD checklist:**
- [x] Rule stated, file list explicit — `start-impl/SKILL.md:872-895`; mutation probe on `:872` → **CATCHES**
- [x] Step order satisfies the rule without the operator reordering anything — `:897-902` fixes the last round's order, and the merge protocol pulls the writes ahead of the round commit at `:644-649`
- [x] A contract test pins the rule sentence
- [x] Suite passes

**Tests:** ✅ 9, and two of them assert against the live `DEFAULT_EXCLUSIONS` rather than against prose — `test_the_enumerated_exclusions_are_the_ones_the_snapshotter_holds`.

**Notes:** The run that implemented this card followed it: `CLAUDE.md`, `version.txt` and `CHANGELOG.md` all landed in `074c764` before the snapshot the integration pins. Verified independently — a fresh snapshot under the run's exclusion convention still returns `sha256:dc80d9d7…`, equal to `current_refs`.

---

### IMPL-13: Remove worktrees after each round — ✅

**DoD checklist:**
- [x] The round procedure removes worktrees after tags are confirmed — `start-impl/SKILL.md:651-659`, ordered after the picks landed, with the branch-deletion hazard explained; mutation probe → **CATCHES**
- [x] `lineage/snapshot.py` unchanged — verified directly: `git diff c1c70e6 HEAD -- lineage/snapshot.py` is empty, `DEFAULT_EXCLUSIONS` byte-identical
- [x] Suite passes

---

### IMPL-14: State the committed-tree precondition — ✅

**DoD checklist:**
- [x] Precondition in `BEFORE YOU START`, naming the operator decision — `start-impl/SKILL.md:297-327`, `:309-311`; mutation probe on `:303` → **CATCHES**
- [x] The fallback carries its loss warning at the point of use — `:622-630`, including the refusal-is-not-a-workaround rule
- [x] Suite passes

**Notes:** The card named only the dirty-tree half. The implementation added the untracked-input half (`:315-322`), which is the one that would have silently broken this very run — the guide and its source review were untracked at run start.

---

### IMPL-15: Verify each agent commit's base before picking it — ✅

**DoD checklist:**
- [x] The agent prompt template carries the expected base — `start-impl/SKILL.md:459-495`, non-destructive recovery first (`git merge --ff-only` / `git checkout`, never `git reset --hard`)
- [x] The ancestry check is a named step before the pick, with a failure branch — `:579-600`; mutation probe on `:583` → **CATCHES**
- [x] Suite passes

**Tests:** ✅ 10, including `test_the_two_ancestry_uses_are_told_apart`.

**Notes:** The unplanned stale-tag fix belongs here and is correct. Independently confirmed: `git merge-base --is-ancestor` cannot answer "did this work land" under a cherry-pick protocol, and `git cherry` can — step 7 now uses it, with the false-alarm residual disclosed.

---

### IMPL-16: Replace hand-parsing the event log with `project-cases` — ✅

**DoD checklist:**
- [x] The skill no longer instructs reading event files — `start-impl/SKILL.md:263-267` forbids it explicitly; mutation probe on `:254` → **CATCHES**
- [x] The "known dead ends" briefing sources every field from `project-cases` — `:430-457`, and `test_every_field_the_block_interpolates_is_one_the_command_returns` checks that against the command's real output
- [x] Suite passes

**Notes:** The three answers that are *not* attempt history (`attempt_count: 0`, a wrong case ID, a missing ledger) are told apart at `:269-279` — beyond the card, and the distinction that keeps an agent from launching blind.

---

### IMPL-18: Make the report Lineage block repeatable — ✅

**DoD checklist:**
- [x] The template expresses ≥2 attempts, ≥2 integrations and ≥1 movement without improvisation — `start-impl/SKILL.md:1017-1038`, three independent lists
- [x] A contract test pins the shape — mutation probe on the movement slot `:1033` → **CATCHES**
- [x] Suite passes

**Notes:** The proof is the run's own report — 9 attempts, 3 integrations, movement slot printed as `none` with its reason. The `none` slot is kept deliberately, so a run that moved no code is distinguishable from a run that forgot to say.

---

### IMPL-19: Tell agents the ledger is not theirs — ✅

**DoD checklist:**
- [x] No agent-facing instruction runs the lineage `lint` — `start-impl/SKILL.md:504-527`; mutation probe on `:520` → **CATCHES**; `test_no_agent_facing_instruction_runs_the_lineage_lint`
- [x] The orchestrator's own check is unchanged — `:529-532` declares it, `test_the_orchestrators_own_check_is_declared_unchanged`
- [x] Suite passes

**Notes:** Also disambiguates the project's code linter from the graph `lint` (`:534-537`) — the two words are one letter apart and reach the agent in the same prompt.

---

### IMPL-20: Detect the quality tier once — ✅

**DoD checklist:**
- [x] The tier is detected and stated once — `start-impl/SKILL.md:187-205`, in `### Read the plan and establish a baseline` step 6
- [x] The prompt template interpolates it — `:350`, pasted verbatim
- [x] A tier-1-only repository produces no per-prompt hand-written exception — the "absent by fact, not by omission" sentence is pinned, and `### Final check` reads the line rather than re-detecting (`:912`)
- [x] Suite passes

**Notes:** A probe deleting only the `Quality tier:` header line did not fail the suite; deleting the detection step does → **CATCHES**. The mechanism is pinned; that one header line is not, which is a test-strength observation rather than a DoD gap.

---

### IMPL-22: Collect process findings before finalizing the report — ✅

**DoD checklist:**
- [x] The step exists before finalization — `start-impl/SKILL.md:953-991`, ahead of `### Implementation report and lineage postflight`
- [x] It names the required structure and points at IMPL-3's carry rule — `:977-983`; mutation probe → **CATCHES**
- [x] Suite passes

**Notes:** It also states why collecting writes no file and therefore does not disturb IMPL-12's ordering — two cards in the same file that could have contradicted each other and do not.

---

## Holistic audit

### Consistency across cards — ✅

Twenty-two cards across five files, and the three places they could have contradicted each other are reconciled rather than merely non-conflicting:

- **IMPL-12 (snapshot ordering) vs IMPL-11 (deferral ordering) vs IMPL-13 (worktree teardown).** All three write ordering rules into one procedure. The merge protocol's numbered list (`:635-696`) and `### The last snapshot follows the last in-scope write` (`:897-902`) cross-reference each other by section name, and the last-round variant is stated once, in the section that owns the rule.
- **IMPL-9 (attempt unit) vs IMPL-6 (digest inputs) vs IMPL-10 (guide emission).** The definition and the digest inputs live in the contract; `impl-guide` and `start-impl` each read them from there and neither redefines them. `start-impl:69-71` says so explicitly ("reproduce none of them here").
- **IMPL-3 (carry rule) vs IMPL-22/IMPL-7 (collection steps).** Both collection steps point at the contract's column set instead of restating it; `start-impl:1127-1132` and `impl-verify:515-519` are the same instruction pointing at the same rule.

No duplication was introduced. `ref_set_is_current_or_carried_forward` and `OBSERVING_RUN_TYPES` each *removed* a duplicate pair.

### Regressions — ✅

- `python3 -m unittest discover -s tests -t .` → **Ran 315 tests, OK**, exit 0.
- Baseline independently re-measured at the round base `c1c70e6` in a throwaway worktree: **164 tests, OK**. +151 is exact.
- No `skipTest`, `@unittest.skip` or `expectedFailure` anywhere in `tests/`; no pre-existing test deleted.
- `./install.sh` → 32 links across 2 agents, exit 0. All 16 skill directories resolve `references` as a real symlink (`[ -L {skill}/references ]`).
- `lint` → `complete`, 0 errors, 0 warnings, 102 events / 36 cases / 16 attempts / 23 artifacts.

### Missed aspects — ✅

The source review holds exactly 22 findings and the guide made 22 cards, one per finding, numbered identically. Nothing was filtered out — the severity filter was `low`, i.e. everything. No proposal from the source report went unimplemented.

The implementation report's own ten `## Findings` rows are correctly *not* cards: they have no case, because no review has observed them. They are carried as table rows so `ingest-findings` can read them, which is the route IMPL-3 defines. Two of them were independently confirmed live during this verification and are restated below as findings 1 and 3 so they are not mistaken for card failures.

### Implementation cleanliness — ✅

- No WIP, debug or fixup commits between `c1c70e6` and `HEAD`; eleven commits, each naming its card IDs.
- No commented-out code and no new `TODO`/`FIXME` in the `lineage/` diff.
- `CHANGELOG.md` carries a full `## [1.17.0] - 2026-07-27` entry; `version.txt` is `1.17.0`; `CLAUDE.md` was updated with the new gotchas, the 22-case pointer and the `project-cases` read instruction.
- No migrations exist in this project.

### Quality metrics — ✅ (with the tooling caveat stated, not hidden)

Quality tooling is **not configured** — no `package.json`, `pyproject.toml`, `Makefile`, `.coveragerc`, `pytest.ini`, `setup.cfg` or `tox.ini` exists. This is a tier-1 repository and the implementation report's `N/A` for branch coverage and mutation score is accurate, not evasive.

Because the whole 1.17.0 change set is markdown contract text pinned by exact-string tests, and because a vacuous `assertIn` is this repository's known and twice-demonstrated failure mode, coverage was replaced with a **hand-mutation sweep of the pins this verification depends on**: nineteen probes, each deleting or corrupting the sentence a card's DoD rests on and re-running the owning test module.

| Probe outcome | Count |
|---|---|
| Deletion caught by the suite | 19 |
| Deletion not caught | 0 (after resolving the two below at their DoD level) |

Two probes initially passed and both were resolved by probing the artifact the DoD actually names: inserting a hypothesis back into `impl-guide`'s fenced card template → caught; deleting the whole tier-detection step → caught. The working tree was restored and re-verified clean after every probe.

### Security & performance of new code — ✅

- `heads_carried_into` (`lineage/model.py:95`) terminates: `reached` only grows, each pass appends a state not already present, so it is bounded by the number of distinct recorded head states. No unbounded loop, no retry without a limit.
- The widened admission is bounded in the right direction. `revert`, `rollback` and `override` remain outside `CARRY_FORWARD_OPERATIONS`, and the extra `verified_resolved` condition closes the one hole pure carry-forward opened. Both are covered by tests that assert the refusal, not the acceptance.
- `projection.py` is read-only, takes no writer lock and appends nothing — safe against a live ledger, which is what makes it usable from `start-impl` step 8.
- `resolve_expected_heads` refuses a missing precondition rather than defaulting one, and refuses a conflicting pair rather than picking silently — the correct direction for a CAS guard.

---

## Findings (sorted by severity)

| # | Type | Severity | Source | Location | Problem | Recommendation |
|---|------|----------|--------|----------|---------|----------------|
| 1 | Design defect | ⚠️ med. | holistic | `lineage/resolver.py:285` | Confirmed live at the verified ref: `_resolve_guide` gates `source_ref_set` through `_current_ref_gate` (strict equality), so a report whose findings IMPL-1 now admits at a carried-forward ref still cannot be planned from. Admission and planning disagree about currency. | Decide whether the planning window relaxes too, and change only that call site — `_current_ref_gate`'s three other callers (`expected_head_set`, `verified_ref_set`, `audited_ref_set`) must stay strict. |
| 2 | Stale instruction | ⚠️ med. | holistic | `start-impl/SKILL.md:1002` and `:1143`; `impl-verify/SKILL.md:171`, `:192`, `:294`, `:315` | The `{guide-name}-…-{artifact_id}.md` composition IMPL-4 removed from `impl-guide` survives in six sites across two other skills. Following `start-impl:1002` literally would have named this round's implementation report at ~115 characters; the run wrote a 52-character name instead and recorded no deviation, so the instruction is both stale and silently unfollowed. The implementation report's `## Warnings` counted this pattern at two occurrences; it has at least eight. | Apply IMPL-4's subject-slug rule to the implementation-report and verification-report names, or state explicitly that `{guide-name}` means a short subject slug. This is a third occurrence of the pattern — extract the rule rather than fixing a fourth site inline. |
| 3 | Design defect | ⚠️ med. | holistic | `lineage/resolver.py:274` | Confirmed live: `_resolve_guide` accepts `{review, merged_review, verification_report, legacy}` while `CASE_OPENING_ARTIFACT_TYPES` includes `implementation_report`. After IMPL-1 such a report can open cases and can never be named as `/impl-guide`'s source — including this round's own implementation report, whose ten findings therefore have no planning route. | Decide whether an implementation report should be plannable. Adjacent to the source review's finding #2 and to finding 1 above; all three are the same seam. |
| 4 | Documentation defect | 💡 low | holistic | `CHANGELOG.md:11`, `CLAUDE.md:209` | Both say the 22 cases were implemented across "three rounds and **eight** attempts". The graph holds **nine** for this guide — the ninth is `att_r3_deferral_contractrow_20260727`, the deferral attempt this same release introduced as a named mechanism. The implementation report says nine. | Correct both to nine. The undercount is the guide's *planned* attempt-group count, and the release note describes the mechanism that produced the ninth two paragraphs later. |

None of these is a card failure. Findings 1 and 3 were already carried as rows in the implementation report's `## Findings` table; findings 2 and 4 are new here and are stated as rows so a later review can observe them.

## Recommendation

✅ **Implementation complete** — 22 of 22 cards implemented, 76 of 76 DoD points met, 315/315 tests passing, no critical findings, no regressions. The iteration can be closed.

The four findings above are follow-on work, not blockers. They cannot become cards from this report alone: they need a review that observes them (`/redo-code-review` against `artifact_pipeline_review_20260727`, or a scoped review), because a verification report's findings table is the input `ingest-findings` reads and finding 3 is precisely the gate that currently stops an implementation report from being planned from.

## Case outcomes

| Case | Attempts | Observation | Evidence state | Case outcome | Reason / exact proof |
|------|----------|-------------|----------------|--------------|----------------------|
| `case_9c23882cc1a5a775b6be0c59` (IMPL-1) | 1 | not_observed | verified | verified_resolved | `tests/test_lineage_v4_findings_ingress.py:193,216,236,261,292,320,372` pass at `sha256:dc80d9d7…` |
| `case_6c9bf88a7070d0c09810cc66` (IMPL-3) | 2 | not_observed | verified | verified_resolved | `references/lineage-v4.md:630` + mutation probe CATCHES; `start-impl:1128`, `impl-verify:516` |
| `case_912cd9b660292ca51dd47997` (IMPL-6) | 1 | not_observed | verified | verified_resolved | `references/lineage-v4.md:918-923`; worked example reproduced outside the suite |
| `case_b0433bdebaa03bd2fba94f24` (IMPL-17) | 1 | not_observed | verified | verified_resolved | `references/lineage-v4.md:968-980`; `INTEGRATION_CASE_SCOPE_MISMATCH` behavioural test |
| `case_b8c7aeeac886622583362a14` (IMPL-8) | 1 | not_observed | verified | verified_resolved | `lineage/cli.py:53-96`; `tests/test_lineage_v4_cli_flags.py` 6/6 |
| `case_bcf32984fab665876684660f` (IMPL-9) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:62`; mutation probe CATCHES |
| `case_e4f26f80d681a7f1987a0c82` (IMPL-10) | 1 | not_observed | verified | verified_resolved | `impl-guide/SKILL.md:317-327`, `:360`; template-shape mutation CATCHES |
| `case_31fe8a442e724b32ef624fbb` (IMPL-11) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:389-428`; `test_implemented_closes_the_attempt_before_any_integration` |
| `case_04bff217d3ef50c9589d31c9` (IMPL-21) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:370-387`; head-precondition behavioural test |
| `case_43fa5aa63968f1b0fad34b0a` (IMPL-2) | 1 | not_observed | verified | verified_resolved | `impl-guide/SKILL.md:262-295`; `CASE_OPENING_ARTIFACT_TYPES` byte-identical to `c1c70e6` |
| `case_cb2723e4bc74890dd1cce968` (IMPL-4) | 1 | not_observed | verified | verified_resolved | `impl-guide/SKILL.md:196-218`; 131 → 50 chars on the chained case |
| `case_03176fdcbc4bd2ca24179d28` (IMPL-5) | 1 | not_observed | verified | verified_resolved | `impl-guide/SKILL.md:235-240`, `:435-438`, `:511-513` |
| `case_5b52732d4fcdd34c0d8514a9` (IMPL-7) | 1 | not_observed | verified | verified_resolved | `impl-guide/SKILL.md:170-191`, before step 7's registration |
| `case_0534c4affce87fd8ffb6f2fe` (IMPL-12) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:870-908`; fresh snapshot equals `current_refs` |
| `case_05d25a2a7ef6dc63ed06e08f` (IMPL-13) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:651-659`; `lineage/snapshot.py` diff empty |
| `case_13f27e7c06ff5aee3f1ca7e6` (IMPL-14) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:297-327`, `:622-630` |
| `case_c9a9f4d5cf52c63a3196ba75` (IMPL-15) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:459-495`, `:579-600`, step 7 `git cherry` |
| `case_cabf3a4071215114f860ae4d` (IMPL-16) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:250-286`, `:430-457` |
| `case_cc867b945c6465294ec650ba` (IMPL-18) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:1017-1060`; the run's own report is the instance |
| `case_8638b5049b00dd7932af88ef` (IMPL-19) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:504-537` |
| `case_2d22be039935b0ce82e73541` (IMPL-20) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:187-205`, `:350`, `:912` |
| `case_bf6e6fb6ea6622c19039336c` (IMPL-22) | 1 | not_observed | verified | verified_resolved | `start-impl/SKILL.md:953-991` |

Attempt counts are read from `python3 references/lineage-v4.py project-cases --root . --case-id {case_id}` as `attempt_count`. `case_6c9bf88a7070d0c09810cc66` stands at 2 — `att_r3_contractvocab_20260727` and the round's deferral attempt `att_r3_deferral_contractrow_20260727` — which is the deferral mechanism working as designed, not a repeated failure. No case reaches the three-attempt scoping threshold. Every other case is a first verification at 1.

Aggregate outcome: **`passed`** — all 22 covered cases `resolved`, `outstanding_case_ids` empty.

## Suggested CLAUDE.md Updates

### Known Issues Updates

**RESOLVED — remove the entire section `### The pipeline review's 22 cases — implemented 2026-07-27, none verified`.** All 22 are `verified_resolved` on the lineage graph by this report's `verification_recorded` event. Replace it with one line pointing at `project-cases`, since the graph is authority for the outcome and this file is not.

**CORRECT — `CLAUDE.md:209` and `CHANGELOG.md:11`:** "three rounds and eight attempts" → **nine**. The ninth is the deferral attempt the same release introduced.

**ADD to `Not graph cases`:**
- **The `{guide-name}-…-{artifact_id}` composition IMPL-4 removed from `impl-guide` survives in `start-impl` and `impl-verify` — six sites.** Following `start-impl:1002` literally names an implementation report at ~115 characters; the run that wrote that instruction did not follow it and recorded no deviation. Counted as a 2-occurrence warning when it is at least an 8-occurrence pattern — medium
- The two seams confirmed live by this verification — `_resolve_guide`'s strict `source_ref_set` gate and its exclusion of `implementation_report` — are already listed; this verification is their second independent confirmation, now at `sha256:dc80d9d7…`

### Pattern Clarifications

- **Gotchas > exact-string testing:** the existing rule says to scope assertions between anchors. Add the corollary this verification used: **probe the artifact the DoD names, not the nearest sentence.** Two probes here passed against prose while the mechanism underneath was correctly pinned — the fenced template block and the detection step, not the sentence describing them, are what the DoD rests on.

### New Patterns to Document

- **Hand-mutation as the coverage substitute in a tier-1 markdown repository.** Where the change set is contract text and the tests are exact-string pins, deleting each pinned sentence and re-running the owning module is the only measurement that distinguishes a pin from a decoration. Nineteen probes cost minutes and are reproducible; record it beside the quality-tier note so the next verification does not report `N/A` and stop there.

## Suggested Memory Updates

### Feedback

- **When a card's DoD and its own stated rationale disagree, verify against the code and say which won.** Three cards here were implemented against the code rather than the card — IMPL-1's "only widens" safety claim was false, IMPL-6's guide-published digest formula double-encoded, IMPL-11 inherited a deadline the review got wrong — and each deviation was proved behaviourally before being taken. **Why:** a card is a plan written before the work; the code is the thing being described. Silently following a wrong card ships the defect with a green checkbox. **How to apply:** when an instruction and the code disagree, write the test that decides it, take the code's answer, and record the discrepancy as a deviation so it is not rediscovered as a contradiction.

## Next step

To turn the four findings above into cards, they must first be observed by a
review: `/redo-code-review` against prior review artifact
`artifact_pipeline_review_20260727` at the current frontier, or a scoped review
of the seam findings 1–3 share. Then `/impl-guide` on that review's artifact.
