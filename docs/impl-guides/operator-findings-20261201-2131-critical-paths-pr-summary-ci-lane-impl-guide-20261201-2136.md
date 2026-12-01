# Implementation guide — critical business paths: a repository record with its code-owned reader (OP-01), a per-card critical-business-path line (OP-02), a unit-level-only verification state (OP-03), a running-app versus stub outcome split (OP-04), a code-rendered PR and Jira summary (OP-05), the running-app lane as a CI job with an owner gate (OP-06), and every rule reaching its agent through a code-owned builder (OP-07)

**Toolkit version:** 16.12.60
**Source:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`
**Generated:** 2026-12-01 21:36 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261201-2136-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261201-2136.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261201-2136.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the G-423 package from one root, `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`. Its seven findings become seven cards, one per finding, in three agents and three waves:
- `OP-01` → IMPL-1: `tools/critical_paths.py` with its shared text readers, `record_errors`, `record_skeleton` and the `check` and `skeleton` CLIs; `references/critical-paths.md` `## Repository record`; learn-project's one line and its `--critical-paths` mode; this repository's own `none` record; `tests/test_critical_paths.py`.
- `OP-02` → IMPL-2: `card_fields` and `card_errors`; `## Card field` and `## Writer duties`; impl-guide's 44 B template line; the staged guide test, run with the target's record.
- `OP-03` → IMPL-3: `verification_errors`; `## Verification`; impl-verify's one line; verification preflight and the staged verification test.
- `OP-04` → IMPL-4: `outcome_errors`; `## Outcome`; outcome-review's one line; outcome preflight and the staged outcome test.
- `OP-05` → IMPL-5: `tools/pr_export.py summary` with `summary_skeleton`, `summary_refusals` and `render_summary`; `references/change-summary.md`; pr-export's one line and `--body-file`.
- `OP-06` → IMPL-6: the lane rules in `card_errors`; `## Running-app lane in CI`.
- `OP-07` → IMPL-7: `context_block`; its calls in `build_packet` (reached by the `build` CLI), `render_brief` and `protected_payload`; the whole-tree pin.

IMPL-1 is `high`: its triage line names the architectural change, a new shared mechanism every later card extends (the module, its readers and the reference). IMPL-2 to IMPL-7 are `standard`. Under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`, `standard` runs on Codex Luna and `high` stays with Claude, and a wave may not mix the two (`references/runtime-execution.md` Step 2). So:
- wave 1: IMPL-1 alone, native;
- wave 2: one delegated agent, IMPL-2, IMPL-3, IMPL-4 and IMPL-6, because all four extend the same module, reference, reader test module and staged test class;
- wave 3: one delegated agent, IMPL-5 then IMPL-7.

The decisions are recorded in three places:
- `docs/audits/operator-decisions-20261201-1920-ldr-cycle-and-consumer-queue.md#G-423` holds Mateusz's binding minimum and his CI decision.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md` holds `G-428-Q1` to `G-428-Q16`: the coordinator's continuous-mode defaults for Mateusz's review, with his own answers on Q8 (CI) and Q13 (no delivery slimming).
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10` sends economy and standard implementation to Codex Luna.

The floor is `medium`. `OP-03` is `critical`; the other six are `medium` (`G-428-Q10`). The source's own Handoff names this invocation.

**Mateusz's binding constraints for this package, quoted:**
- The binding minimum, `G-423`: "wlasnie super by przy każdym PR lub zadaniu na jirze było to krótkie streszczenie na co zerknąć i której części systemu to dotyka jak wlasnie skille robia zmiany w "obcym" repo". Every PR and every Jira task a skill produces for a foreign repository carries a short summary of what to check by hand and which part of the system it touches (IMPL-5).
- The lane, `G-423` and `G-428-Q8`: "ok tylko niech to nie bedzie lokalny smoke lane tylko zeby dodac do projektu w ci". A running-app lane ends as a CI job in the target project; without CI it is an owner gate the toolkit surfaces, never a silent local fallback (IMPL-6).
- The delivery family, `G-428-Q13` (E-23): "no spoko, na razie po prostu nie odchidzaj tego delivery bo to strach ze zepsujemy". Nothing moves off any delivery skill's mandatory path, and no existing paragraph of a delivery skill moves or is reworded to make room.
- The correction, `G-428-Q15` (E-21): "on demand" never depends on an agent choosing to read a file. The rules reach each role by code-owned inclusion, `context_block` into `build_packet`, `render_brief` and `protected_payload`, and every produced artifact has a fail-closed reader, so a skipped read produces a refusal, never silent drift. Agents skipped deeper files when the delivery family was slimmed before.

**One card needs a decision.** IMPL-1 carries two measured questions in one `**Decision needed:**`, answered before wave 1 is prepared (`## Open at planning`): how `review-cycle/SKILL.md`'s step table claims the new `tools/critical_paths.py`, and how learn-project's line meets its 68,000 B invocation budget. Neither was in the source.

The package stamp `2136` is the coordinator's: the parent cycle plan `docs/impl-guides/review-cycle-direct-change-20261201-2136.md` carries it, and the coordinator writes that plan after this guide. This planning run started after the coordinator's brief; its first reading ran at 21:43 CET. The planner wrote this guide and its Goal doc off-tree and ran the staged gate and plan admission in a shared clone.

`python3 references/finding_guard.py open --root .` at the planning base prints `open findings: 67 / 1939` (`plan/runs/open-base.txt`). `OP-01` to `OP-07` are among them, all `unplanned`. Each open ref's own finding row was matched against the subject's keywords (running app, critical path, critical business, E2E, smoke, PR description, Jira, `pr_export`, learn-project, QA depth, stub, `context_block`, code-owned inclusion, unit level, slim, decouple; `plan/runs/lineage-open.txt`). One other open row matches, on one word: `docs/audits/outcome-review-operator-findings-20260830-1244-learning-ingest-20260901-0002.md#EFF-02`, on "stub", about a spelling counter in the learning-ingest cycle. It is not this subject, so no card carries an extra recurrence Source.

The subject's lineage, walked before any card was written:
- **The PR text.** `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-03` built pr-export (16.12.36): the clean export branch, `tools/pr_export.py` and `tests/test_pr_export.py`. It was verified and closed `achieved` by `docs/audits/outcome-review-operator-findings-20261128-1253-conventions-and-pr-export-20261128-1842.md`. It converged on its own subject, the export cut, and wrote no PR body; it is no attempt on `OP-05`'s summary.
- **Paths, running-app evidence, the lane and code-owned rule blocks.** No earlier card recorded a business path, a running-app verification state, a stub-versus-app outcome split, a PR or Jira summary, a CI lane, or a code-owned rule block for these roles (`E-05` to `E-11`, `E-22`).
- **The delivery family's load.** The slimming that broke delivery (`E-21`) is the history of a different subject, the family's per-invocation load. `G-428-Q13` answers it "not now", and this package moves nothing off any mandatory path.

The convergence gate, per finding: `OP-01` to `OP-07` each have attempted count 0. Neither arm fires. The paperwork gate does not fire either: no earlier cycle on these subjects exists to count.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row.

## Planning base and evidence

- **Base.** The planning base is `708fe8f9527c744e111f801cffaa4994bf1cbd34`, the register's commit. The source read the tree at `89ea8e6f`. `git diff --stat 89ea8e6f 708fe8f9` names three documents only (the spec, the source and the register), and `git diff --quiet 89ea8e6f 708fe8f9 -- tools tests references '*/SKILL.md' CLAUDE.md version.txt` exits 0. Every source reading at the planning base prints its emission value line for line: `OP-01` 3 lines, `OP-02` 2, `OP-03` 2, `OP-04` 2, `OP-05` 3, `OP-06` 2, `OP-07` 5 (`plan/runs/base-readings.out`, identical to the source author's `readings/head-readings.out`).
- **Trees,** all `git clone --shared` clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/g423/`:
  - `pclone`, at the planning base. The staged gate and plan admission ran there over this guide and its Goal doc, staged. It is left in place.
  - `pbase`, at the planning base. Every base reading, the open set and every reader derivation ran there.
  - `pstand`, the planner's stand-in tree. It holds the source author's probe patch `plan/author-probe.patch` (SHA-256 `688b5f15e62ccffc93f33a67dd4a5a58a59dddc03e5cf69ceda99366d37fa2b8`) and the author's stand-in module, plus four planner changes: the learn-project line with `<resolved-toolkit>/`, a +27 B step-table claim, a `check`/`skeleton` CLI with a stand-in `tests/test_critical_paths.py`, and `build_or_refuse` routed through `build_packet` with the planner block. Stand-ins are planning evidence, not deliverables; a writer may word and build everything differently.
  - `pctl`, the planning base for the dispatcher classification, the negative controls and the wave-1-only context check, restored after each run.
- **How the readings ran.** `plan/` below is this planner's folder in that `g423/` directory. Every command runs through `/bin/sh -c` from the tree's root, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`) and `PYTHONDONTWRITEBYTECODE=1`. `plan/readings.py` extracts each `Read how` command from the committed source report and runs it. The leads are `plan/leads/L1.cmd`, `plan/leads/L7.cmd` and `plan/leads/mandatory.cmd`, one line each. `plan/assemble.py` copies every `Read how` and `Value at emission` cell into this guide byte for byte. Logs are in `plan/runs/`. Every run exited 0.
- **What the stand-ins showed that the source did not count.** On `pstand` all seven readings print nothing (`plan/runs/stand-readings.out`). Its readers, run by class, show:
  1. **The step table** (`plan/runs/stand-stepownership.out`). A tracked `tools/critical_paths.py` reddens `tests.test_continuous_mode_contract.StepOwnershipTests.test_every_shipped_tool_is_claimed_by_a_step` and `test_every_step_names_a_tool_an_operator_act_or_its_open_finding` (`tools/critical_paths.py: no step of a round names it`). Appending `; `tools/critical_paths.py`` to the `worker packets` row (+27 B, 47,764 → 47,791 B) makes both pass with `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests` (22 tests; `plan/runs/stand-claim-B.out`). The context check then prints `context budget: check OK; 0 files changed` for that growth, and the `CLAUDE.md` context one-liner prints `(39444, 'delivery')` for `review-cycle/SKILL.md` (from `(39471, 'delivery')`).
  2. **The recipe sweep** (`plan/runs/stand-recipe-tracked.out`). The author's learn-project line names `tools/critical_paths.py skeleton` without a prefix after the verb "runs". Once the module is tracked, `InstalledToolkitRecipeSweepTests.test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit` reddens on `('learn-project/SKILL.md', 'tools/critical_paths.py')`. The `<resolved-toolkit>/` prefix clears it. While the stand-in was untracked the sweep passed vacuously, because it reads executables from `git ls-files`.
  3. **learn-project's own budget.** `tests/test_project_context_contract.py` holds `LEARN_PROJECT_INVOCATION_BUDGET = 68_000`, and learn-project reads 67,906 B at the planning base: 94 B of headroom. With the prefixed stand-in line (199 B) it reads 68,105 B, and `LearnProjectFanoutContractTests.test_frontmatter_description_and_memory_budget_are_unchanged` fails. The constant's published rule (`headroom_rule`, × 1.10 rounded up to the next 1,000 B) re-derives 75,000 B from 68,105 B.
  4. **The reference-citation sweep.** `tests.test_lightweight_contract.LightweightContractTests.test_every_reference_is_cited_by_an_active_instruction` fails its subtests `critical-paths.md` and `change-summary.md`. Both references are uncited by design (`G-428-Q15`), and the test's own hatch, `REFERENCE_CITATION_EXEMPTIONS`, exists for "a template fragment included by tooling rather than prose".
  5. **The card template's field count.** `tests.test_runtime_execution_contract.ExecutionPlanTierTests.test_card_template_records_an_optional_test_baseline` and `test_baseline_reader_counts_across_the_three_role_facing_contracts` both pin 10 card-template fields. The 44 B field line makes 11.
  6. **The lifecycle sink census.** The stand-in CLI's `(arguments.root / arguments.record).read_text(...)` is an unclassified site for `tests.test_lifecycle_path_census.LifecycleSinkCensusTests.test_whole_tree_has_no_untyped_or_unclassified_lifecycle_sink`.
  7. **The Source-field census.** The author's stand-in `outcome_errors` read card `**Source:**` refs with a backtick regex. `tests.test_source_field_census.SourceFieldCensusTests.test_no_source_value_is_read_by_a_code_span_only_route` names that line. The card reader is `finding_guard._card_source_refs` (bare, wrapped, grouped and abbreviated refs), and `report_preflight._guide_cards` keeps only `CR-`, `LCR-` and `IV-` refs, so it cannot serve `OP-` findings.
  8. **The context figures** (`plan/runs/stand-context-check.out`, `plan/runs/stand-context-classes.out`). With the three delivery lines the check names `delivery.measured_max_bytes` (recorded 240711, live 240858), `delivery: receipt does not equal live maximum`, `mandated_delivery_round.mandatory_path_bytes` (879755 → 880086) and `mandated_delivery_round.distinct_bytes` (433476 → 433807). Four tests fail, seven checks in all, until the re-record: `ContextCostTests.test_the_recorded_family_maximum_matches_a_live_remeasure` (delivery), `test_the_recorded_mandated_delivery_round_matches_a_live_remeasure`, `test_the_green_control_receipt_is_live_and_carries_its_own_arithmetic` and `test_a_receipt_does_not_pin_its_family_ceiling` (its review and memory subtests). At the planning base all 64 tests of those six classes pass. With wave 1's changes only (the learn-project line, the claim and the module), the check prints `context budget: check OK; 0 files changed` and `ContextCostTests` passes (43 tests), so the red window opens at wave 2's integration.
  9. **The planner's route.** `build_packet` has no caller in `tools/`. The `build` CLI runs `build_or_refuse`, which repeats `build_packet`'s loop. A `context_block` call inside `build_packet` alone therefore satisfies `OP-07`'s AST reading and reaches no planner. Routing `build_or_refuse` through `build_packet` while passing its own builder, and adding the planner block in `build_packet`, keeps `tests.test_context_packet` green in both layouts (56 tests each; `plan/runs/stand-packet-tests-2.out`), and `build` → `verify` round-trips a packet carrying the block. Delegating without passing the builder fails three refusal tests (`plan/runs/stand-packet-tests.out`), because a refusal lists every original its builder discovered.
  10. **The sandboxed read-source.** `read_source` recomputes `protected_payload`, and the terminal owner's grant reads only `tools/context_packet.py` (`G-419-Q2`); its instruction is never `/impl-verify` or `/outcome-review`. The author's probe put `context_block` on `protected_payload`'s common path; IMPL-7 keeps it inside the two role branches.
  11. **The record's path.** A staged `docs/plumbrule/critical-paths.md` classifies as `documentation` at the dispatcher, `"parse_shape": "non-lifecycle repository path"`, safe superset of the Markdown readers (`plan/runs/ctl-dispatch-record.out`). The guard does not count it: 1,981 artifacts in scope with it staged and without it.
  12. **The layout census.** `tools/pr_export.py` names no lifecycle mark, so `tests/test_pr_export.py` is outside `tests.artifact_layout.lifecycle_test_population` today. A test module joins the population only when it imports a lifecycle reader, spells a lifecycle path and builds a Git fixture.
  13. **The readers of the five changed `SKILL.md` files and `tools/pr_export.py`,** derived by `plan/readers_of.py` (an AST scan of `tests/*.py`), ran by class on `pstand`: 78 classes, 658 tests (`plan/runs/stand-skill-readers.out`). The only failures are items 3 to 5. The readers of a new tool and a new test module ran too: 214 tests, failing only on items 6 and 7 (`plan/runs/stand-newtool-readers.out`).
- **The mandatory paths.** At the planning base the delivery skills read: `impl-guide` 218,981 B over 10 files, `impl-verify` 240,711 B over 12, `outcome-review` 180,183 B over 6, `start-impl` 239,880 B over 13 and `review-cycle` 226,529 B over 10 (`plan/runs/base-delivery-mandatory.out`). The check `plan/leads/mandatory.cmd` prints the base files each of these five skills no longer reads: at the planning base `{'impl-guide': [], 'impl-verify': [], 'outcome-review': [], 'start-impl': [], 'review-cycle': []}`. Its negative control, on `pctl`, renames `references/measurement-corrections.md` inside `impl-verify/SKILL.md` and prints `'impl-verify': ['measurement-corrections.md']`.
- **Context and size.** At the planning base the `CLAUDE.md` context one-liner prints `(47019, 'delivery')` for `impl-guide/SKILL.md`, `(25289, 'delivery')` for `impl-verify/SKILL.md`, `(85817, 'delivery')` for `outcome-review/SKILL.md`, `(39471, 'delivery')` for `review-cycle/SKILL.md`, and `[]` for `learn-project/SKILL.md` and `pr-export/SKILL.md`. The files are 47,953, 47,205, 41,157, 47,764, 21,906 and 2,958 B. `python3 tools/skill_payload_budget.py` exits 0, with `impl-guide` 47 B under the 48,000 B target, a pre-existing warning.
- **Version.** The toolkit read `16.12.60` from `version.txt` at the start of this run, and that is the version recorded above.
- **Whole-tree baseline.** `Ran 6323 tests in 512.6s across 156 modules (0 failed)`: `python3 tools/concurrent_test_run.py`, the 16.12.60 release gate at `f1962aa2ebc51facfe46e0dfa6206ed117532460` on this host. Its 156 timing records are at `jobs` 18, total 6,323 tests, and every `returncode` is 0. Later commits are the release, the spec, this source and its register; they change gate inputs (`version.txt`, `CHANGELOG.md`, `CLAUDE.md`), so no run is reused. The round's own integrated whole-tree run, at its result commit, is its measurement. Every card adds tests, so the count rises.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261201-1920-ldr-cycle-and-consumer-queue.md#G-423`: the binding minimum and the CI decision, and the cycle's scope over learn-project, impl-guide, impl-verify, outcome-review and pr-export.
- `docs/audits/operator-decisions-20261201-2135-g423-source-defaults.md`, `G-428-Q1` to `G-428-Q16`. Among them: Q1 places the record; Q2 sets when the card line is owed and the risk rule; Q3 the running-app proof; Q4 places the readers in `tools/critical_paths.py`, run by staged tests, dispatcher unchanged and prospective; Q5 and Q6 add no outcome or class word; Q7 makes pr-export the summary's owner and writes no Jira issue; Q8 ends the lane in CI; Q9 sets impl-guide's headroom order; Q11 the out-of-scope list; Q13 no delivery slimming; Q15 code-owned inclusion and fail-closed readers; Q16 the round bound 20.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline; `high` stays with Claude.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. The module goes to `tools/`, as `G-428-Q4` and all seven readings name it; IMPL-1's Context says why no existing module suffices.
- Memory: the operator's global instructions tell a planner launched by a stage brief not to read the vault, because the cycle coordinator owns memory.

**Deviations from the source, with reasons.** None narrows a requirement:
1. **`review-cycle/SKILL.md` gains one step-table claim** (IMPL-1, decision (1)). The source said the file does not change; it did not count `StepOwnershipTests` (item 1).
2. **learn-project's line meets a budget the source did not measure** (IMPL-1, decision (2); item 3).
3. **Each new reference carries a `REFERENCE_CITATION_EXEMPTIONS` entry naming the tool that includes it** (IMPL-1, IMPL-5; item 4), because no `SKILL.md` may cite either (`G-428-Q15`). The tools print the references' text: `critical_paths.py skeleton` the `## Repository record` section, `context_block` the role sections, and `pr_export.py summary` `references/change-summary.md`. IMPL-7's pin checks that each exemption's reason holds.
4. **The two field-count pins move from 10 to 11** (IMPL-2; item 5).
5. **Census classifications.** The record read is classified in `NOT_LIFECYCLE` (IMPL-1; item 6). The summary reads guides through the lifecycle path owner, and if the layout census then counts `tests/test_pr_export.py` it is placed in `NOT_IN_LANE` (IMPL-5; item 12).
6. **`outcome_errors` reads card Sources through the guard's one card reader** and compares folded identities, never a backtick regex (IMPL-4; item 7).
7. **`build_or_refuse` builds through `build_packet`** (IMPL-7; item 9). The source's reading checks `build_packet` alone, which no tool calls; lead L7 reads the real route.
8. **`protected_payload`'s blocks stay inside the `/impl-verify` and `/outcome-review` branches** (IMPL-7; item 10).
9. **Planner additions that make the source's requirements checkable or code-owned:**
   - `check` refuses a record whose application runs and whose lane is not in CI while `CLAUDE.md` carries no Known Issues line naming the record, impact high (IMPL-1). The line is a learn-project output the source requires, and Mateusz's correction asks a fail-closed reader of every produced artifact.
   - Entry points carry a kind mark, `(cron)`, `(cli)`, `(callback)` or `(partner)`, for the four non-clickable kinds, so the summary knows where its STAGING and VAULT slots go (IMPL-1, IMPL-5).
   - `card_errors` refuses a guide that owes a first-wave lane card and carries none (IMPL-6, `G-428` (8)).
   - `verification_errors` refuses a row whose path or risk differs from its card's own line (IMPL-3).
   - `## Writer duties` holds the writer block's text (IMPL-2); IMPL-7 includes it.
   - A `full-read` refusal from `build` carries the planner block too (IMPL-7).
   - pr-export's step 6 prints `gh pr create … --body-file <body.md>` (IMPL-5), so the printed command and the new line agree.
10. **The context re-record is the final close's step.** `OP-07`'s Area names "one re-record of the delivery context figures"; per the coordinator's brief the final close's `context` step does it through the two-pass route, never a writer.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **Three waves.** Wave 1 is forced by tier and runtime (IMPL-1 is native `high`) and by dependency (every later card extends its module). Wave 2's one agent carries four cards because all four write the same module, reference and test module, three of them the same staged class, and two of them `draft_errors`. Wave 3's one agent runs IMPL-5 before IMPL-7: IMPL-5 reads IMPL-2's `card_fields`, and IMPL-7's pin and `OP-07`'s reading need `references/change-summary.md`, which IMPL-5 creates.
2. **The four wave relations, derived:**
   - Relation 1: IMPL-7's Definition of Done measures the delivery family's maximum over the `SKILL.md` lines IMPL-2, IMPL-3 and IMPL-4 write, so IMPL-7 takes a later wave than all three. IMPL-1's context check measures wave 1's own bytes.
   - Relation 2: no card creates a lifecycle artifact. IMPL-2, IMPL-3 and IMPL-4 extend one staged test class, and IMPL-2, IMPL-3, IMPL-4 and IMPL-6 extend the module and reference IMPL-1 creates; the first set shares Agent 2, and the second takes a later wave than IMPL-1.
   - Relation 3, derived by running the readers that hold the values: the three delivery lines move four context figures (the integration owner re-records them); impl-guide's line moves the two field-count pins (IMPL-2's Scope); learn-project's line moves its budget (IMPL-1's decision); the claim and the module move `StepOwnershipTests`' claimed set (IMPL-1's decision). No card changes `pyproject.toml` or a payload figure, and `tests/fixtures/` changes only at the final close's re-record.
   - Relation 4: no card removes anything another card measures.
3. **No claim conflicts.** IMPL-1 claims the record grammar and the module's text readers; IMPL-2 the card line; IMPL-6 the lane card; IMPL-3 the verification table; IMPL-4 the coverage table; IMPL-5 the summary; IMPL-7 the inclusion. The readings' guides and reports were checked against every card's refusals: the lane rules leave `OP-02`'s guides as they read, and the first-wave rule fires only under a record that declares a running application.
4. **Scope floor, derived.** Each Area cell's tracked paths are in its card's Scope and agent line, judged both at the planning base and after wave 1 tracks `tools/critical_paths.py`, `references/critical-paths.md` and `tests/test_critical_paths.py`. Of the tracked `tests/*.py` that name a scoped file, those that bind a value to it are in the card's Scope: `tests/test_project_context_contract.py` (learn-project's budget), `tests/test_runtime_execution_contract.py` (the field count), `tests/test_lightweight_contract.py` (the citation exemptions) and `tests/test_lifecycle_path_census.py` (the sink census). The rest are readers named in each Definition of Done.
5. **Gate reader.** IMPL-1 and IMPL-5 scope `tests/test_lightweight_contract.py`; IMPL-2 scopes `tests/test_falsifiable_card_contract.py` and `tests/test_runtime_execution_contract.py`; IMPL-3 and IMPL-4 scope `tests/test_falsifiable_card_contract.py`. Each declares them in `**Gate reader:**`. IMPL-6 and IMPL-7 scope no whole `markdown-*` reader.
6. **Test-module placement.** `tests/test_critical_paths.py` builds no Git fixture, so the layout census never counts it. The builder tests extend `tests/test_context_packet.py` and `tests/test_wave_driver.py`, and the preflight tests extend `tests/test_report_preflight.py`: all three are lane modules already placed, so new tests there run in both layouts and the writer runs its new classes in both.
7. **Whole-tree readers, named.** Each Definition of Done names the reader classes that read its files, derived by `plan/readers_of.py`, and the corpus sweeps whose live carriers hold them: every changed `SKILL.md` or reference reaches `tests.test_lightweight_contract`'s active-instruction sweeps, and every changed test module reaches `LifecycleFixtureRoleTests`. New tests compare exact values with `assertEqual`, and a text-presence assertion on a `SKILL.md` declares `PROSE_CONTRACT_SUBJECT`.
8. **The `SKILL.md` lines.** Each names its trigger and its reader and cites no `references/` file. A line naming a toolkit command carries `<resolved-toolkit>/`. `start-impl/SKILL.md` gains nothing.

Source assumptions carried into the cards:
- `A-01`: the consumer's counts motivate `OP-03`'s severity only; nothing here re-measures them.
- `A-02`: a verifier observes a CI job's run through the CI system's command line or API, or a named manual observation (IMPL-3, IMPL-6).
- `A-03`: production usage reaches a session only through an operator-run query, and unknown counts as active (IMPL-5).
- `A-04`: the stand-ins are evidence only; the implementation answers the readings' interfaces.
- `A-05`: the probe's sample lines (44–185 B) stand for the real lines; each card re-measures its own.
- `A-06`: a planner, verifier or outcome owner that skips its block still meets the refusal, because the staged readers and the preflight fail closed.

## Open at planning

- **IMPL-1's decision.** The coordinator answers both questions before wave 1 is prepared, in a decision register. The answers bind IMPL-1's Definition-of-Done bullets on `review-cycle/SKILL.md` and learn-project's budget, and reach Agent 1 through `prepare --decisions`.
- **The executor act's invocation.** `X-10` binds `claude-code:04987605-2793-42c9-8947-388e1b544925`, and this planning run's environment carries that session id. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act, or runs those agents natively at their tier.
- **The round bound.** 20, `G-428-Q16`; the parent plan's `**Budget decision:**` carries it.
- **A context re-record is owed, and four tests are red until it lands.** From wave 2's integration on, the three delivery lines move `delivery.measured_max_bytes`, the delivery receipt, `mandated_delivery_round.mandatory_path_bytes` and `distinct_bytes` (item 8). The four `ContextCostTests` named there fail until the final close's `context` step re-records and commits them, followed by the second pass the `CLAUDE.md` gotcha names if the first one moves its own provenance. That step's `apply` also rewrites `CLAUDE.md`'s delivery figure, so `CLAUDE.md`'s readers run after it: `tests.test_project_context_contract` and `tests.test_version_consistency`. Writers never run `python3 tools/context_budget_rerecord.py apply`, and a writer's red `ContextCostTests` from these four tests is no card failure.
- **The staged readers are prospective.** They are `STAGED_ARTIFACT_SCOPE` and read only the staged subject. This repository's own record declares no running application, so its own later guides owe no line. A consumer with no record owes the line on every card of its next guide.
- **New `CR-`, `LCR-` and `IV-` rows carry `Class:` and `First found by:`.** That binds this cycle's verification report (its `IV-` rows) and any review written afterwards.
- **Integrator rows for `tests.test_lightweight_contract`** use the bare command form the reader admits, `python3 -m unittest tests.test_lightweight_contract`.
- **A toolkit defect a card exposes** stops that card `blocked`, naming it. A card does not repair code outside its own Scope, and never changes another card's file.
- **The P1 targeted gate.** A P1 commit that stages a non-`.py` path outside `docs/` runs every test module: a `SKILL.md`, `references/*.md`, `CLAUDE.md` or `tests/fixtures/`. Writers never commit, so this binds only the integration owner.
- **Delegated sandboxes.** A Codex `workspace-write` sandbox may refuse `ps`, a Git fixture outside the worktree, or a real subprocess. A check the sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure, and the final close runs it. The verifier re-runs every negative control in its own scratch clone regardless.
- **Host load.** One heavy lane module per agent: Agent 3 runs only its new `tests.test_wave_driver` class, by name, in each layout, never the module whole.
- **A gate under load.** At the baseline the slowest modules on this host were `tests.test_wave_driver_2` (215.6 s) and `tests.test_terminal_owner_3` (153.4 s) at `jobs` 18. A timeout or error under load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- **The release step.** `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change once, after every card is verified and `CLAUDE.md`'s readers run (`G-162`, `G-175`). No card adds a skill, so `./install.sh` links nothing new.
- **Evidence retention.** Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. Its `g423/` folder holds this guide's planning evidence, the stand-ins and the controls the verifier may re-run.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 60 refs `finding_guard.py open` lists at the planning base;
- the specification's P1 (a Jira writer through a host connector), P2 (the CI job's PR comment) and P3 (a suite-wide stand-in lens), unanswered and not promoted;
- guardian-mode PRs against this toolkit, `kickstart`, and any decoupling or slimming of the delivery skills (`G-428-Q11`, `Q13`);
- any consumer repository: nothing here reads one, and every repository a test builds is synthetic, under a temporary directory it deletes;
- any committed report: every reader is prospective.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-01` | `/learn-project` and its `--critical-paths` mode run `python3 <resolved-toolkit>/tools/critical_paths.py skeleton --root .`, fill `docs/plumbrule/critical-paths.md`, and report nothing until `check` (`record_errors`) exits 0. IMPL-1, Agent 1 | `OP-01`'s reading; lead L1 | Orchestrator integration owner |
| `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-02` | A guide staged through `tools/lifecycle_gate_dispatch.py` reaches `markdown-falsifiability-reader`, whose staged class calls `critical_paths.card_errors` with the target's record. IMPL-2, Agent 2 | `OP-02`'s reading | Orchestrator integration owner |
| `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-03` | `round_close.py preflight --role verification` (`report_preflight.draft_errors`) and the staged verification class call `verification_errors`. IMPL-3, Agent 2 | `OP-03`'s reading | Orchestrator integration owner |
| `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-04` | `round_close.py preflight --role outcome` and the staged outcome class call `outcome_errors`. IMPL-4, Agent 2 | `OP-04`'s reading | Orchestrator integration owner |
| `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05` | pr-export runs `python3 <resolved-toolkit>/tools/pr_export.py summary`, fills the skeleton, renders the body only when `summary_refusals` returns nothing, and prints `gh pr create … --body-file`. IMPL-5, Agent 3 | `OP-05`'s reading | Orchestrator integration owner |
| `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-06` | The same staged guide class calls `card_errors`, whose lane rules read the lane card and the record. IMPL-6, Agent 2 | `OP-06`'s reading | Orchestrator integration owner |
| `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-07` | The planner's `context_packet.py build` (`build_or_refuse` → `build_packet`), `wave_driver.py prepare` (`render_brief`) and every protected verifier and outcome prompt (`protected_payload`) call `context_block`. IMPL-7, Agent 3 | `OP-07`'s reading; lead L7; `plan/leads/mandatory.cmd` | Orchestrator integration owner |

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A repository's critical-path record, generated by a tool and refused until complete | IMPL-1 | `tools/critical_paths.py`, `docs/plumbrule/critical-paths.md` | learn-project; IMPL-2, IMPL-5, IMPL-6, IMPL-7 |
| A reference no `SKILL.md` cites, whose sections tools print or include, exempted from the citation sweep by a reason a pin checks | IMPL-1, IMPL-5, IMPL-7 | `references/critical-paths.md`, `references/change-summary.md` | every later rule of this kind |
| A per-card field read by a staged reader with the target's own record | IMPL-2 | `tools/critical_paths.py`, `tests/test_falsifiable_card_contract.py` | IMPL-3, IMPL-4, IMPL-5, IMPL-6 |
| A role block a code-owned builder includes when its trigger holds | IMPL-7 | `tools/critical_paths.py` `context_block` | `build_packet`, `render_brief`, `protected_payload` |
| Generation over procedure: a skeleton to fill, refused until filled | IMPL-1, IMPL-5 | `critical_paths.py skeleton`, `pr_export.py summary` | learn-project, pr-export |

**Note:** IMPL-1 creates the module and the reference in wave 1, before wave 2 extends them, and IMPL-7 wires the blocks in wave 3 after every section exists.

## Cards

### IMPL-1: the critical-path module and the repository record — `tools/critical_paths.py` with its shared text readers, `record_paths`, `record_errors`, `record_skeleton` and the `check` and `skeleton` CLIs; `references/critical-paths.md` `## Repository record`; learn-project's one line and `--critical-paths` mode; this repository's own `none` record; `tests/test_critical_paths.py`; the step-table claim and learn-project's budget per this card's decision

**Source:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — the critical-path module and the repository record
**Wave:** 1
**Reasoning tier:** high
**Decision needed:** Two questions, both measured in `## Planning base and evidence` (items 1 and 3), answered before wave 1 is prepared. **(1) How does `review-cycle/SKILL.md`'s step table claim `tools/critical_paths.py`?** `tests.test_continuous_mode_contract.StepOwnershipTests` requires a step row for every shipped `tools/*.py`, and a tracked `tools/critical_paths.py` reddens `test_every_shipped_tool_is_claimed_by_a_step` and `test_every_step_names_a_tool_an_operator_act_or_its_open_finding`; the source said `review-cycle/SKILL.md` does not change. **A (recommended):** append `; `tools/critical_paths.py`` to the `worker packets` row and change no other byte: +27 B, 47,764 → 47,791 B, under the 48,000 B target. Measured: both classes and `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests` pass (22 tests), `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` for it, and the `CLAUDE.md` context one-liner prints `(39444, 'delivery')` (from `(39471, 'delivery')`). No word of a delivery skill is reworded, which is what `G-428-Q13` asks. Cost: 27 B of the file's 236 B target headroom. **B:** the claim byte-neutrally, as `G-419-Q1` and `G-422-Q2` answered for two earlier modules: the same claim plus an equal trim of other `review-cycle/SKILL.md` prose. Cost: it rewords unrelated instruction text of a delivery skill, the slimming Mateusz deferred (E-23). **C:** exempt the module in the test, or house the readers outside `tools/`. Refused: the first weakens a test (`G-419` refused it), and all seven readings import `tools.critical_paths`. **(2) How does learn-project's line meet its invocation budget?** `tests.test_project_context_contract.LearnProjectFanoutContractTests.test_frontmatter_description_and_memory_budget_are_unchanged` holds `LEARN_PROJECT_INVOCATION_BUDGET = 68_000`; the planning base reads 67,906 B (94 B of headroom), and with the prefixed stand-in line (199 B) learn-project reads 68,105 B, which fails it. The source measured the growth (E-20) but not this budget. **A (recommended):** keep the line the source asks for (the trigger, the skeleton command with `<resolved-toolkit>/`, and `record_errors`) and re-record the constant under the published `headroom_rule` from the measurement at this card's result commit, × 1.10 rounded up to the next 1,000 B (68,105 B gives 75,000 B), with the measurement, the commit and this decision's register row in its derivation comment: the route the assertion's own message names. Cost: learn-project's budget rises by about 7,000 B; learn-project is in no context family, and nothing leaves its mandatory path. **B:** a line of at most 93 B naming only the trigger and `record_errors`, with `check`'s refusal naming the skeleton command. Cost: it drops the skeleton command the source's line names. **C:** make one of learn-project's mandatory references conditional. Refused: that is the conditional citation agents skip (E-21), and the constant's own derivation rejected it as "a lie about the invocation".
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 6323 tests in 512.6s across 156 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f1962aa2ebc51facfe46e0dfa6206ed117532460` on this host by the 16.12.60 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_lightweight_contract` 12.9 s (130 tests), `tests.test_project_context_contract` 0.5 s (23 tests), `tests.test_continuous_mode_contract` 0.7 s (56 tests), `tests.test_lifecycle_path_census` 1.3 s (8 tests), `tests.test_lifecycle_gate_dispatch` 54.8 s (125 tests), `tests.test_source_field_census` 15.4 s (24 tests), `tests.test_finding_prefix_census` 2.2 s (1 tests), `tests.test_artifact_layout` 11.3 s (20 tests), `tests.test_artifact_roots` 1.2 s (3 tests), `tests.test_pr_export` 7.7 s (20 tests), `tests.test_concurrent_test_run` 2.4 s (62 tests), `tests.test_version_consistency` 0.4 s (32 tests), `tests.test_critical_paths` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Nothing records which business paths a repository has, how its application starts, or whether a running-app lane exists (E-05). learn-project reads CI files (Phase 1f) and verifies commands (Phase 1i) and writes none of it; the `CLAUDE.md` template's `### Critical Paths` means code coupling, and the repository inventory is one-time. The consumer's regressions landed on invoice, voucher and accounting-export paths that no record named (E-03). `G-428-Q1` places the record at `docs/plumbrule/critical-paths.md`: a repository description, not lifecycle state, refreshed by re-running the mode; the dispatcher classifies that path as `documentation` and the guard does not count it (item 11).

This card creates the shared mechanism every later card extends, which is why it is `high`. The module `tools/critical_paths.py` holds the text readers: IMPL-2, IMPL-3, IMPL-4 and IMPL-6 add readers to it, IMPL-7 adds `context_block`, and IMPL-5's summary reads the record and the cards through it. The reference `references/critical-paths.md` is the single source of the rule text the tools print; later cards add one section each. No existing module can carry it: `tools/report_preflight.py` is the lifecycle-report preflight, whose readers bind report roles; `tools/pr_export.py` owns the export; and `G-428-Q4` and all seven readings name `tools/critical_paths.py`.

The toolkit's own readers put five obligations on a new module, a new reference and a learn-project line, each measured on the stand-ins: the step claim and the budget (this card's decision), the `<resolved-toolkit>/` prefix, the citation exemption and the sink-census classification (`## Planning base and evidence`, items 1 to 4 and 6). No `SKILL.md` cites the reference, so the code carries its text: the `skeleton` CLI prints the `## Repository record` rules beside the skeleton, which is code-owned inclusion for learn-project (`G-428-Q15`). The `CLAUDE.md` known-issue line is a learn-project output the source requires, so `check` refuses its absence; that is the fail-closed reader Mateusz asks of every produced artifact.

#### Reading at guide time

`docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-01` — Read how: `python3 -c "import sys,tempfile,shutil,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return f(*a)\n except Exception:\n  return None');M=__import__('tools.critical_paths',fromlist=['x']) if u.find_spec('tools.critical_paths') else None;R=getattr(M,'record_errors',None);K=getattr(M,'record_skeleton',None);B=chr(124);D=chr(8212);row=lambda *c:B+B.join(c)+B;H='**Running application:** ';L='**Running-app lane:** ';I='**CI:** '+'none '+D+' no CI configuration found\n';T='## Critical business paths\n'+row('Path','Entry points','Callers','Flow')+'\n'+row('---','---','---','---')+'\n'+row('invoice','/invoice?id={id}','app/invoice.py:12 (template)','money')+'\n';G=H+'docker compose up app db\n'+L+'absent\n'+I+'\n'+T;N=H+'none '+D+' a library with no runnable application\n'+L+'not applicable\n'+I;W=Path(tempfile.mkdtemp());(W/'.gitlab-ci.yml').write_text('x',encoding='utf-8');Y=C(K,W) if K else None;shutil.rmtree(W);ok=lambda r:r==[];bad=lambda r:isinstance(r,list) and len(r)>0;S=Path('learn-project/SKILL.md').read_text(encoding='utf-8');[print(p) for p,c in (('learn-project/SKILL.md','record_errors' not in S),('references/critical-paths.md',not Path('references/critical-paths.md').is_file()),('tools/critical_paths.py',not (R and ok(C(R,G)) and ok(C(R,N)) and bad(C(R,G.replace(I,''))) and bad(C(R,G.replace(T,''))) and isinstance(Y,str) and '.gitlab-ci.yml' in Y and bad(C(R,Y))))) if c]"` — from the toolkit root. The reader is called on four synthetic records and on the skeleton rendered for a temporary directory holding `.gitlab-ci.yml`. Proxy: a substring test of `learn-project/SKILL.md` stands in for "the skill names its reader"; negative control: a stand-in `learn-project/SKILL.md` line that points to `references/critical-paths.md` and names no reader → still prints `learn-project/SKILL.md` (E-14); unreached: {`references/critical-paths.md`, `tools/critical_paths.py`}. A stand-in core reader returning `[]` → prints `tools/critical_paths.py`; a `record_skeleton` that does not name the detected CI file → prints `tools/critical_paths.py` (E-14). Positive control: the probe stand-ins → no output (E-14)

Value at emission: 3 instances: `learn-project/SKILL.md`, `references/critical-paths.md`, `tools/critical_paths.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `708fe8f9`, it prints the same three lines. This lead reads the real CLIs on this repository's own record, which the cell does not:

`tools/critical_paths.py` — From the repository root run `python3 -c "import subprocess,sys;r=subprocess.run([sys.executable,'tools/critical_paths.py','check','--root','.','--record','docs/plumbrule/critical-paths.md'],capture_output=True,text=True);s=subprocess.run([sys.executable,'tools/critical_paths.py','skeleton','--root','.'],capture_output=True,text=True);print({'check_exit':r.returncode,'check_stderr_lines':len(r.stderr.splitlines()),'skeleton_exit':s.returncode,'skeleton_names_ci_file':'.github/workflows/tests.yml' in s.stdout})"`. It runs `check` on this repository's record and `skeleton` on this repository, each as a real subprocess, and prints four keys: `check_exit`, `check_stderr_lines` (the refusal lines `check` printed), `skeleton_exit`, and `skeleton_names_ci_file` (whether the skeleton names `.github/workflows/tests.yml`, a membership test of that exact path in the skeleton's stdout). At the planning base it prints `{'check_exit': 2, 'check_stderr_lines': 1, 'skeleton_exit': 2, 'skeleton_names_ci_file': False}`: the script does not exist. On `pstand` it prints `{'check_exit': 0, 'check_stderr_lines': 0, 'skeleton_exit': 0, 'skeleton_names_ci_file': True}`. The first three keys are exact readings of exit statuses and a line count.

#### What to do

1. Create `tools/critical_paths.py` with the module-level `if __package__ in {None, ""}:` path block its siblings use, and:
   - **The text readers every later card reuses:** a labelled field's values, a heading's section (ending at the next heading of the same or a higher level), a pipe table's rows under a heading keyed by its header cells, and a guide's card blocks by `### IMPL-n:` heading. Read reader-visible lines through `report_preflight._visible`, so a fenced, quoted, commented or struck example is never read; import it inside the functions that need it, never at module level.
   - **`record_paths(text)`:** the parsed `## Critical business paths` rows: `Path`, `Entry points`, `Callers`, `Flow`. Each entry point carries its kind. An entry point is clickable (a route or URL with placeholder parameters, or a menu path) unless it ends with one of the marks `(cron)`, `(cli)`, `(callback)` or `(partner)`; those four are non-clickable, and IMPL-5's summary gives them STAGING and VAULT slots.
   - **`record_errors(text) -> list[str]`,** one error per defect. It refuses: every `{{FILL:` marker left; a missing or doubled `**Running application:**`, `**Running-app lane:**` or `**CI:**`; a `none` application without a reason (`none — {reason}`); a running application with no path row; a row with an empty cell; a caller without `path:line`; a flow outside `money`, `document`, `booking`, `access` and `other`; an entry-point mark outside the four. Value grammars: the lane is ``ci: `{file}` job `{job}` — entry `{command}` ``, ``local only: `{command}` — {why not in CI}``, `absent`, or `not applicable`, and `not applicable` exactly when no application runs; the CI value is ``{system}: `{file}` `` or `none — {what was searched}`.
   - **`record_skeleton(root) -> str`:** the three fields and an empty path table, every value a `{{FILL: …}}` marker that states its grammar. The CI field names every CI file it finds under `root`: at least `.github/workflows/*.yml`, `.github/workflows/*.yaml`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml`, `Jenkinsfile`, `.circleci/config.yml` and `azure-pipelines.yml`. When none exists, its marker names the patterns searched.
   - **The CLIs.** `skeleton --root <repository>` prints the skeleton, then the `## Repository record` section copied from `references/critical-paths.md`. `check --root <repository> --record <path>` exits 0 only when `record_errors` returns `[]`, printing each refusal on its own stderr line and exiting 1 otherwise. It also refuses a complete record whose application runs while its lane is not `ci:` when the root's `CLAUDE.md` has no line under `## Known Issues & Tech Debt` naming `docs/plumbrule/critical-paths.md` with impact high.
   - The readers stay pure text: no Git call, and no lifecycle path owner import in this card.
2. Create `references/critical-paths.md`: a title; a preamble saying its sections are copied by the tools (the `skeleton` CLI prints `## Repository record`, and `context_block` includes the role sections IMPL-2 to IMPL-7 add), that no `SKILL.md` cites it, and that a rule changes here, never in a skill; and `## Repository record`. That section states the three fields and their grammars, the path table and its columns, the entry-point kind marks, callers with `path:line` evidence (templates and scripts, PDF self-fetches, e-mailed links, crons, partner calls), the team's own path names, `none — {reason}` for a repository with no runnable application, the `CLAUDE.md` known-issue line, that the record is a description refreshed by re-running the mode, and that learn-project reports nothing until `check` exits 0. It is stack-neutral: PHP, Docker and Bitbucket appear only as an example. Write each section so a tool can print it alone. Leave the later sections to their cards.
3. Add one line to `learn-project/SKILL.md`, beside Phase 0's `--inventory` line. It names the trigger (every run, and `--critical-paths` to run this step only), the command `python3 <resolved-toolkit>/tools/critical_paths.py skeleton --root .`, the record `docs/plumbrule/critical-paths.md`, and `record_errors` through `check`. It cites no `references/` file. The frontmatter description stays byte-identical (`ORIGINAL_DESCRIPTION`).
4. Meet the two decisions. Under answer A to (1), append `; `tools/critical_paths.py`` to the `worker packets` row of `review-cycle/SKILL.md`'s step table and change no other byte. Under answer A to (2), re-record `LEARN_PROJECT_INVOCATION_BUDGET` in `tests/test_project_context_contract.py` from this card's measured `invocation_bytes("learn-project")`, with its derivation comment extended by the measurement, the commit and the register row. Under any other answer, follow it and record the deviation.
5. Add `REFERENCE_CITATION_EXEMPTIONS["critical-paths.md"]` to `tests/test_lightweight_contract.py`, its reason naming `tools/critical_paths.py` as the code that prints and includes the file's sections and `G-428-Q15` as the rule that no `SKILL.md` cites it.
6. Classify the CLI's record read in `tests/test_lifecycle_path_census.py`'s `NOT_LIFECYCLE`, keyed by its `tools/critical_paths.py:<function>` site, with the reason that the record is a repository description outside every lifecycle role (the dispatcher classifies it `documentation`).
7. Create `docs/plumbrule/critical-paths.md`, this repository's own record. Render it with `skeleton` and fill it: `**Running application:** none — {reason}` (a toolkit of skills, references and Python tools with no runnable application), `**Running-app lane:** not applicable`, and a `**CI:**` value naming the detected `.github/workflows/tests.yml` in the grammar. A prose note may say that GitHub Actions billing is unpaid, so no run of that workflow executes and the published local block is the release gate (`CLAUDE.md` `## Quality gates`). `check` exits 0 on it.
8. Create `tests/test_critical_paths.py`: a case per refusal, the skeleton cases, the `check` CLAUDE.md case, and both CLIs run as real subprocesses with the repository root filtered out of `PYTHONPATH`, as `CLAUDE.md` asks of a CLI's own regression test. It builds no Git repository: plain temporary directories only, so the layout census never counts it.

Reuse:
- `report_preflight._visible` for reader-visible lines; `grep -n "^def _visible" tools/report_preflight.py` → hit.
- the `--inventory` mode line in `learn-project/SKILL.md` Phase 0, the shape of the new mode's line.
- the source author's evidence-only stand-ins `…/g423/readings/standin_critical_paths.py` (`record_errors`, `record_skeleton`) and the planner's `pstand` CLI.
- the CLI's regression shape: a real subprocess with the repository root outside `PYTHONPATH` (`CLAUDE.md`'s `tools/*.py` CLI bullet).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `learn-project/SKILL.md`, `review-cycle/SKILL.md`, `tests/test_project_context_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_lifecycle_path_census.py`
- New files: `tools/critical_paths.py`, `references/critical-paths.md`, `tests/test_critical_paths.py`, `docs/plumbrule/critical-paths.md`
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints nothing at the round's result commit, where the planning base prints its three lines.
- [ ] Lead L1 prints `{'check_exit': 0, 'check_stderr_lines': 0, 'skeleton_exit': 0, 'skeleton_names_ci_file': True}` at this card's result commit. The planning base prints the value under `#### Reading at guide time`.
- [ ] Each refusal of `record_errors` has a test that fails when that refusal is removed: a `{{FILL:` marker; each of the three fields missing, and doubled; `none` without a reason; a running application with no path row; an empty cell; a caller without `path:line`; a lane, CI or flow value outside its grammar; `not applicable` beside a running application; any other lane beside a `none` application; an unknown entry-point mark.
- [ ] `record_skeleton` names each CI file it detects (one test per pattern, and two files named together), renders a CI marker naming the searched patterns when none exists, and `record_errors` refuses every skeleton it renders.
- [ ] `check` exits 1 on a complete record whose application runs and whose lane is not `ci:` while the root's `CLAUDE.md` has no Known Issues line naming the record with impact high, and exits 0 once the line exists. Both CLIs run as real subprocesses with the repository root filtered out of `PYTHONPATH`.
- [ ] The decision is met. Under A to (1), `git diff` over `review-cycle/SKILL.md` shows one changed line, the `worker packets` row, and `tests.test_continuous_mode_contract.StepOwnershipTests` passes. Under A to (2), `tests.test_project_context_contract.LearnProjectFanoutContractTests` passes with the re-recorded constant, `ORIGINAL_DESCRIPTION` unchanged. Under any answer both classes pass.
- [ ] `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests` passes: every command the changed `SKILL.md` and reference name carries `<resolved-toolkit>/`.
- [ ] `tests.test_lightweight_contract.LightweightContractTests` passes with the `critical-paths.md` exemption, and no `SKILL.md` contains `references/critical-paths.md`.
- [ ] `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`, `tests.test_source_field_census` and `tests.test_finding_prefix_census` pass.
- [ ] `tests.artifact_layout.unplaced_modules(Path('.'))` returns `[]`, and `tests.test_artifact_layout` passes.
- [ ] The readers of `learn-project/SKILL.md` pass at the round's result commit: `tests.test_artifact_roots`: `ArtifactRootWriterContractTests`; `tests.test_pr_export`: `PrExportSkillAndToolTextTests`; `tests.test_project_context_contract`: `DiscoveryRecordContractTests`, `LearnProjectFanoutContractTests`, `LearnProjectProcedureTests`, `ClaudeMdTemplateContractTests`; `tests.test_skill_behaviour`: `RuntimeActionConsumerTests`.
- [ ] The readers of `review-cycle/SKILL.md` pass at the round's result commit: `tests.test_continuous_mode_contract`: `OperatorGateCompositionTests`, `SkillPointerTests`, `StepOwnershipTests`, `ProgressStatusDisplayTests`; `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests`, `IndependentMeasurementRoutingTests`, `MechanicalTerminalAttestationTests`; `tests.test_review_cycle_change_brief_contract` whole; `tests.test_skill_behaviour`: `ReviewCycleSeverityMappingCitationTests`, `PhaseOrderingInstructionsTests`, `TerminalBlockOperatorRoutingTests`.
- [ ] The readers of a new tool pass at the round's result commit: `tests.test_protected_runtime_record`: `ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`; `tests.test_finding_guard`: `AttemptedCardSubsetHistoryTests`; `tests.test_lightweight_contract`: `LightweightContractTests.test_coverage_floor_inventory_is_derived_not_published`.
- [ ] The readers of a new test module pass at the round's result commit: `tests.test_concurrent_test_run`: `DiscoveryTests`, `TimingLogTests`; `tests.test_gate_reader_scope_contract`: `MisdeclaredCorpusSweepTests`; `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`, `TargetedGateModuleSelectionTests`; `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests`, `ReportStagingBulletTests`, `ProseAssertionSubjectTests`; `tests.test_falsifiable_card_contract`: `LifecycleGlobSelectorSweepTests`; `tests.test_probe_runner`: `NodeTestInventoryTests`, `InProcessCommandLineTests`; `tests.test_version_consistency`: `VersionConsistencyTests`. `tools.gate_depth.members_for_depth('full', root)` includes `tests.test_critical_paths`, and no card commit changes `tools/gate_depth.py`.
- [ ] The corpus sweeps whose live carriers hold this card's files pass: `tests.test_lightweight_contract`: `LightweightContractTests`, `DocumentedReportTemplateTests`, `RepeatableArtifactTests`, `ObservableProhibitionContractTests`, `HandoffTemplateContractTests`, `LifecycleFixtureRoleTests`.
- [ ] At this card's result commit `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` (measured with wave 1's changes), the `CLAUDE.md` context one-liner prints `[]` for `learn-project/SKILL.md` and `references/critical-paths.md`, and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] The new tests compare exact values with `assertEqual`; a text-presence assertion on a `SKILL.md` declares `PROSE_CONTRACT_SUBJECT`; `ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean` passes.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A record whose only `**CI:**` line sits inside a fenced example is refused as missing that field.
- `app/invoice.py:12 (template), cron/x.php:3 (cron)` in `Callers` passes; `app/invoice.py (template)` is refused.
- A `{{FILL:` marker inside a table cell is refused like one in a field.
- `php cron/export.php (cron)` is a non-clickable entry point; `/invoice?id={id}` is clickable; `/x (batch)` is refused as an unknown mark.
- `skeleton` on a directory holding `.github/workflows/a.yml` and `.github/workflows/b.yaml` names both.
- `check` never asks a `none` record for the `CLAUDE.md` line.
- Not testable inside this card, and why: whether a filled record names a repository's real paths and callers is learn-project's judgment; `check` checks shape, not truth.

#### Test scenarios
- **Unit:** `record_errors` returns `[]` on the reading's application record and its `none` record, and with `**CI:**` removed returns one error naming `**CI:**`.
- **Unit:** `record_skeleton` on a temporary directory holding `.gitlab-ci.yml` returns text containing `.gitlab-ci.yml` and `{{FILL:`, and `record_errors` of that text is not empty.
- **Integration:** `python3 tools/critical_paths.py check --root <tmp> --record docs/plumbrule/critical-paths.md`, run as a subprocess without the repository root on `PYTHONPATH`, exits 0 on a `none` record and 1 on a rendered skeleton, printing one stderr line per refusal.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7

### IMPL-2: the per-card critical-business-path line — `card_fields` and `card_errors` with the field grammar, the risk rule, the narrowing rule and the running-app proof; `## Card field` and `## Writer duties`; impl-guide's 44 B template line; the staged guide test with the target's record; the two field-count pins

**Source:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — the delivery readers
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`, `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 6323 tests in 512.6s across 156 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f1962aa2ebc51facfe46e0dfa6206ed117532460` on this host by the 16.12.60 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_falsifiable_card_contract` 4.8 s (232 tests), `tests.test_runtime_execution_contract` 7.4 s (317 tests), `tests.test_gate_reader_scope_contract` 2.4 s (23 tests), `tests.test_skill_behaviour` 10.1 s (293 tests), `tests.test_critical_paths` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

A card records its sources, scope and DoD, but not which business path its change reaches, who calls it, how risky it is, or whether it narrows behaviour (E-06). Step 3's production-call trace leaves no per-card record, so a verifier, an outcome reviewer and a PR reader have nothing to check. Two consumer cards narrowed legitimate behaviour (IMPL-137, IMPL-147), each settled by editing the earlier test that called the old behaviour legitimate (E-03). `G-428-Q2` sets the line, when it is owed and the risk rule; `G-428-Q3` the running-app proof.

The planner gets the rule through its packet (IMPL-7), and whatever the planner read, the staged guide test refuses a guide whose cards miss the line (A-06): the staged class runs `card_errors` with the target's own record. The template line is 44 B, so `impl-guide/SKILL.md` reads 47,997 B and no existing text moves (E-12, `G-428-Q9`). The two field-count pins hold 10 and the line makes 11 (item 5). The writer's duties come from this card's rule, so this card writes `## Writer duties`, and IMPL-7 includes it in each writer's brief.

#### Reading at guide time

`docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-02` — Read how: `python3 -c "import sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return f(*a)\n except Exception:\n  return None');M=__import__('tools.critical_paths',fromlist=['x']) if u.find_spec('tools.critical_paths') else None;K=getattr(M,'card_errors',None);Q=chr(96);D=chr(8212);F='**Critical business path:** invoice; class: C '+D+' adds a parameter a legitimate form omits; risk: high; callers: app/export.py:88 (form), unknown: partner scripts; narrowing: yes '+D+' an export without the parameter is refused';E='**Decision needed:** Is refusing an export without the parameter intended?\n';G='## Cards\n\n### IMPL-1: Refuse an export without its parameter\n\n**Source:** '+Q+'docs/audits/x.md#OP-01'+Q+'\n'+F+'\n'+E+'\n#### Definition of Done\n- [ ] exercised in the running app: lane case S15\n';RN='**Running application:** none '+D+' a library with no runnable application\n**Running-app lane:** not applicable\n**CI:** none '+D+' no CI configuration found\n';ok=lambda r:r==[];bad=lambda r:isinstance(r,list) and len(r)>0;S=Path('impl-guide/SKILL.md').read_text(encoding='utf-8');[print(p) for p,c in (('impl-guide/SKILL.md','card_errors' not in S or not any(l.startswith('**Critical business path:**') for l in S.splitlines())),('tools/critical_paths.py',not (K and ok(C(K,G)) and ok(C(K,G.replace(F,'**Critical business path:** none '+D+' changes test fixtures only'))) and ok(C(K,G.replace(F+'\n',''),RN)) and bad(C(K,G.replace(F+'\n',''))) and bad(C(K,G.replace(E,''))) and bad(C(K,G.replace('risk: high','risk: low')))))) if c]"` — from the toolkit root. `card_errors` is called on six synthetic guides. Proxy: a substring test and a line-start test of `impl-guide/SKILL.md` stand in for "the card template carries the line and names its reader"; negative control: a stand-in `impl-guide/SKILL.md` whose field line names no reader → still prints `impl-guide/SKILL.md` (E-14); unreached: {`tools/critical_paths.py`}. A stand-in `card_errors` that does not require `**Decision needed:**` on a narrowing card → prints `tools/critical_paths.py` (E-14). Positive control: the probe stand-ins → no output (E-14)

Value at emission: 2 instances: `impl-guide/SKILL.md`, `tools/critical_paths.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `708fe8f9`, it prints the same two lines, and after wave 1 it still prints both, because `card_errors` is absent. This card moves both.

#### What to do

1. Extend `tools/critical_paths.py`:
   - **`card_fields(guide)`:** per card, the parsed `**Critical business path:**` line: path names (the team's names from the record), class with its reason, risk, callers found (with `path:line` and kind) and the `unknown:` part, and narrowing (`yes — {what}` or `no`), or `none` with its reason. It also records whether the card carries a DoD bullet `exercised in the running app: {lane case or named manual check}` or a `**Not E2E-verified:** {why}` line. IMPL-3, IMPL-4, IMPL-5 and IMPL-7 read the cards through it.
   - **`card_errors(guide, record=None) -> list[str]`,** one error per defect, naming the card:
     - a missing line on a card when the record is absent or declares a running application; a doubled line; a line outside the grammar;
     - a class outside `A`, `B` and `C`, or without its reason; a risk outside `high`, `medium` and `low`; class C below `high`; `low` on any class but A;
     - a narrowing (`yes — …`) that is not class C at `high`, or whose card carries no `**Decision needed:**`;
     - a path name the record's `## Critical business paths` table does not list, judged only when the record declares a running application;
     - a card naming a path with neither the DoD bullet nor a `**Not E2E-verified:**` line with a reason;
     - a `callers:` segment with neither a `path:line` caller nor an `unknown:` part.
2. Write `## Card field` in `references/critical-paths.md`. It states:
   - the line's grammar, and `none — {reason}` for a card that reaches no path;
   - that it is owed on every card unless the target's record declares no running application, and owed when there is no record;
   - class A, B or C per changed entry point, the PR taking the highest, with the reason naming a column type and its source when a cast or escape decides it (the consumer's PHP traps as examples only);
   - risk from class and flow: class C or a narrowing is `high`, a shared helper on a `money`, `document` or `booking` path is `high`, class B is `medium`, class A is `low`;
   - callers from the traced callers (routes, templates and scripts, PDF self-fetches, e-mailed links, crons, partner calls, CLI), never from the finding text, with what could not be traced named;
   - that a narrowing is class C, risk `high`, and carries `**Decision needed:**` stating the behaviour change as a product decision;
   - the running-app proof, a DoD bullet or a `**Not E2E-verified:**` line that the verification, the outcome and the PR carry forward.
3. Write `## Writer duties` in the same file: a card naming a path is exercised in the running app and its DoD bullet says `exercised in the running app: {lane case or named manual check}`, or its writer reports `**Not E2E-verified:** {why}`; a narrowing is never settled by editing the test that encoded the old behaviour as legitimate; callers are traced before a shared helper changes. Write both sections so a tool can print each alone.
4. Add exactly the source's line ``**Critical business path:** {`card_errors`}`` to `impl-guide/SKILL.md`'s card template, between `**Gate reader:**` and `**Test baseline:**`, and no other byte (47,953 → 47,997 B). If a reader refuses it, take `G-428-Q9`'s fallbacks in order, a shorter pointer and then a recorded growth under the 50,000 B cap, and move no paragraph.
5. Update `tests/test_runtime_execution_contract.py`: `ExecutionPlanTierTests.test_card_template_records_an_optional_test_baseline` and `test_baseline_reader_counts_across_the_three_role_facing_contracts` count 11 card fields, and the first also asserts that `Critical business path` occurs exactly once among them. Leave every other assertion as it is.
6. Add a staged class to `tests/test_falsifiable_card_contract.py`, `@gate_scope(STAGED_ARTIFACT_SCOPE)`. It selects staged guides as `StagedFindingClassTests.staged_artifacts` does, and runs `card_errors(guide, record)` with the record read from `artifact_target_root() / "docs/plumbrule/critical-paths.md"` when that file exists, `None` otherwise. Its self-tests, declared `WHOLE_TREE_SCOPE`, plant subjects in a temporary target through `staged_subject_paths` and `artifact_target_root`: a guide card without the line under no record is refused; the same guide under a `none` record passes; a complete narrowing card passes. IMPL-3 and IMPL-4 add their methods to this class.
7. Add the reader cases to `tests/test_critical_paths.py`.

Reuse:
- IMPL-1's text readers and `report_preflight._visible`.
- the staged selection: `StagedFindingClassTests.staged_artifacts`, `staged_subject_paths` and `tests.test_runtime_execution_contract.artifact_target_root`; `grep -n "def staged_artifacts" tests/test_falsifiable_card_contract.py` → hit.
- the source author's evidence-only `…/g423/readings/standin_critical_paths.py` (`card_errors`, `_segments`).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/critical_paths.py`, `references/critical-paths.md`, `tests/test_critical_paths.py`, `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-02`'s reading prints nothing at the round's result commit, where the planning base prints its two lines.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with `impl-guide` at 47,997 B, `git diff` over `impl-guide/SKILL.md` shows the one added line, and the `CLAUDE.md` context one-liner prints `(46975, 'delivery')` for `impl-guide/SKILL.md`. Both values are this card's own growth over the planning base's 47,953 B and `(47019, 'delivery')`.
- [ ] Each refusal of `card_errors` has a test that fails when that refusal is removed: missing, doubled and malformed lines; class and risk outside their values; class C below `high`; `low` on class B and on class C; a narrowing below class C or `high`, and one without `**Decision needed:**`; a path the record does not list; a path card without either proof; an empty `callers:`.
- [ ] The staged class's self-tests pass: a card without the line under no record is refused, the same guide under a `none` record passes, and a complete narrowing card passes.
- [ ] `ExecutionPlanTierTests.test_card_template_records_an_optional_test_baseline` and `test_baseline_reader_counts_across_the_three_role_facing_contracts` pass with 11 fields.
- [ ] `tests/test_falsifiable_card_contract.py` stays a whole-module `markdown-falsifiability-reader` and `tests/test_runtime_execution_contract.py` a whole-module `markdown-runtime-reader`: `tests.test_gate_reader_scope_contract` passes whole at the round's result commit.
- [ ] The readers of `impl-guide/SKILL.md` pass at the round's result commit: `tests.test_artifact_roots`: `ArtifactRootWriterContractTests`; `tests.test_falsifiable_card_contract`: `CardPointStatesAClaimTests`, `WallClockDoDTests`, `UnsatisfiableGateDoDTests`, `DoDBulletScopeTests`, `ControlKeyScopeTests`, `PinnedLiteralKeyTests`, `IvReachDeclaresItselfTests`; `tests.test_full_measurements_contract`: `AcceptanceSweepOwnershipTests`; `tests.test_gate_reader_scope_contract`: `PlannerTemplateTests`; `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests`; `tests.test_lightweight_contract`: `LightweightContractTests`, `DocumentedReportTemplateTests`, `RepeatableArtifactTests`; `tests.test_naming_ceiling_contract`: `NamingCeilingDocumentationTests`; `tests.test_operator_intake_research_contract`: `OperatorIntakeResearchContractTests`; `tests.test_prototype_delivery_handoff_contract`: `ImplementationPackageAdmissionContractTests`, `PrototypeCommentDumpIntakeRefusalTests`; `tests.test_report_content_contract_2`: `SubjectRecurrenceContractTests`; `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests`; `tests.test_review_cycle_phase_contract`: `PlanDryRunTests`; `tests.test_round_evidence`: `RoundEvidenceTests.test_template_integration_wave_and_record_only_files_cell`; `tests.test_runtime_execution_contract`: `RuntimeExecutionContractTests`, `ExecutionPlanTierTests`, `WaveAxisRelationTests`, `BlockedRoundRecardingContractTests`, `RequiredNewPathTests`, `SourceFindingScopeFloorTests`; `tests.test_skill_behaviour`: `OperatorFindingsEffectsObligationTests`, `SocketFixtureRuleTests`, `MinuteStampedBoundaryRuleTests`, `ReasoningTierDefaultTests`, `DoDQualifierGuidelineTests`, `StableWorkerProtocolTests`; `tests.test_tests_review_contract`: `TestsReviewLaneLensTests`.
- [ ] The corpus sweeps whose live carriers hold this card's files pass: `tests.test_lightweight_contract`: `LightweightContractTests`, `DocumentedReportTemplateTests`, `RepeatableArtifactTests`, `LifecycleFixtureRoleTests`; `tests.test_source_field_census` (this card reads no `**Source:**`).
- [ ] From this wave's integration until the final close's `context` step, the four `ContextCostTests` named in `## Open at planning` are red for the delivery growth; that is no failure of this card, and the card runs no `context_budget_rerecord.py apply`.
- [ ] The new tests compare exact values with `assertEqual`, and `ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean` passes.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- `**Critical business path:** none — changes test fixtures only` passes without a running-app proof.
- Class A at `high` passes: a shared helper on a `money` path. Class C at `medium` is refused.
- `narrowing: yes — …` on a class B card is refused, even with `**Decision needed:**`.
- A card owes no line under a `none` record, but a line it does carry is still read and refused when malformed.
- `callers: unknown: partner scripts` passes; `callers:` alone is refused.
- A `**Critical business path:**` line inside a fenced example in a card body is not that card's line.
- Not testable inside this card, and why: whether a card's class, risk and callers are true is the verifier's check against the code (IMPL-3's IVs), not this reader's.

#### Test scenarios
- **Unit:** the reading's narrowing card passes; with `**Decision needed:**` removed `card_errors` returns one error naming `IMPL-1`; with `risk: high` replaced by `risk: low` it returns the class-C error.
- **Unit:** a two-card guide whose second card lacks the line yields exactly one error naming the second card under no record, and none under a `none` record.
- **Integration:** the staged class, with a planted guide and a planted target, refuses the guide and names the card.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7

### IMPL-3: the unit-level-only verification state — `verification_errors`, `## Verification`, impl-verify's one line, verification preflight and the staged verification test

**Source:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-03`
**Severity/Priority:** critical
**Workstream:** B — the delivery readers
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 6323 tests in 512.6s across 156 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f1962aa2ebc51facfe46e0dfa6206ed117532460` on this host by the 16.12.60 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_falsifiable_card_contract` 4.8 s (232 tests), `tests.test_report_preflight` 40.8 s (72 tests), `tests.test_source_field_census` 15.4 s (24 tests), `tests.test_lifecycle_path_census` 1.3 s (8 tests), `tests.test_critical_paths` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

A verification reports `verified` and `✅ **Implementation complete**` on unit tests, and nothing in the report says the real application never ran (E-07); its per-card template prints `E2E: N/A (not required by card)`. The consumer's voucher test defined its own `error()` stub and hid a fatal on the real anonymous route, and LR-909 returned 400 on every accounting export; each passed verification on unit evidence (E-03). `G-428-Q5` adds a table and a distinct verdict and no outcome word (C-06). No code reads the verdict text (`git grep 'Implementation complete' -- 'tools/*.py' 'references/*.py' 'references/*.md'` finds nothing), so the new verdict changes no lifecycle state.

The verifier meets the rule through its payload (IMPL-7) and the readers fail closed whatever it read (A-06): verification preflight is `round_close.py preflight --role verification`, which runs `report_preflight.draft_errors`, and the staged verification method runs in `markdown-falsifiability-reader`. The preflight reads the guide from the report's own Source tuple through the Source grammar, `standalone_sources` → `round_close.source_entries`, never a backtick regex (item 7). Only a draft is judged: a report active at HEAD is history, as `draft_errors`' other prospective rules treat it.

#### Reading at guide time

`docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-03` — Read how: `python3 -c "import sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return f(*a)\n except Exception:\n  return None');M=__import__('tools.critical_paths',fromlist=['x']) if u.find_spec('tools.critical_paths') else None;V=getattr(M,'verification_errors',None);B=chr(124);Q=chr(96);D=chr(8212);row=lambda *c:B+B.join(c)+B;U='unit level only '+D+' critical path not exercised';W='**Verified at unit level only '+D+' critical path not exercised**: IMPL-1';Y='**Implementation complete**';G='## Cards\n\n### IMPL-1: Refuse an export without its parameter\n\n**Source:** '+Q+'docs/audits/x.md#OP-01'+Q+'\n**Critical business path:** invoice; class: C '+D+' adds a parameter a legitimate form omits; risk: high; callers: app/export.py:88 (form); narrowing: no\n\n### IMPL-2: Reword a log line\n\n**Source:** '+Q+'docs/audits/x.md#OP-02'+Q+'\n**Critical business path:** none '+D+' log text only\n';X=lambda s,v:'## Critical path exercise\n'+row('Card','Critical business path','Risk','Exercised by','State')+'\n'+row('---','---','---','---','---')+'\n'+row(Q+'docs/impl-guides/g.md#IMPL-1'+Q,'invoice','high','tests/test_export.py (unit)',s)+'\n\n## Recommendation\n\n'+v+'\n';ok=lambda r:r==[];bad=lambda r:isinstance(r,list) and len(r)>0;S=Path('impl-verify/SKILL.md').read_text(encoding='utf-8');[print(p) for p,c in (('impl-verify/SKILL.md','verification_errors' not in S),('tools/critical_paths.py',not (V and ok(C(V,X('running app',Y),G)) and ok(C(V,X(U,W),G)) and bad(C(V,X(U,Y),G)) and bad(C(V,'## Recommendation\n\n'+Y+'\n',G))))) if c]"` — from the toolkit root. `verification_errors` is called on four synthetic reports against one two-card guide. Proxy: a substring test of `impl-verify/SKILL.md` stands in for "the skill names its reader"; negative control: a stand-in `impl-verify/SKILL.md` that points to `references/critical-paths.md` instead of naming the reader → still prints `impl-verify/SKILL.md` (E-14); unreached: {`tools/critical_paths.py`}. A stand-in `verification_errors` that ignores the verdict → prints `tools/critical_paths.py` (E-14). Positive control: the probe stand-ins → no output (E-14)

Value at emission: 2 instances: `impl-verify/SKILL.md`, `tools/critical_paths.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `708fe8f9`, it prints the same two lines. This card moves both.

#### What to do

1. Extend `tools/critical_paths.py` with `verification_errors(report, guide) -> list[str]`. The due cards are the guide's cards whose line is not `none` (`card_fields`). When any card is due it refuses:
   - a report without the `## Critical path exercise` table;
   - a due card without a row, rows matched by the `IMPL-n` in the `Card` cell;
   - a row whose `Critical business path` or `Risk` differs from its card's own line;
   - a `State` other than `running app` and `unit level only — critical path not exercised`;
   - an empty `Exercised by`;
   - any unit-level-only row while `## Recommendation` lacks `Verified at unit level only — critical path not exercised` or carries `Implementation complete`.
2. Write `## Verification` in `references/critical-paths.md`. It names `## Critical path exercise` inside a sentence, never as a heading line, so the section reads whole. It states:
   - the table, its columns `Card`, `Critical business path`, `Risk`, `Exercised by` and `State`, and one row per card whose line is not `none`;
   - the two states; `running app` names the lane cases, or a named manual check with its command and exit;
   - the verdict `⚠️ **Verified at unit level only — critical path not exercised**: {cards}` in place of `✅ **Implementation complete**` whenever a row is unit-level only, with card outcomes keeping their DoD meaning and no outcome word added;
   - the `IV-nn` each of these emits, naming the card: a real caller the card does not list; a class or risk below what the rule gives (class A claimed for a cast on a non-integer column); a test-local stand-in for a production function the real route loads (a test's own `error()` stub); and a narrowing settled by editing the earlier test without the decision;
   - that a lane card is `verified` only on an observed CI run of its job on a PR branch, read through the CI system's command line or API or as a named manual observation (A-02).
3. Add one line to `impl-verify/SKILL.md` naming the trigger (a guide card whose `**Critical business path:**` is not `none`) and `verification_errors`. It cites no `references/` file, no other byte changes, and the file stays at or below 48,000 B.
4. Extend `tools/report_preflight.py`'s `draft_errors`: for role `verification`, with a root and a draft not active at HEAD, take the guide from the report's Source tuple (the first member through `round_close.source_entries`), read it at the root through `round_close.artifact_file`, and append `verification_errors`' errors. Import `tools.critical_paths` inside the function.
5. Add a method to IMPL-2's staged class for staged verification reports. It takes the guide through `StagedFindingClassTests.report_guide` and skips a proven `correct-source` restatement, as `test_staged_verification_reports_have_class_and_control_readings` does.
6. Add the reader cases to `tests/test_critical_paths.py`, and a preflight class to `tests/test_report_preflight.py` that drives a planted draft against a planted guide in a temporary Git repository.

Reuse:
- `card_fields` (IMPL-2) and IMPL-1's table and section readers.
- `round_close.source_entries`, `report_preflight.standalone_sources` and `round_close.artifact_file`; `grep -n "def source_entries\|def artifact_file" tools/round_close.py` → hit.
- `report_preflight._guard()._committed_history` for the prospective boundary, as `source_reports_errors` is gated.
- `tests/test_report_preflight.py`'s `repository` fixture helper for the planted Git repository.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/critical_paths.py`, `references/critical-paths.md`, `tests/test_critical_paths.py`, `impl-verify/SKILL.md`, `tools/report_preflight.py`, `tests/test_report_preflight.py`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-03`'s reading prints nothing at the round's result commit, where the planning base prints its two lines.
- [ ] Each refusal of `verification_errors` has a test that fails when that refusal is removed: the missing table, the missing row, a differing path and a differing risk, an unknown state, an empty `Exercised by`, `Implementation complete` beside a unit-level-only row, and the distinct verdict missing.
- [ ] `round_close.py preflight --role verification` refuses a planted draft carrying `Implementation complete` beside a unit-level-only row, and admits the same draft with the distinct verdict. A committed verification at HEAD whose guide has a path card is not refused. The preflight class passes in both layouts: `python3 -m unittest tests.test_report_preflight.<the new class>` once plain and once with `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`.
- [ ] The staged verification method's self-tests pass with a planted report, a planted guide and a planted target.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with `impl-verify` at or below 48,000 B; the `CLAUDE.md` context one-liner for `impl-verify/SKILL.md` prints `(h, 'delivery')` with `h` = 25,289 minus this card's line bytes, recorded with the file size in the implementation report; `git diff` over `impl-verify/SKILL.md` shows one added line.
- [ ] `tests.test_source_field_census` and `tests.test_lifecycle_path_census.LifecycleSinkCensusTests` pass: the guide is read through the Source grammar and a classified or typed read.
- [ ] The readers of `impl-verify/SKILL.md` pass at the round's result commit: `tests.test_artifact_roots`: `ArtifactRootWriterContractTests`; `tests.test_falsifiable_card_contract`: `IvReachDeclaresItselfTests`, `FindingClassTemplateTests`, `FindingClassDocumentationTests`; `tests.test_finding_guard`: `FindingGuardTests.test_both_delivery_skills_carry_the_same_literal_pipe_rule`; `tests.test_full_measurements_contract`: `AcceptanceSweepOwnershipTests`, `FullGateRecordContractTests`; `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests`, `IndependentMeasurementRoutingTests`; `tests.test_lifecycle_gate_dispatch`: `InstalledToolkitRecipeSweepTests`, `TargetedGateModuleSelectionTests`; `tests.test_lightweight_contract`: `LightweightContractTests`, `DocumentedTemplateTests`, `DocumentedReportTemplateTests`, `RepeatableArtifactTests`, `GatedCommitContractTests`, `VerifierAdmissionContractTests`; `tests.test_naming_ceiling_contract`: `NamingCeilingDocumentationTests`; `tests.test_report_content_contract`: `ProbeResultsTableInImplementationReportsTests`, `ClosingReadingReuseTests`, `ClosingReadingReuseBindingTests`, `CardResultReadingTests`; `tests.test_report_content_contract_2`: `CycleCostAndProjectionTests`, `CostVectorPredicateTests`; `tests.test_report_content_contract_3`: `ProducedReportSectionContractTests`; `tests.test_report_preflight`: `ProbeBatchReferenceTests`; `tests.test_runtime_execution_contract`: `DirectProtectedAdmissionRecordTests`, `ProtectedLaunchDocumentationTests`, `RuntimeExecutionContractTests`, `ForeignCreationOwnershipGateTests`, `RequiredNewPathTests`, `RequiredModificationPathTests`, `ModificationRelationTests`, `ManagedProbeWorkspaceContractTests`, `HarnessConstraintInstructionTests`, `ProbeResultsReportTests`, `IntegrationCaptureOrderingContractTests`; `tests.test_skill_behaviour`: `ImplVerifyExpectedEffectReadHowContractTests`, `DowngradeVocabularyTests`, `NamingCellGotchaTests`.
- [ ] `tests.test_gate_reader_scope_contract` passes whole: `tests/test_falsifiable_card_contract.py` stays a whole-module `markdown-falsifiability-reader`.
- [ ] The corpus sweeps whose live carriers hold this card's files pass: `tests.test_lightweight_contract`: `LightweightContractTests`, `DocumentedReportTemplateTests`, `RepeatableArtifactTests`, `LifecycleFixtureRoleTests`.
- [ ] From this wave's integration until the final close's `context` step, the four `ContextCostTests` named in `## Open at planning` are red for the delivery growth; that is no failure of this card, and the card runs no `context_budget_rerecord.py apply`.
- [ ] The new tests compare exact values with `assertEqual`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A guide whose cards are all `none` owes no table, and a report without one passes.
- `✅ **Implementation complete** — …` beside a `running app` row passes.
- A row whose `Card` cell spells the ref under `docs/plumbrule/impl-guides/` matches its card by `IMPL-n`.
- A row naming `invoice` at `medium` for a card whose line says `invoice` at `high` is refused.
- A draft with no root skips the guide read and refuses nothing for it.
- Not testable inside this card, and why: whether a verifier found every caller and stub is its own review; the `IV-nn` rules reach it through the payload (IMPL-7), and this reader checks the table and the verdict.

#### Test scenarios
- **Unit:** the reading's four synthetic reports give exactly the reading's verdicts: two pass, two are refused, and the refused ones name `IMPL-1` and the verdict.
- **Unit:** a report with a unit-level-only row and the distinct verdict that also carries `Implementation complete` is refused.
- **Integration:** `report_preflight.draft_errors(…, role="verification", root=<planted repository>)` refuses the planted draft and names the verdict.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-7

### IMPL-4: the running-app versus stub outcome split — `outcome_errors`, `## Outcome`, outcome-review's one line, outcome preflight and the staged outcome test

**Source:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-04`
**Severity/Priority:** medium
**Workstream:** B — the delivery readers
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 6323 tests in 512.6s across 156 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f1962aa2ebc51facfe46e0dfa6206ed117532460` on this host by the 16.12.60 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_falsifiable_card_contract` 4.8 s (232 tests), `tests.test_report_preflight` 40.8 s (72 tests), `tests.test_source_field_census` 15.4 s (24 tests), `tests.test_outcome_review_achieved_contract` 2.5 s (26 tests), `tests.test_critical_paths` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Outcome review classes a finding `achieved` when its reading moved, whether the reading ran the real application or a unit test with stubs (E-08), so a user-facing effect can be recorded as landed although no request reached the running route. `G-428-Q6` adds a coverage table and makes a stub-only path `not read`, with no class word added.

A measured finding reaches its path through the cards whose `**Source:**` cites it. The card reader is `finding_guard._card_source_refs` (item 7). A guide may spell a ref under `docs/plumbrule/audits/` while the report spells it under `docs/audits/`, so both sides compare as folded identities, the comparison v158 `CR-01` repaired in seven readers. The outcome report names its guide in its Review moment's `**Guide:**` field, which `round_close` already reads (`_package_field`). The outcome owner meets the rule through its payload (IMPL-7), and preflight and the staged outcome method refuse whatever it read (A-06).

#### Reading at guide time

`docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-04` — Read how: `python3 -c "import sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return f(*a)\n except Exception:\n  return None');M=__import__('tools.critical_paths',fromlist=['x']) if u.find_spec('tools.critical_paths') else None;O=getattr(M,'outcome_errors',None);B=chr(124);Q=chr(96);D=chr(8212);row=lambda *c:B+B.join(c)+B;G='## Cards\n\n### IMPL-1: Refuse an export without its parameter\n\n**Source:** '+Q+'docs/audits/x.md#OP-01'+Q+'\n**Critical business path:** invoice; class: C '+D+' adds a parameter a legitimate form omits; risk: high; callers: app/export.py:88 (form); narrowing: no\n';X=lambda k,m:'## Measurements\n'+row('Finding','Class','Observable','Value at emission','Value now','Read how')+'\n'+row('---','---','---','---','---','---')+'\n'+row(Q+'docs/audits/x.md#OP-01'+Q,k,'export status for a browser submit','400','200','lane case S15')+'\n\n## Running-app coverage\n'+row('Critical business path','Cards','Measured in','Evidence')+'\n'+row('---','---','---','---')+'\n'+row('invoice','IMPL-1',m,'tests/test_export.py')+'\n';ok=lambda r:r==[];bad=lambda r:isinstance(r,list) and len(r)>0;S=Path('outcome-review/SKILL.md').read_text(encoding='utf-8');[print(p) for p,c in (('outcome-review/SKILL.md','outcome_errors' not in S),('tools/critical_paths.py',not (O and ok(C(O,X('achieved','running app'),G)) and ok(C(O,X('not read','stubs only'),G)) and bad(C(O,X('achieved','stubs only'),G))))) if c]"` — from the toolkit root. `outcome_errors` is called on three synthetic reports against one guide. Proxy: a substring test of `outcome-review/SKILL.md` stands in for "the skill names its reader"; negative control: a stand-in `outcome-review/SKILL.md` naming `outcome_error`, singular → still prints `outcome-review/SKILL.md` (E-14); unreached: {`tools/critical_paths.py`}. A stand-in `outcome_errors` that accepts `achieved` measured on stubs only → prints `tools/critical_paths.py` (E-14). Positive control: the probe stand-ins → no output (E-14)

Value at emission: 2 instances: `outcome-review/SKILL.md`, `tools/critical_paths.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `708fe8f9`, it prints the same two lines. This card moves both.

#### What to do

1. Extend `tools/critical_paths.py` with `outcome_errors(report, guide) -> list[str]`. It maps each finding ref to the path names its covering cards' lines name: card Sources through the guard's card reader, `finding_guard._card_source_refs` (loaded as `report_preflight._guard()` loads it), with both sides compared by `tools.lifecycle_paths.canonical_ref`. It refuses:
   - an `achieved` `## Measurements` row whose finding's covering card names a path that has no `running app` row in `## Running-app coverage`;
   - a report without that table when any measured finding's card names a path;
   - a path such a card names with no coverage row;
   - a `Measured in` other than `running app` and `stubs only`;
   - an empty `Evidence`.
2. Write `## Outcome` in `references/critical-paths.md`, naming `## Running-app coverage` inside a sentence. It states: the table and its columns `Critical business path`, `Cards`, `Measured in` and `Evidence`, one row per path the measured findings' cards name; `achieved` only with a `running app` row for the path; otherwise `not read` with the reason `running app not exercised — measured on stubs only: {what ran}` and an `EFF-nn` whose recommendation names the running-app reading that would produce it (the lane case or the CI job); no class word added.
3. Add one line to `outcome-review/SKILL.md` naming the trigger (a guide card whose `**Critical business path:**` is not `none`) and `outcome_errors`. It cites no `references/` file, and no other byte changes.
4. Extend `report_preflight.draft_errors` for role `outcome`: with a root and a draft not active at HEAD, take the guide from the report's `**Guide:**` field (`round_close._package_field`, first path), read it through `round_close.artifact_file`, and append `outcome_errors`' errors.
5. Add a method to IMPL-2's staged class for staged outcome reports: a staged path under an audit root carrying `## Review moment` and `## Measurements`, its guide from `**Guide:**`.
6. Add the reader cases to `tests/test_critical_paths.py`, and the outcome cases to IMPL-3's preflight class in `tests/test_report_preflight.py`.

Reuse:
- `card_fields` (IMPL-2); `finding_guard._card_source_refs`, as `report_preflight._guide_cards` calls it; `tools.lifecycle_paths.canonical_ref`.
- `round_close._package_field` and `round_close.artifact_file`; `grep -n "def _package_field" tools/round_close.py` → hit.
- IMPL-3's preflight class and the staged selection.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/critical_paths.py`, `references/critical-paths.md`, `tests/test_critical_paths.py`, `outcome-review/SKILL.md`, `tools/report_preflight.py`, `tests/test_report_preflight.py`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-04`'s reading prints nothing at the round's result commit, where the planning base prints its two lines.
- [ ] Each refusal of `outcome_errors` has a test that fails when that refusal is removed: `achieved` with `stubs only` coverage only, the missing table, a path without a row, an unknown `Measured in`, an empty `Evidence`.
- [ ] A guide whose Source ref is spelled under `docs/plumbrule/audits/` and a report whose `Finding` cell spells it under `docs/audits/` are one finding: the `achieved` row with stub-only coverage is refused in both spellings.
- [ ] `round_close.py preflight --role outcome` refuses a planted draft with an `achieved` row covered by stubs only, and admits it once the path has a `running app` row; the preflight cases pass in both layouts.
- [ ] The staged outcome method's self-tests pass with a planted report, guide and target.
- [ ] `python3 tools/skill_payload_budget.py` exits 0; the `CLAUDE.md` context one-liner for `outcome-review/SKILL.md` prints `(h, 'delivery')` with `h` = 85,817 minus this card's line bytes, recorded in the implementation report; `git diff` over `outcome-review/SKILL.md` shows one added line.
- [ ] `tests.test_source_field_census` passes: no `**Source:**` value is read by a code-span route.
- [ ] The readers of `outcome-review/SKILL.md` pass at the round's result commit: `tests.test_artifact_roots`: `ArtifactRootWriterContractTests`; `tests.test_goal_loop_contract`: `IndependentMeasurementRoutingTests`; `tests.test_lifecycle_gate_dispatch`: `InstalledToolkitRecipeSweepTests`; `tests.test_outcome_review_achieved_contract` whole; `tests.test_report_content_contract`: `CardResultReadingTests`; `tests.test_round_close_outcome_resume`: `LandedOutsideLineageClosingTests`.
- [ ] `tests.test_gate_reader_scope_contract` passes whole.
- [ ] The corpus sweeps whose live carriers hold this card's files pass: `tests.test_lightweight_contract`: `LightweightContractTests`, `DocumentedReportTemplateTests`, `RepeatableArtifactTests`, `LifecycleFixtureRoleTests`.
- [ ] From this wave's integration until the final close's `context` step, the four `ContextCostTests` named in `## Open at planning` are red for the delivery growth; that is no failure of this card, and the card runs no `context_budget_rerecord.py apply`.
- [ ] `tests.artifact_layout.unplaced_modules(Path('.'))` returns `[]`: `tests/test_critical_paths.py` still builds no Git fixture.
- [ ] The new tests compare exact values with `assertEqual`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A `not read` row whose path has only `stubs only` coverage passes.
- An `achieved` finding whose path has both a `stubs only` and a `running app` row passes.
- A finding whose covering cards all say `none` owes no coverage row.
- A card citing two findings carries its path to both.
- A grouped Source ref (`` `x.md#{OP-01,OP-02}` ``) reaches both findings through the card reader.
- Not testable inside this card, and why: whether `{what ran}` names what really ran is the outcome owner's measurement.

#### Test scenarios
- **Unit:** the reading's three synthetic reports give its verdicts, and the refused one names `docs/audits/x.md#OP-01` and the path.
- **Unit:** a guide with a grouped Source covering two findings, both `achieved` on stubs only, yields one error per finding.
- **Integration:** `report_preflight.draft_errors(…, role="outcome", root=<planted repository>)` refuses the stub-only `achieved` draft.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-7

### IMPL-5: the PR and Jira change summary — `tools/pr_export.py summary` with `summary_skeleton`, `summary_refusals` and `render_summary`; `references/change-summary.md`; pr-export's one line and `--body-file`

**Source:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05`
**Severity/Priority:** medium
**Workstream:** C — the summary and the builders
**Wave:** 3
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Test baseline:** `Ran 6323 tests in 512.6s across 156 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f1962aa2ebc51facfe46e0dfa6206ed117532460` on this host by the 16.12.60 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_pr_export` 7.7 s (20 tests), `tests.test_lightweight_contract` 12.9 s (130 tests), `tests.test_lifecycle_path_census` 1.3 s (8 tests), `tests.test_finding_prefix_census` 2.2 s (1 tests), `tests.test_artifact_layout` 11.3 s (20 tests), `tests.test_artifact_roots` 1.2 s (3 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

No toolkit component writes a PR description or anything a Jira task can carry (E-09): pr-export prints `gh pr create --base <base> --head <branch>` with no body, and `git grep -i -l -e jira -e atlassian -- ':!docs'` finds no file. Mateusz's binding minimum asks for a short summary of which part of the system a change touches and what to check by hand on every PR and Jira task a skill produces for a foreign repository (`G-423`), sized by the team's QA depth rule and rule 4b (E-04). `G-428-Q7` makes pr-export, the light skill, its owner, generation over procedure, and writes no Jira issue.

The session that fills the summary reads its rules because the tool prints them: `summary` prints `references/change-summary.md` beside the skeleton, which is what makes that reference's citation exemption true (deviation 3). The summary reads the guides' card lines through IMPL-2's `card_fields`, and the record, with its entry-point kinds, through IMPL-1's `record_paths`. A guide is a lifecycle artifact, so the summary reads it through the lifecycle path owner, as `CLAUDE.md` requires of Git reads.

`PrExportSkillAndToolTextTests` pins `pr-export/SKILL.md` under 8,000 B, with `gh pr create` and `git push -u origin <branch>` present, and no `docs/audits`, `docs/impl-guides`, `Never publish` or `references/artifact-roots.md`. It pins one occurrence of each uncoded cut root in `tools/pr_export.py`, and no `push`, `fetch`, `pull` or `remote` string constant in it.

#### Reading at guide time

`docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05` — Read how: `python3 -c "import sys;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return f(*a)\n except Exception:\n  return None');P=__import__('tools.pr_export',fromlist=['x']);SR=getattr(P,'summary_refusals',None);RS=getattr(P,'render_summary',None);SK=getattr(P,'summary_skeleton',None);J='## For the Jira task';D=chr(8212);Z=lambda a,w='/export?from={date}',**k:dict(role='accountant',where=w,action=a,expected='the file downloads',**k);S=dict(touches=['invoice (risk high) from IMPL-1'],qa_depth={'class':'C','why':'adds a required parameter','usage':'active','usage_source':'operator query answered 2026-12-01','depth':'full'},required=[Z('export without the parameter')],optional=[Z('export with every parameter')]);O=C(RS,S) if RS else None;GD='### IMPL-1: Refuse an export without its parameter\n\n**Critical business path:** invoice; class: C '+D+' adds a parameter; risk: high; callers: app/export.py:88 (form); narrowing: no\n';DF='--- a/app/export.py\n+++ b/app/export.py\n@@ -1,1 +1,2 @@\n def export(request):\n+    require(request, valuta)\n';X=C(SK,[GD],DF) if SK else None;ok=lambda r:r==[];bad=lambda r:isinstance(r,list) and len(r)>0;K=Path('pr-export/SKILL.md').read_text(encoding='utf-8');[print(p) for p,c in (('pr-export/SKILL.md','summary_refusals' not in K or '--body-file' not in K),('references/change-summary.md',not Path('references/change-summary.md').is_file()),('tools/pr_export.py',not (SR and ok(C(SR,S)) and isinstance(O,str) and O.count(J)==1 and 'Developer prep:' in O and 'export without the parameter' in O.split(J)[1] and 'export with every parameter' not in O.split(J)[1] and bad(C(SR,dict(S,required=[Z('export one reservation','/reservation?id=<id>')]))) and bad(C(SR,dict(S,required=[Z('send a crafted payload',kind='attack')]))) and bad(C(SR,dict(S,qa_depth=dict(S['qa_depth'],depth='smoke')))) and bad(C(SR,dict(S,required=[Z('call the partner endpoint','{{STAGING: a confirmed reservation id}}')]))) and isinstance(X,dict) and 'invoice' in str(X.get('touches')) and 'app/export.py' in X.get('class_inputs',{}) and bad(C(SR,X))))) if c]"` — from the toolkit root. The functions are called on five synthetic summaries and on the skeleton rendered from one synthetic card and one synthetic diff. Proxy: substring tests of `pr-export/SKILL.md`, and a count, an ordinal split and substring tests of the rendered body and skeleton, stand in for "the skill names its reader and passes a body file", "the Jira section carries the Required rows only" and "the skeleton carries the card and the diff"; negative control: a stand-in `pr-export/SKILL.md` passing `--body` → still prints `pr-export/SKILL.md`; a stand-in `render_summary` copying Optional rows into the Jira section, a `summary_refusals` admitting an `attack` row, or a `summary_skeleton` collecting no class inputs → prints `tools/pr_export.py` (E-14); unreached: {`references/change-summary.md`}. Positive control: the probe stand-ins → no output (E-14)

Value at emission: 3 instances: `pr-export/SKILL.md`, `references/change-summary.md`, `tools/pr_export.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `708fe8f9`, it prints the same three lines, and waves 1 and 2 leave all three. This card moves all three.

#### What to do

1. Extend `tools/pr_export.py`:
   - **`summary_skeleton(guides, diff, record=None) -> dict`:**
     - `touches`: one entry per card whose line is not `none`, with its paths, risk and callers found and unknown, from `card_fields`;
     - `not_e2e`: each `**Not E2E-verified:**` reason with its card;
     - `class_inputs`: per changed file, its changed lines from the diff, and the declared column types (`{column}: {type} ({schema file}:{line})`) for every column a tracked `*.sql` `CREATE TABLE` at `--head` declares and a changed line names, or `column types: no schema file found`;
     - `qa_depth`: `class`, `why`, `usage`, `usage_source` and `depth` as `{{FILL: …}}` markers, the usage marker carrying the read-only usage query the operator runs (90 days);
     - `required`: one row per changed entry point, the record's entry points for the paths the cards name, else one row per changed file with a `{{FILL: entry point}}` marker. Each row's `role`, `where`, `action` and `expected` are markers; a non-clickable entry point (`(cron)`, `(cli)`, `(callback)`, `(partner)`) also carries `{{STAGING: …}}` and `{{VAULT: …}}` slots and an empty `select`;
     - `optional`: `[]`.
   - **`summary_refusals(summary) -> list[str]`:** every `{{FILL:` marker left; a missing class or one outside `A`, `B` and `C`; missing usage on class B or C; a depth that does not follow the table (A `smoke`; B `smoke + edges`; C dormant `smoke + changed rule`; C active or unknown `full`); no Required row; a Required row presenting a `<…>` placeholder as final; a row with a `{{STAGING:` or `{{VAULT:` slot whose `select` is not one read-only `SELECT` (a write keyword or a second statement refuses it); a row kind outside `flow`, `edge`, `changed-rule` and `smoke`, so no attack or injection row passes.
   - **`render_summary(summary) -> str`:** it refuses a summary `summary_refusals` refuses, and otherwise renders, in order: `## What this touches` (the touches and the not-E2E reasons); `## QA depth` (`Class:` with why, `Usage:` with source, `Depth:`, and `Developer prep: N row(s) need staging values and a vault entry before QA (marked {{STAGING}} / {{VAULT}})`, N counting slot rows); `### Required` and `### Optional` with columns `Role`, `Where`, `Action` and `Expected result`, a slot row's `select` under it; and last `## For the Jira task` ("Scope of tests"), the Required rows only.
   - **A `summary` subcommand.** `summary --root <repository> --base <base> --head <head> --guide <guide> [--guide …]` prints the skeleton as JSON and then `references/change-summary.md`. `summary --filled <summary.json> --body-file <path>` prints each refusal on stderr and exits 2, or writes the body and exits 0. Guides are read at `--head` through `tools/lifecycle_paths.py` (`committed_physical_path`, `blob_at`); the record `docs/plumbrule/critical-paths.md` at `--head` when present; the diff through the existing change reader. The session never queries production or staging.
2. Create `references/change-summary.md`: the change class per changed entry point (A, B and C, with traps as examples), usage (callers from code, production usage only through an operator query, dormant meaning no use in 90 days or unreachable, unknown counting as active), the depth table, the write-up and its tables, that Jira's "Scope of tests" takes the Required rows only, that no attack or injection row enters a staging or production checklist, and rule 4b (a paste-ready request, its expected response, where to check it in the UI and what it changes; STAGING and VAULT slots, each with its read-only `SELECT`; the Developer prep line). It states that the toolkit writes no Jira issue: the operator, or a connector the host offers and the operator directs, pastes `## For the Jira task`. It is stack-neutral, and every command it names carries `<resolved-toolkit>/`.
3. Add one line to `pr-export/SKILL.md` naming the trigger (every PR or Jira task for a foreign repository), the command `python3 <resolved-toolkit>/tools/pr_export.py summary`, `summary_refusals` and `--body-file`. Change step 6's printed command to `gh pr create --base <base> --head <branch> --body-file <body.md>`. The file names no `references/` file.
4. Add `REFERENCE_CITATION_EXEMPTIONS["change-summary.md"]` to `tests/test_lightweight_contract.py`, its reason naming `tools/pr_export.py summary` as the code that prints it.
5. Keep the censuses true: classify any new raw read site in `tests/test_lifecycle_path_census.py`'s `NOT_LIFECYCLE` with its reason, and if `tests.artifact_layout.unplaced_modules` then names `test_pr_export` (it does once `tools/pr_export.py` names the lifecycle path owner), place it in `tests/artifact_layout.py`'s `NOT_IN_LANE` with `_OUTSIDE_THE_LANE`.
6. Extend `tests/test_pr_export.py` with skeleton, refusal and render cases, and the subcommand run as a real subprocess on a planted repository (a guide with a path card, a diff, a record with a `(cron)` entry point and a schema file), with the repository root filtered out of `PYTHONPATH`.

Reuse:
- `card_fields` (IMPL-2) and `record_paths` (IMPL-1).
- `tools/lifecycle_paths.py`'s `committed_physical_path` and `blob_at`; `grep -n "def committed_physical_path\|def blob_at" tools/lifecycle_paths.py` → hit.
- pr_export's own `_changes` and `_git` for the diff; its existing `plan` and `build` subparsers for the new one's shape.
- the source author's evidence-only `…/g423/readings/standin_pr_summary.py`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/pr_export.py`, `tests/test_pr_export.py`, `pr-export/SKILL.md`, `tests/test_lightweight_contract.py`, `tests/test_lifecycle_path_census.py`, `tests/artifact_layout.py`
- New files: `references/change-summary.md`
- Dependencies: none

#### Definition of Done
- [ ] `OP-05`'s reading prints nothing at the round's result commit, where the planning base prints its three lines.
- [ ] Each refusal of `summary_refusals` has a test that fails when that refusal is removed: a `{{FILL:` marker in a field and one in a row; a missing class; missing usage on class C; each depth mismatch of the table; no Required row; a `<id>` placeholder in a Required row; a slot without a `select`, with an `UPDATE …` `select`, and with `SELECT …; DELETE …`; an `attack` row kind.
- [ ] `render_summary` renders `## For the Jira task` once and last, carrying every Required row and no Optional row, and the Developer prep line's N equals the slot rows.
- [ ] As a real subprocess on the planted repository, `summary` prints a skeleton naming the card's path, the changed file's class inputs with a declared column type, and a slot row for the `(cron)` entry point, followed by `references/change-summary.md`'s text. `summary --filled` exits 2 on that skeleton unfilled, and exits 0 once filled, writing a body equal to `render_summary`'s output.
- [ ] `tests.test_pr_export.PrExportSkillAndToolTextTests` passes, and `pr-export/SKILL.md` names `--body-file` and `summary_refusals`.
- [ ] `tests.test_lightweight_contract.LightweightContractTests` passes with the `change-summary.md` exemption, and no `SKILL.md` contains `references/change-summary.md`.
- [ ] `tests.test_lifecycle_path_census.LifecycleSinkCensusTests`, `tests.test_finding_prefix_census` and `tests.test_artifact_layout` pass, and `tests.artifact_layout.unplaced_modules(Path('.'))` returns `[]`.
- [ ] `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests` passes, and the `CLAUDE.md` context one-liner prints `[]` for `pr-export/SKILL.md` and `references/change-summary.md`.
- [ ] The readers of `pr-export/SKILL.md` and `tools/pr_export.py` pass at the round's result commit: `tests.test_artifact_roots`: `ArtifactRootWriterContractTests`; `tests.test_pr_export` whole.
- [ ] The corpus sweeps whose live carriers hold this card's files pass: `tests.test_lightweight_contract`: `LightweightContractTests`, `DocumentedReportTemplateTests`, `RepeatableArtifactTests`, `ObservableProhibitionContractTests`, `HandoffTemplateContractTests`, `LifecycleFixtureRoleTests`.
- [ ] The new tests compare exact values with `assertEqual`; a text-presence assertion on `pr-export/SKILL.md` declares `PROSE_CONTRACT_SUBJECT`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- Class A with usage absent renders `Usage: not needed for A` and passes.
- Class B active at `smoke` is refused; `smoke + edges` passes.
- Unknown usage on class C requires `full`.
- A Required row whose `where` is `{{STAGING: a confirmed reservation id}}` with a read-only `SELECT` passes; the same text spelled `<reservation id>` is refused.
- A guide whose cards all say `none` yields `touches: []`, and the body says so under `## What this touches` instead of leaving the section empty.
- A diff touching a file no schema names records `column types: no schema file found` for it.
- Not testable inside this card, and why: whether the class, usage and rows the session fills are right is the session's and the tester's judgment; the refusals check shape and the depth table.

#### Test scenarios
- **Unit:** the reading's complete summary passes and renders, and its four planted defects are each refused.
- **Unit:** the skeleton from the reading's card and diff carries `invoice` in `touches` and `app/export.py` in `class_inputs`, and `summary_refusals` refuses it unfilled.
- **Integration:** `python3 tools/pr_export.py summary …` and `summary --filled …`, run as subprocesses without the repository root on `PYTHONPATH`, produce the skeleton, the refusal and the body.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-7

### IMPL-6: the running-app lane as a CI job — the lane rules in `card_errors` (the CI file in Scope, the base-and-PR-branch bullet, the no-CI owner gate, the first-wave lane card) and `## Running-app lane in CI`

**Source:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-06`
**Severity/Priority:** medium
**Workstream:** B — the delivery readers
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 6323 tests in 512.6s across 156 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f1962aa2ebc51facfe46e0dfa6206ed117532460` on this host by the 16.12.60 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_lifecycle_gate_dispatch` 54.8 s (125 tests), `tests.test_critical_paths` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

When a cycle adds a running-app lane, nothing says where it must end up (E-03). The consumer built `tests/e2e/check.sh` as a local Docker lane, and the toolkit would have accepted that as the end state; with no CI file and a token without pipeline or runner scopes, its only route was a silent local fallback. Mateusz's decision makes the deliverable a CI job, with an owner gate where there is no CI (`G-428-Q8`). The existing decision-needed card gate pauses the loop on the card's own question (E-11).

`OP-06`'s requested outcome also says the planner adds a first-wave lane card when an application runs without a lane in CI and the guide carries a `high`-risk card. `card_errors` refuses a guide that owes one and lacks it, so the rule has a fail-closed reader (Mateusz's correction). It fires only when the record itself says an application runs and the lane is not `ci:`, so `OP-02`'s and `OP-06`'s own guides read as before. The planner meets the rule through the `planner` block, which IMPL-7 builds from this card's section; no `SKILL.md` gains a line for the lane.

#### Reading at guide time

`docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-06` — Read how: `python3 -c "import sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return f(*a)\n except Exception:\n  return None');M=__import__('tools.critical_paths',fromlist=['x']) if u.find_spec('tools.critical_paths') else None;K=getattr(M,'card_errors',None);B=chr(124);Q=chr(96);D=chr(8212);row=lambda *c:B+B.join(c)+B;R='**Running application:** docker compose up app db\n**Running-app lane:** absent\n**CI:** none '+D+' no CI configuration found\n\n## Critical business paths\n'+row('Path','Entry points','Callers','Flow')+'\n'+row('---','---','---','---')+'\n'+row('invoice','/invoice?id={id}','app/invoice.py:12 (template)','money')+'\n';E='**Decision needed:** The owner switches CI on: enable the pipeline service, its minutes, a PR-comment token and the first run.\n';F='- Files: '+Q+'ci/pipelines.yml'+Q+', ';W=' on the base branch and on every PR branch';G='## Cards\n\n### IMPL-1: Running-app lane in CI\n\n**Source:** '+Q+'docs/audits/x.md#OP-01'+Q+'\n**Critical business path:** none '+D+' test and CI infrastructure only\n**Running-app lane:** '+Q+'ci/pipelines.yml'+Q+' job '+Q+'smoke'+Q+'\n'+E+'\n#### Scope\n'+F+Q+'tests/e2e/'+Q+'\n\n#### Definition of Done\n- [ ] the lane runs in CI'+W+' and fails on an unexpected difference\n';A=Path('references/critical-paths.md');ok=lambda r:r==[];bad=lambda r:isinstance(r,list) and len(r)>0;[print(p) for p,c in (('references/critical-paths.md',not (A.is_file() and '## Running-app lane in CI' in A.read_text(encoding='utf-8').splitlines())),('tools/critical_paths.py',not (K and ok(C(K,G,R)) and bad(C(K,G.replace(E,''),R)) and bad(C(K,G.replace(F,'- Files: '),R)) and bad(C(K,G.replace(W,''),R))))) if c]"` — from the toolkit root. `card_errors` is called on four synthetic lane cards against a record that declares no CI. Proxy: an exact-line membership test of the reference stands in for "the reference carries the lane rule"; negative control: a stand-in reference headed `## Running-app lane`, without "in CI" → still prints `references/critical-paths.md` (E-14); unreached: {`tools/critical_paths.py`}. A stand-in `card_errors` without the no-CI owner gate → prints `tools/critical_paths.py` (E-14). Positive control: the probe stand-ins → no output (E-14)

Value at emission: 2 instances: `references/critical-paths.md`, `tools/critical_paths.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `708fe8f9`, it prints the same two lines. After IMPL-2 it still prints both, because the reference has no lane section and `card_errors` has no lane rules. This card moves both.

#### What to do

1. Extend `card_errors` for a card carrying ``**Running-app lane:** `{CI file}` job `{job}` ``. It refuses, naming the card: a lane line outside that grammar; a CI file absent from the card's `#### Scope` (its `- Files:` or `- New files:`); a DoD without the bullet `the lane runs in CI on the base branch and on every PR branch`; and a lane card without `**Decision needed:**` when the record says `**CI:** none — …` or no record is given.
2. Extend `card_errors` with the first-wave rule: under a record whose application runs and whose lane is not `ci:`, a guide with a card at risk `high` and no lane card whose `**Wave:**` is 1 is refused, once, naming the guide's high-risk cards.
3. Write `## Running-app lane in CI` in `references/critical-paths.md`, with that exact heading. It states:
   - the deliverable: a CI job in the project's own CI system that runs the lane on the base branch and on every PR branch, fails on an unexpected difference, prints its summary for the PR, and whose entry command also runs locally;
   - the lane card's line, its CI file in `#### Scope`, and its DoD bullet;
   - the owner gate: with `**CI:** none — …` or no record, the card's `**Decision needed:**` names each owner act (enabling the CI service, minutes or billing, a PR-comment token, the first run, an optional merge check, a self-hosted runner as fallback), and the card is never `verified` on a local run alone;
   - when the planner adds a first-wave lane card;
   - the stack-neutral shape: one case per critical path from the record, a base-against-branch comparison per step, and an intended-difference list with one line per case and its reason; a synthetic or dumped schema; bounded parallelism (`xargs -P N`, never shell job control in a non-interactive shell); a memory limit per container or VM;
   - that local sweeps run under `python3 <resolved-toolkit>/tools/host_gate_lock.py run --`, so a sweep never overlaps a verifier's container tests;
   - the consumer's PHP, Docker and Bitbucket lane as the worked example, not the rule, and no lane where the record declares no running application.
4. Add the lane reader cases to `tests/test_critical_paths.py`.

Reuse:
- `card_fields` and the Scope and DoD section readers from IMPL-1 and IMPL-2.
- the source author's evidence-only `standin_critical_paths.py` lane branch.
- `tools/host_gate_lock.py run --`, named in the reference, never re-implemented.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/critical_paths.py`, `references/critical-paths.md`, `tests/test_critical_paths.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-06`'s reading prints nothing at the round's result commit, where the planning base prints its two lines.
- [ ] `OP-02`'s reading still prints nothing at this card's result commit: the lane rules leave its guides as they read.
- [ ] Each lane refusal has a test that fails when that refusal is removed: the malformed lane line, the CI file absent from Scope, the missing CI bullet, the missing `**Decision needed:**` under `**CI:** none` and under no record, and the missing first-wave lane card.
- [ ] A lane card whose CI file sits under `- New files:` passes, one under a record with ``**CI:** GitHub Actions: `.github/workflows/ci.yml` `` owes no `**Decision needed:**`, and a guide whose high-risk card sits under a record whose lane is `ci: …` owes no lane card.
- [ ] `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests` passes: the reference names `host_gate_lock.py` with `<resolved-toolkit>/`.
- [ ] The corpus sweeps whose live carriers hold this card's files pass: `tests.test_lightweight_contract`: `LightweightContractTests`, `RepeatableArtifactTests`, `LifecycleFixtureRoleTests`.
- [ ] The new tests compare exact values with `assertEqual`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A lane card whose `**Running-app lane:**` names `ci/pipelines.yml` while its Scope names `ci/pipeline.yml` is refused.
- A guide whose only lane card sits in wave 2 is refused under the first-wave rule.
- A record that declares no running application exempts every card and owes no lane card.
- The DoD bullet may continue after the required phrase (`… and fails on an unexpected difference`) and still passes.
- Not testable inside this card, and why: whether a CI job really runs on every PR branch is an observation of the target's CI system, made by the verifier (A-02), not by this reader.

#### Test scenarios
- **Unit:** the reading's lane card under its no-CI record passes, and each of its three removals yields exactly one error naming `IMPL-1`.
- **Unit:** a guide with a `high`-risk card under an application record whose lane is `absent` and no lane card yields the first-wave error; adding a wave-1 lane card clears it.
- **Integration:** the staged guide class refuses a planted lane card without `**Decision needed:**` in a target whose record says `**CI:** none — …`.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-7

### IMPL-7: code-owned inclusion — `context_block` and its role sections; the `planner` block in `build_packet`, reached by the `build` CLI; the `writer` block in `render_brief`; the `verifier` and `outcome` blocks inside `protected_payload`'s two role branches; the whole-tree pin

**Source:** `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-07`
**Severity/Priority:** medium
**Workstream:** C — the summary and the builders
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 6323 tests in 512.6s across 156 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `f1962aa2ebc51facfe46e0dfa6206ed117532460` on this host by the 16.12.60 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_context_packet` 16.8 s (56 tests), `tests.test_wave_driver` 123.9 s (181 tests), `tests.test_skill_behaviour` 10.1 s (293 tests), `tests.test_terminal_owner_3` 153.4 s (47 tests), `tests.test_codex_wave` 72.0 s (75 tests), `tests.test_codex_native_flow` 36.8 s (27 tests), `tests.test_launch_preconditions` 21.0 s (133 tests), `tests.test_critical_paths` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

When the delivery family was slimmed before, agents did not open the files a `SKILL.md` pointed to, and delivery broke (E-21). So the G-423 text reaches each role through a builder that already puts code-owned text in front of an agent (E-22): `build_packet` for the planner, `render_brief` for each writer, and `protected_payload` for every `/impl-verify` and `/outcome-review` prompt. Nothing joins a mandatory path, and no agent has to choose to read a file (`G-428-Q13`, `Q15`).

Three facts the source's reading cannot see shape this card:
- `build_packet` has no caller in `tools/`; the planner's `build` CLI runs `build_or_refuse` (item 9). This card routes `build_or_refuse` through `build_packet`, passing its own builder, so the block reaches the planner and a refusal still lists every discovered original. Lead L7 reads that route.
- `read_source` recomputes `protected_payload`, and the terminal owner's sandboxed grant reads only `tools/context_packet.py` (`G-419-Q2`, item 10). The blocks are computed inside the `/impl-verify` branch, which already imports `tools.report_preflight` and `tools.round_close` lazily, and inside a new `/outcome-review` branch, never on the common path.
- A builder whose trigger does not hold must emit byte-identical output. The payload binding, the brief re-render in `validate_writer_call` and `verify_packet` all compare bytes, and every guide this repository has written carries no path card.

The pin is a whole-tree test shaped like `test_the_relocated_contract_is_off_every_mandatory_path`, in a class of its own. That test sits in `ContextCostTests`, which is red between waves 2 and the final close. `OP-07`'s Area also names one re-record of the delivery context figures; that is the final close's `context` step (deviation 10).

#### Reading at guide time

`docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-07` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');exec('def C(f,*a):\n try:\n  return f(*a)\n except Exception:\n  return None');from tests.test_skill_behaviour import invocation_files,skill_files;M=__import__('tools.critical_paths',fromlist=['x']) if u.find_spec('tools.critical_paths') else None;B=getattr(M,'context_block',None);D=chr(8212);P='### IMPL-1: Refuse an export without its parameter\n\n**Critical business path:** invoice; class: C '+D+' adds a parameter; risk: high; callers: app/export.py:88 (form); narrowing: no\n';N='### IMPL-1: Reword a log line\n\n**Critical business path:** none '+D+' log text only\n';RN='**Running application:** none '+D+' a library\n**Running-app lane:** not applicable\n**CI:** none '+D+' none found\n';W={'planner':'**Critical business path:**','writer':'exercised in the running app','verifier':'## Critical path exercise','outcome':'## Running-app coverage'};E=lambda r:C(B,r,'',RN) if r=='planner' else C(B,r,N);V=lambda r:C(B,r,P);F=lambda p,n:any(isinstance(x,ast.Call) and getattr(x.func,'id',getattr(x.func,'attr',None))=='context_block' for f in ast.walk(ast.parse(Path(p).read_text(encoding='utf-8'))) if isinstance(f,ast.FunctionDef) and f.name==n for x in ast.walk(f));T=' '.join(skill_files()[s].read_text(encoding='utf-8') for s in skill_files());Z={f.resolve() for s in skill_files() for f in invocation_files(s)};[print(p) for p,c in [('references/'+n,not Path('references',n).is_file() or 'references/'+n in T or Path('references',n).resolve() in Z) for n in ('critical-paths.md','change-summary.md')]+[('tools/critical_paths.py',not (B and all(isinstance(V(r),str) and k in V(r) and E(r)=='' for r,k in W.items()))),('tools/wave_driver.py',not F('tools/wave_driver.py','render_brief')),('tools/context_packet.py',not (F('tools/context_packet.py','build_packet') and F('tools/context_packet.py','protected_payload')))] if c]"` — from the toolkit root. It reads through the toolkit's own classifier, `tests.test_skill_behaviour.invocation_files`, parses the builders as AST, and calls `context_block` for the four roles on a guide with a path card, on a guide with only `none` cards, and for the planner under a record that declares no application. Proxy: a substring test of every `SKILL.md` stands in for "a skill asks the agent to read the reference", and a call named `context_block` inside the named builder function stands in for "the builder includes the block"; negative control: a stand-in `learn-project/SKILL.md` that also asks the agent to read `references/critical-paths.md` → prints `references/critical-paths.md` (E-14); unreached: {`references/change-summary.md`, `tools/critical_paths.py`, `tools/wave_driver.py`, `tools/context_packet.py`}. A stand-in `render_brief` that imports `context_block` but never calls it → prints `tools/wave_driver.py`; a `context_block` returning the verifier block for a guide with only `none` cards → prints `tools/critical_paths.py` (E-14). Positive control: the probe stand-ins with the builder calls wired → no output (E-14)

Value at emission: 5 instances: `references/critical-paths.md`, `references/change-summary.md`, `tools/critical_paths.py`, `tools/wave_driver.py`, `tools/context_packet.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `708fe8f9`, it prints the same five lines. After IMPL-1 and IMPL-5 create the two references, it prints `tools/critical_paths.py`, `tools/wave_driver.py` and `tools/context_packet.py`; this card moves all three. This lead reads the planner's real route, which the cell's AST test of `build_packet` does not:

`tools/context_packet.py` — From the repository root run `python3 -c "import ast;from pathlib import Path;T=ast.parse(Path('tools/context_packet.py').read_text(encoding='utf-8'));F={f.name:f for f in ast.walk(T) if isinstance(f,ast.FunctionDef)};C=lambda n,m:n in F and any(isinstance(x,ast.Call) and getattr(x.func,'id',getattr(x.func,'attr',None))==m for x in ast.walk(F[n]));print({'build_or_refuse_calls_build_packet':C('build_or_refuse','build_packet'),'build_packet_calls_context_block':C('build_packet','context_block')})"`. It parses `tools/context_packet.py` and prints two keys: whether `build_or_refuse`, the function the `build` CLI runs, calls `build_packet`, and whether `build_packet` calls `context_block`. At the planning base it prints `{'build_or_refuse_calls_build_packet': False, 'build_packet_calls_context_block': False}`, and on `pstand` `{'build_or_refuse_calls_build_packet': True, 'build_packet_calls_context_block': True}`. Each key is an exact structural reading of a call node inside a named function.

#### What to do

1. Extend `tools/critical_paths.py` with `context_block(role, guide, record=None) -> str`:
   - the roles are `planner`, `writer`, `verifier` and `outcome`, and an unknown role raises;
   - a `ROLE_SECTIONS` table maps them to the reference's sections: `planner` to `## Card field` and `## Running-app lane in CI`, `writer` to `## Writer duties`, `verifier` to `## Verification`, `outcome` to `## Outcome`;
   - the `planner` block is returned when `record` is `None` or declares a running application; the other three when a card of `guide` carries a line other than `none` (`card_fields`); otherwise the empty string;
   - the block is the sections' text verbatim with their headings, read from `references/critical-paths.md` beside the module.
2. Extend `tools/context_packet.py`:
   - In `build_packet`, read the record at `commit` (`_exact_blob(root, commit, "docs/plumbrule/critical-paths.md")`), call `context_block("planner", "", record)`, and when the block is not empty add one packet key carrying the block and the record text. Make `build_or_refuse` build through `build_packet`, passing its own builder, so its refusal still lists every discovered original. A `full-read` refusal from `build` carries the same block. `verify_packet` accepts the packet unchanged.
   - In `protected_payload`, inside the `/impl-verify` branch, read the guide (`tokens[1]`) at `expected_base`; when `context_block("verifier", guide)` is not empty, insert it after the `Source reports` line, with the guide's non-`none` `**Critical business path:**` lines. Add an `/outcome-review` branch for three tokens: read the verification report (`tokens[2]`) at `expected_base`, take its guide from the first member of its Source tuple (`round_close.source_entries`), and insert `context_block("outcome", guide)` when it is not empty.
   - Import `tools.critical_paths`, and any other `tools.` module, only inside `build_packet` and those two branches. No module-level import is added, and the path `read_source` recomputes for any other instruction reaches none.
3. Extend `tools/wave_driver.py`'s `render_brief`: insert `context_block("writer", own)`, where `own` is the agent's own card blocks, after the decisions section and before the card blocks, and nothing when it is empty.
4. Add a pin class to `tests/test_skill_behaviour.py`, after `ContextCostTests`. It asserts that both references exist; that no `SKILL.md` contains `references/critical-paths.md` or `references/change-summary.md`; that neither is in any skill's `invocation_files`; that `render_brief`, `build_packet` and `protected_payload` call `context_block` (AST); and that each reference's path appears in its tool's source (`tools/critical_paths.py`, `tools/pr_export.py`), so each `REFERENCE_CITATION_EXEMPTIONS` reason holds. It compares computed sets with `assertEqual`, or declares `PROSE_CONTRACT_SUBJECT`.
5. Add tests:
   - `tests/test_critical_paths.py`: `context_block` per role and trigger, and every `## ` section of the reference either in `ROLE_SECTIONS` or `## Repository record`;
   - `tests/test_context_packet.py`: the `build` CLI's packet carries the block in a repository with no record and not in one whose record is `none`; `verify` round-trips it; a refusal carries it; a verifier and an outcome payload carry their block exactly when a card names a path, and are byte-identical to the planning base's payload when none does; `read_source` for a terminal-owner-shaped instruction succeeds with `tools.critical_paths` made unimportable;
   - `tests/test_wave_driver.py`: a new class beside `DecisionsSlotTests`, where `prepare` renders the writer block for an agent whose own card names a path, not for its sibling agent, and `validate_writer_call` accepts both briefs.

Reuse:
- `card_fields` (IMPL-2); the sections IMPL-1, IMPL-2, IMPL-3, IMPL-4 and IMPL-6 wrote.
- `_exact_blob` and `_blob_at` in `tools/context_packet.py`: no new raw read site.
- the decisions slot in `render_brief` (`DECISIONS_HEADING`) as the insertion pattern, and `DecisionsSlotTests`' `GitFixture` and `drive("prepare", …)`.
- the `Source reports` insertion in `protected_payload` as the payload pattern.
- the planner's `pstand` wiring of `build_or_refuse` (`plan/runs/stand-packet-tests-2.out`).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/critical_paths.py`, `references/critical-paths.md`, `tests/test_critical_paths.py`, `tools/context_packet.py`, `tools/wave_driver.py`, `tests/test_context_packet.py`, `tests/test_wave_driver.py`, `tests/test_skill_behaviour.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-07`'s reading prints nothing at the round's result commit, where the planning base prints its five lines.
- [ ] Lead L7 prints `{'build_or_refuse_calls_build_packet': True, 'build_packet_calls_context_block': True}` at this card's result commit. The planning base prints the value under `#### Reading at guide time`.
- [ ] The builder tests pass: the packet, the brief and both payloads carry their block exactly when the trigger holds. A payload, brief or packet whose trigger does not hold is byte-identical to the planning base's output for the same input; the packet's case is a repository whose record declares no running application.
- [ ] `tests.test_context_packet` passes whole in both layouts, and the new `tests.test_wave_driver` class passes in both layouts (`PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`), by name.
- [ ] The read-source boundary holds: `read_source` for a non-verify, non-outcome instruction succeeds with `tools.critical_paths` unimportable, no module-level `tools.` import is added to `tools/context_packet.py`, and on macOS `tests.test_terminal_owner_3`'s `TerminalOnDemandDispatchTests.test_the_recorded_read_source_starts_inside_its_projected_sandbox` and `ReadSourceInterpreterTests` pass at the round's result commit (a pending check where the sandbox refuses them).
- [ ] The pin passes, and reddens on a planted `references/critical-paths.md` citation in any `SKILL.md` and on a `render_brief` that imports `context_block` without calling it.
- [ ] `plan/leads/mandatory.cmd` prints `{'impl-guide': [], 'impl-verify': [], 'outcome-review': [], 'start-impl': [], 'review-cycle': []}` at the round's result commit: no delivery skill reads fewer files than at the planning base.
- [ ] The delivery family's live maximum, `max(invocation_bytes(s))` over the `delivery` family's skills, exceeds 240,711 B by no more than the bytes IMPL-2, IMPL-3 and IMPL-4 added to `impl-guide/SKILL.md`, `impl-verify/SKILL.md` and `outcome-review/SKILL.md`, read at this card's result commit and recorded in the implementation report.
- [ ] The readers of `tools/context_packet.py` and `tools/wave_driver.py` pass at the round's result commit: `tests.test_goal_loop_contract`: `IndependentMeasurementRoutingTests`; `tests.test_review_cycle_phase_contract`: `ContractShapeTests`; `tests.test_skill_behaviour`: `ReviewClusterCoverageTests`, `AgentRecoveryBriefTests`, `ReadOnlyAgentClassTests`, `StableWorkerProtocolTests`; `tests.test_wave_driver_2`: `LaunchOutcomeTests`, `CloseRoundTests`; `tests.test_admission_parity_census`: `AdmissionParityCensusTests`; `tests.test_launch_preconditions`: `CardlessRungTests`; `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`; `tests.test_lifecycle_path_census`: `LifecycleSinkCensusTests`; `tests.test_protected_runtime_record`: `ProtectedRuntimeRecordTests`; `tests.test_report_content_contract`: `CardResultReadingTests`; `tests.test_wave_driver`: `PrepareEmitsEveryLaunchArtifactTests`; `tests.test_wave_driver_routes`: `WaveDriverRouteTests`. The modules that render briefs and payloads end to end, `tests.test_codex_wave`, `tests.test_codex_native_flow` and the end-to-end modules, run in the final close's whole-tree gate.
- [ ] `tests.test_source_field_census` passes: the outcome branch reads the Source tuple through `round_close.source_entries`.
- [ ] The corpus sweeps whose live carriers hold this card's files pass: `tests.test_lightweight_contract`: `LightweightContractTests`, `RepeatableArtifactTests`, `LifecycleFixtureRoleTests`.
- [ ] The new tests compare exact values with `assertEqual`, and `ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean` passes.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A planner packet for a repository whose record declares a running application carries the block and the record; one whose record says `none` carries neither, and its bytes equal the planning base's.
- A writer brief for an agent with two cards, one naming a path, carries the writer block once.
- An `/outcome-review` instruction whose verification report names a guide with only `none` cards yields a payload equal to the planning base's.
- A `/impl-verify` instruction with two tokens, or any terminal-owner instruction, never imports `tools.critical_paths`.
- `context_block("auditor", …)` raises, naming the role.
- Not testable inside this card, and why: whether an agent acts on the block it was shown is the readers' job; IMPL-2, IMPL-3 and IMPL-4 refuse the output.

#### Test scenarios
- **Unit:** `context_block` returns the four markers of the reading for a guide with a path card, and the empty string for a `none`-only guide and for the planner under a `none` record.
- **Integration:** `python3 tools/context_packet.py build` on a planted repository with no record prints a packet with the planner block, and `verify` with the same requests returns `decision: packet`.
- **Integration:** `wave_driver.py prepare` on a planted guide whose Agent 1 owns a path card renders the writer block in Agent 1's brief only.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1's one agent runs natively on Claude at `high`, because `X-10` keeps `high` with Claude. Waves 2 and 3 are delegated: their agents run through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. They are `standard`, and their integrator and fix stages run at that tier. IMPL-1's decision is answered before wave 1 is prepared. No commit lands between a wave's cut and its close.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: the critical-path module and the repository record** — IMPL-1 — files: `tools/critical_paths.py`, `references/critical-paths.md`, `tests/test_critical_paths.py`, `docs/plumbrule/critical-paths.md`, `learn-project/SKILL.md`, `review-cycle/SKILL.md`, `tests/test_project_context_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_lifecycle_path_census.py` — complexity: L — reasoning: high

### Guide execution wave 2 (sequential; after wave 1)
- Relation forced by: dependency — IMPL-2, IMPL-3, IMPL-4 and IMPL-6 extend the module, the text readers and the reference IMPL-1 creates, and none can share Agent 1, because `X-10` delegates `standard` and keeps `high` with Claude
- Relation forced by: file ownership — wave 1 creates `tools/critical_paths.py`, `references/critical-paths.md` and `tests/test_critical_paths.py`, which wave 2 owns
- Relation forced by: file ownership — all four cards write `tools/critical_paths.py`, `references/critical-paths.md` and `tests/test_critical_paths.py`; IMPL-2, IMPL-3 and IMPL-4 write one staged class in `tests/test_falsifiable_card_contract.py`; and IMPL-3 and IMPL-4 write `draft_errors` in `tools/report_preflight.py` and one class in `tests/test_report_preflight.py`, so the four share Agent 2, IMPL-2 first
- **Agent 2 — Workstream B: the delivery readers** — IMPL-2, IMPL-3, IMPL-4, IMPL-6 — files: `tools/critical_paths.py`, `references/critical-paths.md`, `tests/test_critical_paths.py`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `outcome-review/SKILL.md`, `tests/test_falsifiable_card_contract.py`, `tests/test_runtime_execution_contract.py`, `tools/report_preflight.py`, `tests/test_report_preflight.py` — complexity: L — reasoning: standard

### Guide execution wave 3 (sequential; after wave 2)
- Relation forced by: records a measurement over another card's bytes — IMPL-7's Definition of Done measures the delivery family's maximum over the `SKILL.md` lines IMPL-2, IMPL-3 and IMPL-4 add
- Relation forced by: dependency — IMPL-5 reads IMPL-2's `card_fields`, and IMPL-7 includes the sections IMPL-2, IMPL-3, IMPL-4 and IMPL-6 write
- Relation forced by: file ownership — wave 2 rewrites `tools/critical_paths.py`, `references/critical-paths.md` and `tests/test_critical_paths.py`, which IMPL-7 owns
- Relation forced by: dependency — IMPL-7's pin and `OP-07`'s reading need `references/change-summary.md`, which IMPL-5 creates, so both share Agent 3, IMPL-5 first
- **Agent 3 — Workstream C: the summary and the builders** — IMPL-5, IMPL-7 — files: `tools/pr_export.py`, `tests/test_pr_export.py`, `pr-export/SKILL.md`, `references/change-summary.md`, `tests/test_lightweight_contract.py`, `tests/test_lifecycle_path_census.py`, `tests/artifact_layout.py`, `tools/critical_paths.py`, `references/critical-paths.md`, `tests/test_critical_paths.py`, `tools/context_packet.py`, `tools/wave_driver.py`, `tests/test_context_packet.py`, `tests/test_wave_driver.py`, `tests/test_skill_behaviour.py` — complexity: L — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 4 | L | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 2 | L | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus the tests that read its files. Run a test class or method by name, and never the whole suite. Concretely:
- **After IMPL-1, in Agent 1:**
  - `OP-01`'s cell and lead L1, each in its own invocation;
  - `tests.test_critical_paths`, `tests.test_artifact_layout`, `tests.test_lifecycle_path_census`, `tests.test_source_field_census` and `tests.test_finding_prefix_census`, each whole;
  - the reader classes of its Definition of Done by class name, `StepOwnershipTests`, `LearnProjectFanoutContractTests` and `InstalledToolkitRecipeSweepTests` among them;
  - `python3 tools/context_budget_rerecord.py check --root .`, the `CLAUDE.md` context one-liner and `python3 tools/skill_payload_budget.py`;
  - `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy`.
- **After IMPL-2, IMPL-3, IMPL-4 and IMPL-6, in Agent 2, each card's checks after that card:**
  - the card's own cell, `OP-02`'s again after IMPL-6;
  - `tests.test_critical_paths` whole; the new staged class and its self-tests by name;
  - IMPL-2: `ExecutionPlanTierTests`, `tests.test_gate_reader_scope_contract` whole, the impl-guide reader classes by name, `python3 tools/skill_payload_budget.py` and the one-liner;
  - IMPL-3 and IMPL-4: the new `tests.test_report_preflight` class in both layouts, `tests.test_source_field_census` whole, the impl-verify and outcome-review reader classes by name, and the one-liner over each grown file;
  - ruff and mypy.
- **After IMPL-5 and IMPL-7, in Agent 3:**
  - IMPL-5: `OP-05`'s cell; `tests.test_pr_export` whole; the summary subcommand on its planted repository; `tests.test_lifecycle_path_census`, `tests.test_finding_prefix_census` and `tests.test_artifact_layout` whole; `LightweightContractTests` by name;
  - IMPL-7: `OP-07`'s cell and lead L7; `plan/leads/mandatory.cmd`; `tests.test_critical_paths` whole; `tests.test_context_packet` whole in both layouts; the new `tests.test_wave_driver` class by name in both layouts; the pin class by name; the reader classes of its Definition of Done by class name; `TerminalOnDemandDispatchTests.test_the_recorded_read_source_starts_inside_its_projected_sandbox` and `ReadSourceInterpreterTests` by name;
  - ruff and mypy.
- **Not in a worker:**
  - the whole suite;
  - `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_version_consistency` and `tests.test_project_context_contract`, each whole;
  - `tests.test_delivery_flow_e2e*`, `tests.test_report_content_contract*`, `tests.test_review_cycle_phase_contract*`, `tests.test_round_close*` and `tests.test_round_evidence*`, each whole;
  - `tests.test_wave_driver*` whole;
  - `python3 tools/context_budget_rerecord.py apply`, in any form;
  - `./install.sh`, any other repository, a real `claude` or `codex`, and any push or remote call.

  The whole-tree gate runs them.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them. If a sandbox cannot run a check, it is a pending check, and the final close runs it.

Runs and integration:
- **Records root.** This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close-round` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Wave 1's native `prepare` passes no executor choice. Waves 2 and 3's delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- **Before wave 1.** The coordinator records IMPL-1's decision and passes it through `prepare --decisions`.
- **Wave 1.** The run `c30-g423-w1` is prepared with `--cards IMPL-1` and closed by `close-round 1 c30-g423-w1`, under the integration owner `close-round` records.
- **Wave 2.** The delegated run `c30-g423-w2` is prepared with `--cards IMPL-2,IMPL-3,IMPL-4,IMPL-6` and closed by `close-round 2 c30-g423-w2`.
  - If an integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
  - If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- **Wave 3.** The delegated run `c30-g423-w3` is prepared with `--cards IMPL-5,IMPL-7` and closed by `close-round 3 c30-g423-w3 --final`.
- **Context.** The final close's `context` step re-records the four figures the delivery lines move (`## Open at planning`) and commits them, printing `context budget: apply OK; N files changed` with `N` at least 1. Its `apply` rewrites `CLAUDE.md`'s delivery figure, so `tests.test_project_context_contract` and `tests.test_version_consistency` run after it. If its own provenance then moves, the integration owner runs the second pass the `CLAUDE.md` gotcha names. Anything else stops the close for the coordinator.
- **Whole-tree gate.** The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, the layout-differential lane included. It runs under the host gate lock on a quiet host (`## Open at planning`), with `/usr/local/opt/node@22/bin` first on `PATH`.
- **Final readings.** `close-round --final` runs the cards' readings in its clean clone:
  - IMPL-1: `OP-01`'s command and lead L1;
  - IMPL-2: `OP-02`'s command;
  - IMPL-3: `OP-03`'s command;
  - IMPL-4: `OP-04`'s command;
  - IMPL-5: `OP-05`'s command;
  - IMPL-6: `OP-06`'s command;
  - IMPL-7: `OP-07`'s command and lead L7.
- **Report kit.** Run this round's `round_close.py report-kit` from this repository at the round's final integration commit. Pass `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-g423` and the run directories `records.noindex/c30-g423-w1`, `records.noindex/c30-g423-w2` and `records.noindex/c30-g423-w3`. The report records every card's readings, each grown `SKILL.md`'s byte count and one-liner value, the delivery family's live maximum and `plan/leads/mandatory.cmd`'s output.
- **Before the verifier.** With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`, with the `--integration-path`/`--integration-repair` pairs the final close's handover carries. The verifier re-runs the negative controls in its own scratch clone, and may re-run the planner's `plan/` readings, read-only. Its `IV-` rows carry `Class:` and the `First found by:` clause.
- **Release step.** Under `G-162` and `G-175` the coordinator releases once, after every card is verified. `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the release, after `CLAUDE.md`'s readers run.
- **Closing outcome,** at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md` re-runs `OP-01` to `OP-07`'s readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-8.

## Handoff
- Source: `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`
- Scope: `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-01`, `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-02`, `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-03`, `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-04`, `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05`, `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-06`, `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-07`
- State: `planned`
- Evidence: `uncommitted`; planned at `708fe8f9527c744e111f801cffaa4994bf1cbd34`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261201-2136.md`
