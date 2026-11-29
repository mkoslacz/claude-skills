# Implementation guide — consumer-chain end-to-end suite: the release gate drives the layout-`new` chain for base, target-IV replan and discharge with residue cards, and reverting 2403c9e9's resolver reddens it (OP-01); every cell of the 2 × 6 matrix runs to `cycle_complete` and `terminal` (OP-02); a consumer-reported defect adds its chain shape, and a reader refuses a newest release that skips it (OP-03)

**Toolkit version:** 16.12.52
**Source:** `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md`
**Generated:** 2026-11-29 23:25 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261129-2129-consumer-chain-e2e-impl-guide-20261129-2325-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261129-2129-consumer-chain-e2e-impl-guide-20261129-2325.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261129-2325.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the consumer-chain package from one root, `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md`. Its three findings become three cards in two agents:
- `OP-01` → IMPL-1: one artifact-root parameter on `DeliveryFlowFixture`, the `PYTHONPATH` filter in `run_toolkit_step`, the new `tests/test_consumer_chain_e2e.py` with `CHAIN_MATRIX`, its step census and `LayoutNewChainTests` for the layout-`new` base, target-IV replan and discharge-with-residue cells, through `launch-outcome` (`G-403` (1), (3), (12)).
- `OP-02` → IMPL-2: every one of the 12 cells (layouts `legacy` and `new` × six shapes) runs through outcome publication, `observe --outcome`, `resume --outcome` reading `cycle_complete` and `terminal`. The shapes `landed`, `decision-supplement` and `scoped-outcome` are added in both layouts, and the legacy `target-iv-replan` cell is added. `test_full_flow` and `test_discharged_partial` are extended in place, and the modules are sized by measurement (`G-403` (2), (4), (5), (6)).
- `OP-03` → IMPL-3: one sentence in the `CLAUDE.md` bullet that makes `tests/test_foreign_repo_gate.py` the end-to-end guard, and `unshaped_consumer_reports` with `NO_CHAIN_SHAPE` and a test applying it to the newest `CHANGELOG.md` section (`G-403` (7), (8)).

IMPL-1 is `high` because its triage line names a new shared mechanism the other two cards depend on: the fixture's artifact-root parameter, which every later cell runs on, and `CHAIN_MATRIX` with its census, which IMPL-2 extends and IMPL-3's reader reads. IMPL-2 and IMPL-3 are `standard`. Under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`, `standard` runs on Codex Luna and `high` stays with Claude. Neither demoting IMPL-1 nor promoting IMPL-2 and IMPL-3 is legal (`references/runtime-execution.md` Step 2), so IMPL-1 takes wave 1 alone and IMPL-2 and IMPL-3 share Agent 2 in wave 2.

The decisions are recorded in three places:
- `docs/audits/operator-decisions-20261129-1048-fix-classes-not-instances.md#G-391` holds Mateusz's answer "D8-C, potem A, potem B"; this package is A.
- The source's `G-DECISION` row holds the coordinator's continuous-mode defaults, register `G-403` (1) to (13), for his review.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10` sends economy and standard implementation to Codex Luna.

The floor is `medium`, all three findings are `medium`, and the source's own Handoff names this invocation.

D8-C reaches this planning too: every card's Definition of Done is checked on all its shapes. Each card carries a lead beside the source's reading. The matrix keeps the layout-`new` cell that the 2403c9e9 revert control reddens: `LayoutNewChainTests`' target-IV replan cell. The planner measured which route of that cell reaches the repaired site (deviation 1).

**One card needs a decision.** IMPL-2 carries the question of how the 150 s per-module bound binds. `G-403` (6) makes it a hard Definition-of-Done bullet, which `impl-guide/SKILL.md` forbids for a host-timing threshold. OP-02's own reading takes the maximum over every cell module, and `tests.test_delivery_flow_e2e_2`, which hosts the legacy `base` cell, already recorded 153.7 s at the 16.12.52 release gate before any extension. The coordinator answers it before wave 2 is prepared (`## Open at planning`).

The package stamp `2325` is the coordinator's: the parent cycle plan `docs/impl-guides/review-cycle-direct-change-20261129-2325.md` carries it, and the coordinator writes that plan after this guide. This planning run started after the coordinator's brief of 23:25 CET on 2026-11-29; its first reading ran at 23:31. The planner wrote this guide and its Goal doc off-tree, and ran the staged gate and plan admission in a shared clone.

`python3 references/finding_guard.py open --root .` at the planning base prints `open findings: 63 / 1906` (`plan/runs/open-base.txt`). `OP-01` to `OP-03` are among them, all `unplanned`. Each open ref's own finding row was matched against the subject's keywords with `plan/lineage.py`: `end-to-end`, `e2e`, `delivery_flow`, `delivery-flow`, `delivery flow`, `consumer chain`, `consumer-chain`, `consumer-reported`, `chain shape`, `chain test`, `CHAIN_MATRIX`, `test_foreign_repo_gate`, the layout-`new` spellings, `docs/plumbrule`, `run_toolkit_step`, `DeliveryFlowFixture`, `PLUMBRULE_E2E_STEP_LOG` and `G-391`. Three other open rows match, and only on `docs/plumbrule`:
- `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-04`, `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03` and `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02`.
- They concern the layout's writer side, not a chain suite. So no card carries an extra recurrence Source.

Before each finding became a card, its subject's lineage was walked through every finding row in `docs/audits/` and `docs/impl-guides/` with the same keywords: 75 hits (`plan/runs/lineage-all.txt`). The nearest lineage:
- `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md#OP-01` (16.6.0) created `tests/test_delivery_flow_e2e.py` in the legacy layout. Its closing outcome measured it `achieved`, so that cycle converged. Its `EFF-01` concerned `OP-03`'s lost 16.6.0 inputs and is closed.
- `docs/audits/pragmatic-review-report-v55.md#CR-02`, `-v64.md#CR-01`, `-v73.md#CR-05` and `-v88.md#CR-01` concerned the module's own temporary-directory placement, `setUpClass` and wall time. They are other subjects, and all are closed.
- `-v142.md`, `-v144.md`, `-v145.md` and `-v149.md` are the toolkit defects consumers hit. They were repaired as `tools/` and reader changes, and none added a chain shape (`E-03`).

The convergence gate:
- **`OP-01`, the layout-`new` chain.** No earlier card drove a chain in layout `new` (`E-04`, `E-06`). Attempted count 0.
- **`OP-02`, the chain tail and the three shapes.** No earlier card drove outcome publication, `--outcome`, `cycle_complete` or `terminal` as subprocesses (`E-14`). Attempted count 0.
- **`OP-03`, the add-a-shape rule.** No earlier finding asked a consumer repair to add a chain shape (`E-12`). Attempted count 0.

Neither arm fires. The paperwork gate does not fire either: every earlier cycle on the neighbouring subjects changed test or tool files.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row.

## Planning base and evidence

- **Base.** The planning base is `e743f232d24079797741ad62c51506ab190c57a2`, the source's commit. The source was read at `31639119`. `git diff --stat 31639119 e743f232` names ten paths: four lifecycle reports, `CHANGELOG.md`, `CLAUDE.md` (the `- Version:` line), `docs/current-state-history.md`, `references/inline-repair.md`, `tests/test_lifecycle_gate_dispatch.py`, `tools/lifecycle_gate_dispatch.py` and `version.txt`. Two of them are read by a card, and neither moves a source value:
  - `CLAUDE.md`'s bullet is unchanged.
  - The newest `CHANGELOG.md` section is now `16.12.52`, whose one report `v148` triggers no consumer reading.
  - Every source reading at the planning base prints the source's emission value (`plan/runs/readings-base.jsonl`).
- **Trees,** all `git clone --shared` clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/cce/`:
  - `pclone`, at the planning base. The staged gate and plan admission ran there over this guide and its Goal doc, staged. It is left in place.
  - `pbase`, at the planning base. Every base reading, the census and the first-pass probe ran there.
  - `pstand`, the planner's stand-in, on branch `standin` from the planning base. `6de76c91` amends the `CLAUDE.md` bullet (+319 B). `4e386fff` adds a minimal `tests/test_consumer_chain_e2e.py`: the names this guide specifies, five cells and no chains, plus the `PYTHONPATH` filter in `run_toolkit_step`. The stand-ins are planning evidence, not deliverables, and a writer may word and build everything differently.
  - `prevert`, the planning base with `git show 2403c9e9 -- tools/` reverse-applied (`tools/round_close.py`, `tools/round_evidence.py`, `tools/wave_driver.py`).
- **How the readings ran.** `plan/` below is this planner's folder in that `cce/` directory. Every command runs through `/bin/sh -c` from the tree's root, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`). `plan/readings.py` extracts each `Read how` command from the committed source report at `e743f232` and applies exactly the substitution its control declares. The leads are `plan/leads/L1.cmd`, `L2.cmd`, `L3.cmd` and their `-neg.cmd` controls, each one line. Logs are in `plan/runs/`. Every run exited 0.
- **The 2403c9e9 control at the planning base.** `OP-01`'s positive control, with `T` set to `tests.test_source_field_census.TargetIVReplanFirstPassTests.test_an_alias_source_resolves_the_physical_first_pass_feedback`, prints `{'layout_new_chain': 0, 'reverted_2403c9e9_resolver': 1}`. So the reverse patch still applies at the planning base: since `2403c9e9`, only `tools/lifecycle_gate_dispatch.py` changed under `tools/`.
- **Which route reaches the repaired site** (deviation 1; `plan/probe_firstpass.py`, `plan/runs/probe-firstpass.jsonl`). The probe builds the in-process replan fixture of `TargetIVReplanFirstPassTests` and moves `docs/impl-guides/` under `docs/plumbrule/`. It then calls `wave_driver.prepare` on the replan guide by two routes and two spellings of its `**Source:**` head, at the planning base and on `prevert`:
  - the explicit route (`--verification <head> --cards IMPL-1,IMPL-2`) prepares and writes the same redispatch row in all four runs;
  - the auto route (budget feedback `initial`, no `--verification`) with the physical spelling `docs/plumbrule/impl-guides/…` resolves the head in both trees;
  - the auto route with the canonical alias `docs/impl-guides/…`, the form `finding_guard open` prints, resolves the head at the planning base. On `prevert` it refuses `INNER_REDISPATCH: another guide cannot restart this cycle; require the admitted verification replan`.

  So a layout-`new` chain reddens on the revert only through the auto first pass of a replan whose Source spells its head in the canonical alias. That is the site `_initial_target_iv_feedback` repaired ("the Source may spell the head as either root's alias"). Every other reverted site is out of a chain's reach:
  - `round_close._continued_initial_attempt` serves an operator-granted continuation;
  - `round_evidence.measurement_correction_errors` reads a guide's inherited `## Measurement corrections` table;
  - `round_evidence.repair_measurement_corrections` kept a one-way `docs/` → `docs/plumbrule/` fallback before `2403c9e9`.

  Both resolved auto runs then refused `card subset names cards outside wave 1: ['IMPL-3']`: the auto route selects every card the guide declares (`round_evidence.card_sections`), so a replan guide prepared this way keeps all its cards in its first wave.
- **Timings,** from `~/.local/state/plumbrule/gate-timings.jsonl`, `depth` `full`, `jobs` 18:
  - at `caea7c62`: `tests.test_delivery_flow_e2e` 110.8 s (17 tests), `_2` 153.7 s (4), `_3` 83.0 s (2), `tests.test_foreign_repo_gate` 29.8 s (65);
  - at `575aac61`: `_2` 147.0 s over the same four tests.

  Run alone at the planning base on a quiet host (load 2.3), `DeliveryFlowSlowE2ETests.test_full_flow` took 33.9 s and `DeliveryFlowObservationE2ETests.test_discharged_partial` 21.6 s (`plan/runs/time-*.log`). Under the gate's load, one round to `launch-outcome` costs about 40–60 s; a two-round cell (replan, supplement, scoped outcome) costs about twice that, before the tail.
- **Census of readers.** Not the full suite.
  - `plan/classmap.py` and `plan/methodmap.py` walked every tracked `tests/*.py` with `ast`. They list the classes and methods that name `CLAUDE.md`, `CHANGELOG.md`, `test_delivery_flow_e2e`, `test_concurrent_test_run`, `test_consumer_chain` or the `test_*.py` glob. `plan/runs/corpus-sweep-ids.txt` lists all 92 `corpus-sweep` tests.
  - `plan/census.py` ran those 222 names in-process under an audit hook. The hook records every `open` of `CLAUDE.md`, `CHANGELOG.md`, `tests/test_delivery_flow_e2e*.py` and `tests/test_concurrent_test_run.py`, and every listing of `tests/`. Nothing failed (`plan/runs/census-base.log`, `census-base.json`). A read made by a child process is not observed.
  - Each card's Definition of Done names the classes measured opening its files, and the corpus sweeps among them. `tests.test_project_context_contract`'s classes opened no `CLAUDE.md` in-process, and are named on the coordinator's instruction.
- **The `CLAUDE.md` stand-in.** On `6de76c91`:
  - `OP-03`'s reading prints `'cited': True`, and its negative control prints `'cited': False`;
  - the 59 named `CLAUDE.md` reader entries, 105 tests, all pass (`plan/runs/census-standin-claude.log`);
  - the `CLAUDE.md` context one-liner prints `[]`.
- **Context and size.** At the planning base the `CLAUDE.md` context one-liner prints `[]` for `CLAUDE.md`, `tests/test_delivery_flow_e2e.py`, `_2.py`, `_3.py` and `tests/test_concurrent_test_run.py` (`plan/runs/context-oneliner.log`). This is unchanged from `E-11`: no card touches a mandatory-path file, so **no context re-record is owed**. `CLAUDE.md` is 73,908 B at the planning base. The source's sentence is about +200 B, and the stand-in's is +319 B.
- **The reader's targets, on the committed `CHANGELOG.md`** (`plan/standin_reader.py`, `plan/runs/standin-reader.log`). A stand-in of `G-403` (8)'s trigger reads:
  - `16.12.51` → `['docs/audits/pragmatic-review-report-v149.md']` with no cells, `[]` with layout-`new` cells citing v142, v144, v145 and v149;
  - `16.12.50` → `[]`;
  - `16.12.49` → `[…v145.md]`, then `[]` with those cells;
  - `16.12.47` → `[…v142.md]`;
  - `16.12.45` → `[…v139.md]`;
  - the newest section, `16.12.52` → `[]`;
  - an exemption with a reason removes v149, and a blank reason does not.
- **Version.** The toolkit read `16.12.52` from `version.txt` at the start of this run, and that is the version recorded above.
- **Whole-tree baseline.** `Ran 6164 tests in 209.9s across 125 modules (0 failed)`: `python3 tools/concurrent_test_run.py`, the 16.12.52 release gate at `caea7c62093a11f48477b772c337a4e8824c098e` on this host (125 timing records, 6,164 tests, every `returncode` 0). Later commits are the release commit and this source. They change gate inputs (`version.txt`, `CHANGELOG.md`, `CLAUDE.md`), so no run is reused. The round's own integrated whole-tree run, at its result commit, is its measurement. All three cards add tests, so the round's count rises.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261129-1048-fix-classes-not-instances.md#G-391`: A, "a consumer-chain end-to-end suite before release", after C.
- The source's `G-DECISION` row, register `G-403` (1) to (13): the coordinator's continuous-mode defaults, for Mateusz's review. (13) leaves the specification's P1, a seeded recall over the 17 consumer repairs, unpromoted.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline; `high` stays with Claude.
- The round bound 20: G-380's flat 10 (`docs/audits/operator-decisions-20261129-0007-flat-budget-amendment.md#G-380`) plus Mateusz's ten more, `docs/audits/operator-decisions-20261130-0019-d8a-budget-and-continuous-mode.md#G-404`.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. The new modules go to `tests/`, where `CLAUDE.md`'s structure keeps the suite. IMPL-1's Context says why no existing module holds the matrix.

**Deviations from the source, with reasons.** None narrows a requirement:
1. **The replan cell's Source spelling and first-pass route.** `OP-01` (b) asks for "a replan guide with `impl-guide`'s bare physical Source … and its first-pass `prepare … --verification … --cards`". `G-403` (3) writes guide Sources physically. Measured, that cell reads the same on the reverted tree, so `OP-01`'s own target `'reverted_2403c9e9_resolver': 1` (B-07) could never be reached (`## Planning base and evidence`). So IMPL-1's replan guide names its head bare, in the canonical alias, as `finding_guard open` prints it, and its first pass takes the auto route a consumer runs since 16.12.49. Its cards keep the physical spelling. The cell asserts that the auto pass bound the physical head and the wave's cards, which is what the explicit flags state. Both spellings are still written in one repository, as the specification's design says consumers wrote them. The requirement is kept, and the mechanism changes because the source's mechanism cannot reach its target.
2. **The census runs inside each cell's own run.** `OP-01` asks that "the census test runs each declared cell with `PLUMBRULE_E2E_STEP_LOG`". Run as a separate test, it would run all 12 cells a second time, about 12 × 40–100 s, against a 150 s per-module bound and a 360 module-second budget. So each declared cell runs under its own step log, and the fixture refuses that cell at its end when a declared step is missing. A cheap whole-tree census test refuses a matrix entry that does not resolve. The refusal the source asks for is kept for every declared cell.
3. **More shards than the source's `_2`/`_3`.** Measured costs put about two one-round cells, or one two-round cell, in a 150 s module under the gate's load. IMPL-2's Scope therefore names `tests/test_consumer_chain_e2e_2.py` to `_6.py`, created in order and only as many as measurement requires. A name it does not use is recorded under `## Deviations from plan`. The source left the layout to measurement ("Shard layout and names: decided by measurement").
4. **Leads beside the source's readings.** L1, L2 and L3 read shapes the cells do not reach. They add readings and change no source value.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **Two waves.**
   - IMPL-1 alone in wave 1, native Claude at `high`.
   - IMPL-3 then IMPL-2 in Agent 2, wave 2, delegated at `standard`. IMPL-3 goes first: it is small, it needs only IMPL-1's matrix, and a long or blocked IMPL-2 cannot strand it.
   - The extra wave boundary costs one serialization point and one gate pass. It is forced by the delegation scope, not by the tiers alone: one agent cannot carry both runtimes.
2. **The four wave relations, derived:**
   - Relation 1: no card records a byte count, payload size or headroom figure over another card's path. IMPL-2's module timings are its own modules' and the integration owner's run of record's.
   - Relation 2: IMPL-2 and IMPL-3 extend `tests/test_consumer_chain_e2e.py`, which IMPL-1 creates. The relation's reason is that a committed lifecycle artifact is immutable, and a test module is not one: a later wave extends it as ordinary code. They cannot share IMPL-1's agent anyway (choice 1). So wave 2 is ordered after wave 1 by dependency and file ownership.
   - Relation 3, derived by running the readers that write recorded values. No card moves a context figure (all `[]`), a byte fixture or a payload. `tests/test_concurrent_test_run.py`'s `SPLIT_SHARDS` moves only with IMPL-2's shards, and IMPL-2 owns that module. `tests.test_version_consistency` reads `CLAUDE.md`'s documented test names: IMPL-3's sentence names no `test_…` code span unless it is a defined test.
   - Relation 4: no card removes anything.
3. **No claim conflicts.** IMPL-1 claims the fixture's parameter, the filter, the matrix, the census and three cells. IMPL-2 claims the tail and nine cells. IMPL-3 claims the reader and the bullet. On the stand-in, every lead holds with the three cards' names together.
4. **A package hook beside the root.** v145's residue form needs one OP planned by three cards, and the base package plans each OP once. So the fixture takes one class-level package hook beside its one artifact-root parameter, defaulting to today's package. The layout stays a single parameter, and there is still one fixture (`G-403` (1)).
5. **Fixed step names.** `CHAIN_STEPS` spells the brief's 14 steps as `package`, `prepare`, `close-round`, `report`, `launch-verify`, `verify-publication`, `observe`, `resume`, `replan-prepare`, `launch-outcome`, `outcome-publication`, `observe-outcome`, `resume-cycle-complete` and `terminal`. `package` means `ledger-init` plus `package-preflight` (`C-03`), and `terminal` is spelled exactly as `OP-02`'s reading compares it. Fixing them makes L1 and L2 executable. `retain` stays outside the vocabulary: `test_delivery_flow_e2e` already drives it.
6. **The legacy discharge cell keeps its sole-card case.** `test_discharged_partial` drives a sole-planning-card discharge today. Extended into the residue form, it keeps that discharge on a second OP, so the chain loses no case (the Goal's integrity guardrail).
7. **Scope floor, derived.** Each Area cell's paths are covered:
   - `OP-01`'s names `tests/test_delivery_flow_e2e.py` and the new `tests/test_consumer_chain_e2e.py` (IMPL-1).
   - `OP-02`'s names `tests/test_consumer_chain_e2e.py` and its shards, `tests/test_delivery_flow_e2e_2.py` and `tests/test_delivery_flow_e2e_3.py` (IMPL-2). IMPL-2 also owns `tests/test_delivery_flow_e2e.py` for the chain tail its two legacy cells share.
   - `OP-03`'s names `CLAUDE.md` and `tests/test_consumer_chain_e2e.py` (IMPL-3).
   - Of the tracked `tests/*.py` that name a scoped path, `tests/test_concurrent_test_run.py` lists the shards by name, so it joins IMPL-2. `tests/test_lifecycle_gate_dispatch.py` and `tests/test_outcome_measurement_recovery_2.py` name `tests/test_delivery_flow_e2e*.py` without asserting their bytes, so they are readers, not scope.
8. **Gate reader.** No card scopes a module `GATE_COMMANDS` runs as a `markdown-*` reader, so no card carries `**Gate reader:**`.
9. **Whole-tree readers, named.** Each Definition of Done names every reader class the census measured opening its files, and the corpus sweeps whose live subject holds them. New tests compare exact values with `assertEqual`, and a text-presence assertion on `CLAUDE.md` declares `PROSE_CONTRACT_SUBJECT` (`CLAUDE.md`, gotcha "A behavioural test that reads fixture text is still checked as prose").
10. **Self-application.** This cycle's own release gate runs the new suite. The first consumer-reported defect after this release is the next cycle's evidence, not a closing criterion (the source's note under `## Expected effects`).

Source assumptions carried into the cards:
- `A-01`: the terminal step can take a fixture owner verdict. `tests.test_terminal_owner.TerminalOwnerTests.claude_fixture` shows an account-free CLI protocol fixture can stand in for the owner. If a subprocess chain cannot admit one, the cell ends at the named admission boundary (`G-403` (4)).
- `A-02`: about 40 s per chain under gate load. It is measured here at 40–60 s per round, so the 360 module-second budget will most likely be exceeded. Under `G-403` (6), the excess is recorded and raised, never cured by dropping a shape.

## Open at planning

- **IMPL-2's decision.** Answered A, `docs/audits/operator-decisions-20261130-0019-d8a-budget-and-continuous-mode.md#G-406` (coordinator default for Mateusz's review): 150 s is a sizing rule, not a DoD threshold.
- **The executor act's invocation.** `X-10` binds `claude-code:04987605-2793-42c9-8947-388e1b544925`, and this planning run's environment carries that session id. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act, or runs Agent 2 natively at its tier.
- **The round bound.** 20: `docs/audits/operator-decisions-20261130-0019-d8a-budget-and-continuous-mode.md#G-404` adds Mateusz's ten rounds to `G-380`'s flat 10; the parent plan's `**Budget decision:**` carries both.
- **No context re-record is owed.** If a writer's text reaches a mandatory-path file anyway, the integration owner runs the two-pass re-record, and the writer records the move.
- **The budget.** The added module-seconds are recorded in the implementation report against 360 s and raised to the coordinator when over. No shape is dropped.
- **The final close's readings are long.**
  - `OP-01`'s cell runs `LayoutNewChainTests` twice, at the head and in a reverted clone.
  - `OP-02`'s cell runs all 12 cells in one `unittest` process, and reads `~/.local/state/plumbrule/gate-timings.jsonl` for the result commit. So it needs the round's integrated whole-tree run at that commit on this host first: `close-round --final` runs `target-gate` before `readings`.
  - Each reading has its own 1,800 s bound.
- **A toolkit defect the suite exposes** stops its card `blocked`, naming it (`G-403` (9)). The coordinator routes it through the P1 pragmatic-review route, and the cell lands after the repair. The writer does not repair `tools/` inside these cards.
- **The P1 targeted gate.** Since 16.12.52, a P1 commit that stages a non-`.py` path outside `docs/`, such as `CLAUDE.md`, runs every test module. Writers never commit, so this binds only the integration owner.
- **Delegated sandboxes.** The chain cells start `git` and Python children under the worktree's scratch root. A check the sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure, and the final close runs it.
- **A gate under load.** At the baseline, the slowest modules of the whole-tree gate on this host were `tests.test_terminal_owner` (180 s) and `tests.test_wave_driver_2` (173 s), at `jobs` 18. A timeout or error under load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- **The release step.** `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change once, after every card is verified and `CLAUDE.md`'s readers run (`G-162`, `G-175`). The release's own `CHANGELOG.md` section then becomes the newest section IMPL-3's test reads. That section links this package's operator-findings source, which carries no Scope, Subject or Trigger bullet, so it adds no report. No card adds a skill, so `./install.sh` links nothing new.
- **Evidence retention.** Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. Its `cce/` folder holds this guide's planning evidence, the stand-ins and the probe the verifier may re-run.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 60 refs `finding_guard.py open` lists at the planning base;
- the specification's P1, a seeded recall over the 17 consumer repairs, not promoted (`G-403` (13));
- any `tools/` repair the suite exposes (`G-403` (9));
- sharding or re-pricing a module that holds no matrix cell, and retroactive sweeps of older `CHANGELOG.md` sections;
- any byte of a `SKILL.md`, `references/finding-class.md`, `references/gate-depth.md` or `tools/gate_depth.py`;
- a `gate_scope` declaration on the new modules (`G-403` (5));
- reading a consumer repository, and a real `claude` or `codex`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-01` | The release gate, `python3 tools/concurrent_test_run.py` at depth `full` (by absence), runs `tests/test_consumer_chain_e2e.py`. `LayoutNewChainTests` starts `tools/round_close.py`, `tools/wave_driver.py` and `tools/lifecycle_gate_dispatch.py` as subprocesses on a synthetic layout-`new` repository, through `run_toolkit_step` with the toolkit root out of `PYTHONPATH`: `package-preflight` and `ledger-init`, prepare, close-round, the report route and its staged gate, launch-verify, verify publication, observe, resume, the replan guide's dispatcher commit and its auto first pass, launch-outcome. IMPL-1, Agent 1 | `OP-01`'s reading; lead L1; the census tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-02` | The same runner runs every module holding a `CHAIN_MATRIX` cell. Each cell drives the tail: `round_close.py report` with an outcome role, `observe --outcome`, `resume --outcome` reading `cycle_complete: true`, and `round_close.py terminal` with `--collect`. IMPL-2, Agent 2 | `OP-02`'s reading after the run of record; lead L2 | Orchestrator integration owner, whose run of record writes the timing log `OP-02` reads |
| `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-03` | A session reads the amended `CLAUDE.md` bullet when a consumer-reported defect is repaired. The release gate runs the test that applies `unshaped_consumer_reports` to the newest `CHANGELOG.md` section. IMPL-3, Agent 2 | `OP-03`'s reading; lead L3 | Orchestrator integration owner; the release step writes the newest section after verification |

No test or reading opens another repository: every repository is synthetic, under `evidence_retention.provision_kind(ROOT, "scratch")` or a temporary directory the test deletes.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One artifact-root parameter on `DeliveryFlowFixture` (`docs/` or `docs/plumbrule/`), deriving every fixture path, beside a package hook | IMPL-1 | `tests/test_delivery_flow_e2e.py` | IMPL-1, IMPL-2 |
| Every toolkit child started with an explicit environment, the toolkit root removed from `PYTHONPATH` | IMPL-1 | `tests/test_delivery_flow_e2e.py` `run_toolkit_step` | every end-to-end module |
| `CHAIN_MATRIX` of `(layout, shape, steps, module, test, provenance)` cells over `CHAIN_STEPS`, with an in-run step census and a static matrix census | IMPL-1 | `tests/test_consumer_chain_e2e.py` | IMPL-2 (nine cells), IMPL-3 (provenance) |
| The chain tail: outcome publication, `observe --outcome`, `resume --outcome` to `cycle_complete`, and `terminal` through an account-free owner fixture | IMPL-2 | `tests/test_delivery_flow_e2e.py` (fixture) | all 12 cells |
| `unshaped_consumer_reports` over the newest `CHANGELOG.md` section, with `NO_CHAIN_SHAPE` | IMPL-3 | `tests/test_consumer_chain_e2e.py` | the newest-section test; the `CLAUDE.md` bullet |

**Note:** IMPL-1 creates the parameter, the filter, the matrix and the census in wave 1, before IMPL-2 and IMPL-3 extend them in wave 2.

## Cards

### IMPL-1: one artifact-root parameter and the `PYTHONPATH` filter on the chain fixture; `LayoutNewChainTests` drives the layout-`new` base, target-IV replan and discharge-with-residue cells through `launch-outcome`; `CHAIN_MATRIX` and its census declare them; reverting 2403c9e9's resolver reddens the class

**Source:** `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — layout-new chain foundation
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 6164 tests in 209.9s across 125 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `caea7c62093a11f48477b772c337a4e8824c098e` on this host by the 16.12.52 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_delivery_flow_e2e` 110.8 s (17 tests), `tests.test_delivery_flow_e2e_2` 153.7 s (4 tests), `tests.test_delivery_flow_e2e_3` 83.0 s (2 tests), `tests.test_foreign_repo_gate` 29.8 s (65 tests), `tests.test_source_field_census` 13.3 s (21 tests), `tests.test_measurement_corrections` 9.1 s (22 tests), `tests.test_lightweight_contract` 12.4 s (130 tests), `tests.test_gate_reader_scope_contract` 2.7 s (23 tests), `tests.test_falsifiable_card_contract` 5.4 s (231 tests), `tests.test_lifecycle_gate_dispatch` 54.1 s (125 tests), `tests.test_concurrent_test_run` 2.4 s (54 tests), `tests.test_version_consistency` 0.4 s (32 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

The chain suite drives the real CLIs in the legacy layout only (`E-04`, `E-05`). It commits its guide by plain `git commit`, and no card cites a CR, LCR or IV (`E-13`). So reverting 2403c9e9's `tools/` hunks leaves all 88 chain tests green, while 2403c9e9's own in-process regressions redden (`E-07`). Three consumer repairs in two days landed here first:
- v142 (16.12.47): canonical package facts in layout `new`;
- v144 and v145 (16.12.49): a bare-Source replan's first wave, and a discharge naming partial and failed residue cards;
- v149 (16.12.51): the layout-`new` staged gate for a CR, LCR or IV citation (`E-03`, `E-09`).

`DeliveryFlowFixture` hard-codes the module constants `SOURCE`, `GUIDE`, `GOAL` and `PLAN` under `docs/audits/` and `docs/impl-guides/`. `run_toolkit_step` passes `env=None`, so each child inherits the runner's `PYTHONPATH` (`E-05`). The planner measured which route of the replan cell reaches the site 2403c9e9 repaired in `tools/wave_driver.py`: only the auto first pass of a replan whose Source spells its head in the canonical alias (deviation 1). No existing module can hold the matrix. The four end-to-end modules are each near their timing (`_2` 153.7 s at the baseline), and the source names `tests/test_consumer_chain_e2e.py` with the fixture reached by attribute (`G-403` (1)).

#### Reading at guide time

`docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-01` — Read how: `python3 -c "import subprocess as s,sys,tempfile,os,shutil;d=tempfile.mkdtemp();w=os.path.join(d,'w');T='tests.test_consumer_chain_e2e.LayoutNewChainTests';r=lambda c:s.run([sys.executable,'-m','unittest',T],cwd=c,capture_output=True).returncode;s.run(['git','clone','--shared','--quiet','.',w]);p=s.run(['git','-C',w,'show','2403c9e9','--','tools/'],capture_output=True,text=True).stdout;a=s.run(['git','-C',w,'apply','-R'],input=p,text=True,capture_output=True).returncode;print({'layout_new_chain':r('.'),'reverted_2403c9e9_resolver':r(w) if a==0 else 'apply-refused'});shutil.rmtree(d)"` — from the toolkit root; both values are exact structural readings (process exit statuses); positive control: the same command with T set to `tests.test_source_field_census.TargetIVReplanFirstPassTests.test_an_alias_source_resolves_the_physical_first_pass_feedback`, 2403c9e9's in-process layout-`new` regression → {'layout_new_chain': 0, 'reverted_2403c9e9_resolver': 1}, at `31639119` (E-16)

Value at emission: {'layout_new_chain': 1, 'reverted_2403c9e9_resolver': 1} at `31639119` (the class does not exist); target: {'layout_new_chain': 0, 'reverted_2403c9e9_resolver': 1}. A non-zero second value is the control showing that reverting the resolver reddens the layout-`new` chain; `apply-refused` is no pass

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. `reverted_2403c9e9_resolver` reads 1 at the planning base because the class is absent, and 1 at the target because the revert reddens it. The tree that reads 0 is a layout-`new` chain that never reaches the repaired site: the explicit first-pass route, or a physical Source (deviation 1). This lead reads the shapes the cell does not reach, and the final close runs it too:

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys,os,importlib,importlib.util as u,subprocess as sp;from pathlib import Path;from unittest import mock;sys.path.insert(0,'.');d=importlib.import_module('tests.test_delivery_flow_e2e');B='tests.test_consumer_chain_e2e';m=importlib.import_module(B) if u.find_spec(B) else None;R=str(d.ROOT.resolve());K='/plan/keep';seen=[];f=lambda *a,**k:(seen.append(k.get('env')),sp.CompletedProcess(a[0],0,'{}',''))[1];os.environ['PYTHONPATH']=os.pathsep.join([R,K]);p=mock.patch.object(d.subprocess,'run',f);p.start();d.run_toolkit_step(None,'lead','inherited','round_close.py',['--help'],cwd=Path('.'));d.run_toolkit_step(None,'lead','explicit','round_close.py',['--help'],cwd=Path('.'),environment={'PYTHONPATH':R+os.pathsep+K,'LEAD':'1'});p.stop();E=lambda e:[str(Path(x).resolve()) for x in (e or {}).get('PYTHONPATH','').split(os.pathsep) if x];ok=lambda e,extra:e is not None and R not in E(e) and str(Path(K).resolve()) in E(e) and all(e.get(a)==b for a,b in extra);C=tuple(getattr(m,'CHAIN_MATRIX',None) or ()) if m else ();cell=next((c for c in C if (c.layout,c.shape)==('new','target-iv-replan')),None);cs=getattr(m,'chain_step_census',None) if m else None;md=getattr(m,'chain_matrix_defects',None) if m else None;print({'pythonpath_filtered':[ok(seen[0],()),ok(seen[1],(('LEAD','1'),))],'revert_cell':(cell.module,cell.test.split('.')[0]) if cell else 'absent','new_provenance':sorted(v for v in ('v142','v144','v145','v149') if any('pragmatic-review-report-'+v+'.md' in r for c in C if c.layout=='new' for r in c.provenance)),'census_missing':(cs(cell,list(cell.steps[:-1])),cs(cell,list(cell.steps))) if cs and cell else 'absent','matrix_defects':(md(C),bool(md(C+C[:1]))) if md and C else 'absent'})"`. It prints five keys:
- `pythonpath_filtered`: whether `run_toolkit_step` hands a child a `PYTHONPATH` without the toolkit root, resolved on both sides, and with every other entry kept, for the inherited and for an explicit environment. `subprocess.run` is replaced in-process, so no child starts.
- `revert_cell`: the module and class of the `('new', 'target-iv-replan')` cell.
- `new_provenance`: which of v142, v144, v145 and v149 a layout-`new` cell cites.
- `census_missing`: `chain_step_census` over that cell's steps without its last one, then with all of them.
- `matrix_defects`: `chain_matrix_defects` over the live matrix, then whether it finds a defect in the matrix with its first cell repeated.

proxy: `new_provenance` reads each report's file name as a substring of the cells' provenance refs; negative control: the same command with `('legacy','base')` in place of `('new','target-iv-replan')` (`plan/leads/L1-neg.cmd`) → `'revert_cell': ('tests.test_delivery_flow_e2e_2', 'DeliveryFlowSlowE2ETests')` on the stand-in `4e386fff`; unreached: {pythonpath_filtered, new_provenance, census_missing, matrix_defects}.

Re-run at the planning base `e743f232`:
- the cell prints its emission value `{'layout_new_chain': 1, 'reverted_2403c9e9_resolver': 1}`, exit 0, so the reverse patch applies. Its positive control prints `{'layout_new_chain': 0, 'reverted_2403c9e9_resolver': 1}`;
- the lead prints `{'pythonpath_filtered': [False, False], 'revert_cell': 'absent', 'new_provenance': [], 'census_missing': 'absent', 'matrix_defects': 'absent'}`;
- on the stand-in `4e386fff` it prints `{'pythonpath_filtered': [True, True], 'revert_cell': ('tests.test_consumer_chain_e2e', 'LayoutNewChainTests'), 'new_provenance': ['v142', 'v144', 'v145', 'v149'], 'census_missing': (['terminal'], []), 'matrix_defects': ([], True)}`. Its negative control prints the value above.

#### What to do

1. **One artifact-root parameter** in `tests/test_delivery_flow_e2e.py`:
   - `DeliveryFlowFixture` gains one class-level artifact root, `docs/` by default and `docs/plumbrule/` for layout `new`. The class's source, guide, goal-doc and plan paths derive from it, and every fixture helper reads the class's paths, never the module constants.
   - Keep `SOURCE`, `GUIDE`, `GOAL` and `PLAN` as the legacy values the `_2` and `_3` shards import.
   - Keep `test_an_unadmitted_writer_recovery_reaches_an_admitted_verifier_launch`'s guide redirection working. It patches the module-level `GUIDE` today, so its helpers must still read the redirected path.
   - A shape whose card graph differs supplies its package through one class-level package hook beside the root, defaulting to today's two-card package (choice 4). Add no second fixture class and no copied `setUpClass`.
2. **The `PYTHONPATH` filter** in `run_toolkit_step`: every child gets an explicit environment, the given one or the inherited one. Each `PYTHONPATH` entry that resolves to the toolkit root is removed, and every other entry and variable is kept (`G-403` (12)). The existing modules gain it unchanged.
3. **Layout-`new` spellings** (`G-403` (3), `E-09`):
   - package facts carry canonical `docs/audits/…` refs in `target_findings`, `target_open_refs` and `global_open_set` (v142);
   - guide and card Sources carry the physical `docs/plumbrule/…` path (v149);
   - the target-IV replan guide's own `**Source:**` names its head bare, in the canonical alias (deviation 1).
4. **`tests/test_consumer_chain_e2e.py`** (new), reaching the fixture through `tests.test_delivery_flow_e2e` by attribute, never importing a TestCase by name:
   - `CHAIN_STEPS`, the 14 step names of choice 5, in that order.
   - `CHAIN_MATRIX`, a tuple of cells with the attributes `layout` (`'legacy'` or `'new'`), `shape`, `steps` (`CHAIN_STEPS` names), `module` (dotted, as the timing log names it), `test` (`Class.method`, loadable as `module + '.' + test`) and `provenance` (exact refs, `path` or `path#ID`).
   - This card declares four cells: the three layout-`new` cells below, and the legacy `base` cell as it stands, `tests.test_delivery_flow_e2e_2` / `DeliveryFlowSlowE2ETests.test_full_flow`. Each ends at `launch-outcome`, which IMPL-2 extends.
   - The layout-`new` cells cite v142, v144, v145 and v149 as provenance between them, with v149 on the replan cell.
5. **`LayoutNewChainTests(DeliveryFlowFixture)`** at root `docs/plumbrule/` drives three cells through `run_toolkit_step`:
   - **(a) `base`:** canonical package facts through `round_close.py package-preflight`, then `ledger-init`; then prepare, close-round, the report route (`round_close.py report`, which runs the staged gate), launch-verify, verify publication, observe, resume `verify clean`, launch-outcome.
   - **(b) `target-iv-replan`:**
     - a package whose card cites a CR in a synthetic code-review report. Its `CR-` row carries a `Class:` clause (`references/finding-class.md`), and so does every fixture `IV-` row;
     - round 1 ends with a verification carrying a target `IV-` on a `partial` card, then observe, and resume's replan refusal;
     - a replan guide whose Source is the bare canonical alias of that verification, whose cards cite the IV physically and all sit in wave 1, committed through `tools/lifecycle_gate_dispatch.py --execute --then-commit`. The staged gate reads it in its `guide-goal-plan` role, and a foreign target carries no boundary that would skip a guide reader. So it carries what a real guide carries: the guide-level rows, cards with `**Wave:**`, `**Reasoning tier:**` and a Scope section, a wave table matching its agent lines, and a Handoff;
     - its first pass, `prepare <replan> 1 <base> --execution-budget <request>` with feedback `initial`, and no `--verification` or `--cards`;
     - the cell asserts the prepared first pass bound the physical verification head and every replan card;
     - then close-round, the report route, launch-verify, verify publication, observe, resume `verify clean` on the replan, and launch-outcome.
   - **(c) `discharge-residue`:** through the package hook, one OP planned by three cards. Verification records them `verified`, `partial` and `failed`. A committed `discharged` row's Convergence evidence names the verified card and both residue cards (v145). Then observe, resume `verify clean` with an empty dirty set, and launch-outcome.
6. **The census.** Map log records to steps with:
   - `logged_chain_steps(records)`: step-log records, as `run_toolkit_step` writes them, mapped to `CHAIN_STEPS` names by script and subcommand. `package` needs both `ledger-init` and `package-preflight`. A verification is told from an implementation report by the role it publishes. `observe` and `resume` with `--outcome` map to `observe-outcome` and `resume-cycle-complete`.
   - `chain_step_census(cell, logged)`: the cell's declared steps absent from `logged`.
   - `chain_matrix_defects(cells)`: a module or test that does not resolve, a step outside `CHAIN_STEPS`, a repeated `(layout, shape)`, and a class that does not run the self-check.

   Wire the self-check:
   - the fixture sets a step log per class, for `setUpClass` steps, and per test;
   - at the end of every test that `CHAIN_MATRIX` declares, it refuses when `chain_step_census` over the union of both logs is non-empty, naming the cell and the step;
   - it leaves other tests alone.

   A whole-tree census test asserts `chain_matrix_defects(CHAIN_MATRIX) == []`. Negative-control tests feed the census a log missing one declared step and a matrix with a repeated cell.

Reuse:
- the replan first-pass fixture and the alias spelling: `grep -n "class TargetIVReplanFirstPassTests" tests/test_source_field_census.py` → hit, line 828. The probe `plan/probe_firstpass.py` is evidence a writer may read.
- the discharge rows: `grep -n "def test_discharged_partial" tests/test_delivery_flow_e2e_3.py` → hit, line 25. Residue rows: `grep -n "def test_a_discharged_row_closes_a_finding_whose_residue_cannot_converge" tests/test_finding_guard_2.py` → hit, line 3334.
- the IV-bearing verification facts: `grep -n "def _mid_round_observation" tests/test_delivery_flow_e2e.py` → hit.
- the step log: `grep -n "PLUMBRULE_E2E_STEP_LOG" tests/test_delivery_flow_e2e.py` → hit, inside `run_toolkit_step`.

Run each cell by name, never a module of several hundred seconds whole. A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/test_delivery_flow_e2e.py`
- New files: `tests/test_consumer_chain_e2e.py`
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints at the round's result commit exactly `{'layout_new_chain': 0, 'reverted_2403c9e9_resolver': 1}`, where the planning base prints `{'layout_new_chain': 1, 'reverted_2403c9e9_resolver': 1}`. `apply-refused` is no pass. Its positive control prints `{'layout_new_chain': 0, 'reverted_2403c9e9_resolver': 1}`.
- [ ] Lead L1 prints at the round's result commit:
  - `'pythonpath_filtered': [True, True]`;
  - `'revert_cell': ('tests.test_consumer_chain_e2e', 'LayoutNewChainTests')`;
  - `'new_provenance': ['v142', 'v144', 'v145', 'v149']`;
  - `census_missing` equal to the replan cell's last step in a one-item list, then `[]`;
  - `'matrix_defects': ([], True)`.

  The planning base prints the value under `#### Reading at guide time`. Its negative control prints `'revert_cell': ('tests.test_delivery_flow_e2e_2', 'DeliveryFlowSlowE2ETests')`.
- [ ] On a disposable clone of the result commit with `git show 2403c9e9 -- tools/` reverse-applied, `LayoutNewChainTests`' replan cell fails at its first-pass prepare, and the layout-`new` base and discharge cells pass, wherever IMPL-2's sizing puts them. So the failure is the repaired site's, not an unrelated step's.
- [ ] Every cell's own assertions hold:
  - **(a):** `package-preflight` and `ledger-init` admit canonical facts.
  - **(b):** the first pass binds the physical head and every replan card. The replan guide's dispatcher commit exits 0. Resume follows the replan to `verify clean`.
  - **(c):** resume's dirty set is empty after the discharge, and the row's Convergence evidence names three cards.
- [ ] The census:
  - refuses a declared cell whose log misses one declared step, naming the cell and the step;
  - counts a `setUpClass` step for every cell of its class;
  - counts `package` only when both `ledger-init` and `package-preflight` are logged;
  - finds a repeated `(layout, shape)` in a synthetic matrix.
- [ ] `tests.test_delivery_flow_e2e`, `tests.test_delivery_flow_e2e_2`, `tests.test_delivery_flow_e2e_3` and `tests.test_foreign_repo_gate` pass at the round's result commit with the filter, with every test they carry at the planning base. `tests.test_source_field_census.TargetIVReplanFirstPassTests` and `tests.test_measurement_corrections.MeasurementCorrectionTests` pass.
- [ ] `tests/test_consumer_chain_e2e.py` declares no `gate_scope`. `tools.gate_depth.members_for_depth('full', root)` includes it, and the `wave` membership does not. No card commit changes `references/gate-depth.md` or `tools/gate_depth.py`.
- [ ] No test reads another repository:
  - every repository it builds lies under `evidence_retention.provision_kind(ROOT, "scratch")` or a temporary directory it deletes;
  - `git grep -n "/Users/" -- tests/test_consumer_chain_e2e.py tests/test_delivery_flow_e2e.py` prints nothing.
- [ ] The whole-tree readers measured to open the card's files pass at the round's result commit:
  - `tests.test_lightweight_contract`: `ProseAssertionSubjectTests`;
  - `tests.test_gate_reader_scope_contract`: `MisdeclaredCorpusSweepTests`;
  - `tests.test_falsifiable_card_contract`: `LifecycleGlobSelectorSweepTests`;
  - `tests.test_lifecycle_gate_dispatch`: `TargetedGateModuleSelectionTests`, `CycleStateHookTests.test_the_targeted_selection_reaches_the_reader_each_measured_fix_broke`;
  - `tests.test_concurrent_test_run`: `SplitShardCollectionTests`;
  - `tests.test_probe_runner`: `InProcessCommandLineTests.test_a_refusal_renders_its_reason_in_the_table_and_returns_one`;
  - `tests.test_version_consistency`: `VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`;
  - `tests.test_gate_scope`: `DiscoveryTests`.
- [ ] The corpus sweeps whose live subject holds the card's files pass at the round's result commit:
  - `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] `python3 -m ruff format --check tests/test_delivery_flow_e2e.py tests/test_consumer_chain_e2e.py`, `python3 -m ruff check tests/test_delivery_flow_e2e.py tests/test_consumer_chain_e2e.py` and `python3 -m mypy` exit 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A child launched with an explicit `environment` that carries the toolkit root in `PYTHONPATH` loses that entry and keeps every other entry and variable. The lead's second `pythonpath_filtered` item is that claim.
- A `PYTHONPATH` entry spelled through `/var/…`, while the toolkit root resolves under `/private/var/…`, is still recognized as the root, because both sides are resolved.
- The auto first pass refuses a card outside the prepared wave. So every replan card sits in wave 1: measured, `card subset names cards outside wave 1: ['IMPL-3']`.
- On the reverted tree, the replan cell fails at the first-pass prepare, measured as `INNER_REDISPATCH: another guide cannot restart this cycle; require the admitted verification replan`. It never fails later or at an unrelated step.
- A synthetic `CR-` or `IV-` row without its `Class:` clause makes the staged gate refuse the guide or report that cites it. Every fixture row carries one.
- A dispatcher refusal of a well-formed fixture guide or report is a toolkit defect the suite exposes (`G-403` (9)). It is never a reason to commit that artifact by plain `git commit`, the gap `E-13` measured.
- Under `test_an_unadmitted_writer_recovery_reaches_an_admitted_verifier_launch`, the patched module-level `GUIDE` still redirects every helper that test calls. Its assertions are unchanged.
- A lifecycle path committed through a call named `git` is a variable, or a plain literal preceded by a literal `write_text` body. It is never an f-string or a `+`-built value whose literal fragment starts `docs/audits/`, `docs/cycle-state/` or `docs/impl-guides/`, which `LifecycleFixtureRoleTests` fails by name.
- A test that is not in `CHAIN_MATRIX` runs no census, even under a class that declares cells.
- `test_helper_fails_without_logging_a_nonzero_toolkit_step` sets and restores `PLUMBRULE_E2E_STEP_LOG` itself. The fixture's per-test log does not change that outcome.
- Not testable inside the cycle, and why: whether the next consumer-reported defect lands in a chain shape first is evidence for later releases (the source's note under `## Expected effects`).

#### Test scenarios
- **Unit:** with `PYTHONPATH` set to the toolkit root and `/plan/keep`, the child environment `run_toolkit_step` builds holds `/plan/keep` and not the root, for `environment=None` and for an explicit dictionary. Returning the old `env=environment` fails both.
- **Unit:** `chain_step_census` over a log missing `observe` returns `['observe']`. A log with `ledger-init` and no `package-preflight` leaves `package` missing.
- **Integration:** `LayoutNewChainTests` passes at the result commit and fails on the reverted clone at the replan cell's first pass, `OP-01`'s reading.
- **Integration:** the four existing end-to-end modules pass under the filter, and their step logs still carry every step they logged at the planning base.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3

### IMPL-2: every cell of the 2 × 6 matrix runs through outcome publication, `observe --outcome`, `resume --outcome` to `cycle_complete` and `terminal`; `landed`, `decision-supplement` and `scoped-outcome` in both layouts, and the legacy replan cell; `test_full_flow` and `test_discharged_partial` extended in place; modules sized by measurement

**Source:** `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — full matrix and the add-a-shape rule
**Wave:** 2
**Reasoning tier:** standard
**Decision needed:** How does the 150 s per-module bound bind this round? `G-403` (6) makes "each module ≤150 s in the full gate's timing log" a hard Definition-of-Done bullet, but `impl-guide/SKILL.md` forbids a host-timing threshold as a DoD bullet: this host recorded `tests.test_delivery_flow_e2e_2` at 147.0 s at `575aac61` and 153.7 s at `caea7c62`, two release gates at 18 jobs over the same four tests. And `OP-02`'s own reading takes the maximum over every cell module, including `tests.test_delivery_flow_e2e_2`, which holds the legacy `base` cell `test_full_flow` and already recorded 153.7 s before any extension, while `C-04` and the source's Execution preview put sharding existing modules out of scope. **A (recommended):** 150 s is a sizing rule, not a DoD threshold. Every module holding a matrix cell is split by TestCase until its recorded time at the integrated run is at most 150 s. That includes `tests.test_delivery_flow_e2e_2`, whose three other tests move verbatim to `tests/test_delivery_flow_e2e_4.py` so `test_full_flow` keeps its module and class. It also includes `tests.test_consumer_chain_e2e`, whose base and discharge cells may then move to a sibling class in a shard, while the replan cell stays in `LayoutNewChainTests`, which `OP-01`'s reading runs. The DoD binds the module set, each module's test count, exit 0 and no `Failing records:`. The implementation report records `max_module_seconds` and `added_module_seconds` against 150 s and 360 s, and `OP-02`'s expected effect stays the closing criterion, so a module recorded above 150 s at the closing head emits an `EFF`. Cost: one more shard of existing tests, and `OP-01`'s three-shape class may hold only the replan cell. **B:** keep `G-403` (6) literally, with `max_module_seconds` ≤ 150 from the run of record as a DoD bullet and the same splits. Cost: the card's verdict can flip on host load alone. **C:** bind 150 s to new modules only (`C-04`) and leave `tests.test_delivery_flow_e2e_2` unsplit. Cost: `OP-02`'s reading still includes that module, so its target cannot be reached, and `OP-02` stays open unless a new finding amends the reading.
**Test baseline:** `Ran 6164 tests in 209.9s across 125 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `caea7c62093a11f48477b772c337a4e8824c098e` on this host by the 16.12.52 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_delivery_flow_e2e` 110.8 s (17 tests), `tests.test_delivery_flow_e2e_2` 153.7 s (4 tests), `tests.test_delivery_flow_e2e_3` 83.0 s (2 tests), `tests.test_concurrent_test_run` 2.4 s (54 tests), `tests.test_lightweight_contract` 12.4 s (130 tests), `tests.test_gate_reader_scope_contract` 2.7 s (23 tests), `tests.test_falsifiable_card_contract` 5.4 s (231 tests), `tests.test_lifecycle_gate_dispatch` 54.1 s (125 tests), `tests.test_terminal_owner` 180.2 s (47 tests), `tests.test_version_consistency` 0.4 s (32 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

No chain test passes `launch-outcome`. Outcome publication, the O(n) `observe --outcome`, `resume --outcome` to `cycle_complete` and `terminal` exist only in-process: `tests/test_round_close.py`'s `drive`, `tests/test_round_close_outcome_resume.py`, `tests/test_resume_closures.py` and `tests/test_terminal_owner*.py` (`E-04`, `E-14`). Consumers hit those steps: v119, v122, v123, v127, v132–v135 (`E-03`). No chain test drives the shapes `landed`, decision supplement or scoped outcome in either layout (`E-04`). After IMPL-1, the matrix holds four cells ending at `launch-outcome`. Of the two legacy cells the source names, `test_full_flow` sits in `tests/test_delivery_flow_e2e_2.py`. That module recorded 153.7 s at the 16.12.52 release gate and 147.0 s at `575aac61` over the same four tests, which is this card's decision. `test_discharged_partial` sits beside `test_mid_round_observation` in one class of `tests/test_delivery_flow_e2e_3.py`, and drives a sole-planning-card discharge. Measured costs put about two one-round cells, or one two-round cell, in a 150 s module under the gate's load (`## Planning base and evidence`).

#### Reading at guide time

`docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-02` — Read how: `python3 -c "import sys,os,json,importlib,importlib.util as u,subprocess as s;from pathlib import Path;sys.path.insert(0,'.');B='tests.test_consumer_chain_e2e';C=getattr(importlib.import_module(B),'CHAIN_MATRIX',None) if u.find_spec(B) else None;h=s.run(['git','rev-parse','HEAD'],capture_output=True,text=True).stdout.strip();G={'tests.'+p.stem for p in Path('tests').glob('test_consumer_chain_e2e*.py')};M=G.union({c.module for c in C or ()});L=Path(os.environ.get('XDG_STATE_HOME') or Path.home()/'.local'/'state')/'plumbrule'/'gate-timings.jsonl';R=[json.loads(l) for l in L.read_text(encoding='utf-8').splitlines() if l.strip()] if L.exists() else [];T={r['module']:r['seconds'] for r in R if r.get('commit')==h and r.get('depth')=='full' and r.get('module') in M};print({'cells':sorted({(c.layout,c.shape) for c in C}) if C else 'absent','last_steps':sorted({c.steps[-1] for c in C}) if C else 'absent','cells_exit':s.run([sys.executable,'-m','unittest',*sorted({c.module+'.'+c.test for c in C})],capture_output=True).returncode if C else 'absent','max_module_seconds':round(max(T.values())) if T else 'unrecorded','added_module_seconds':round(sum(v for m,v in T.items() if m in G)) if T else 'unrecorded'})"` — from the toolkit root; every value is an exact structural reading (attributes of the declared matrix, a process exit status, and JSON fields of the timing log selected by `commit` and `module` equality)

Value at emission: {'cells': 'absent', 'last_steps': 'absent', 'cells_exit': 'absent', 'max_module_seconds': 'unrecorded', 'added_module_seconds': 'unrecorded'} at `31639119`; target: cells = the 12 pairs of {'legacy', 'new'} × {'base', 'decision-supplement', 'discharge-residue', 'landed', 'scoped-outcome', 'target-iv-replan'}, last_steps = ['terminal'], cells_exit = 0, max_module_seconds ≤ 150, added_module_seconds reported against the 360 s budget (G-403 (6))

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead reads the shapes the cell does not reach, and the final close runs it too:

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys,importlib,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');B='tests.test_consumer_chain_e2e';m=importlib.import_module(B) if u.find_spec(B) else None;C=tuple(getattr(m,'CHAIN_MATRIX',None) or ()) if m else ();V=tuple(getattr(m,'CHAIN_STEPS',None) or ()) if m else ();T=('package','prepare','close-round','report','launch-verify','verify-publication','observe','resume','launch-outcome','outcome-publication','observe-outcome','resume-cycle-complete','terminal');S=sorted('tests.'+p.stem for p in Path('tests').glob('test_consumer_chain_e2e*.py'));X=set(importlib.import_module('tests.test_concurrent_test_run').SPLIT_SHARDS);g=importlib.import_module('tools.gate_depth');F=set(g.members_for_depth('full',Path('.')));W=set(g.members_for_depth('wave',Path('.')));L={(c.layout,c.shape):(c.module,c.test.rsplit('.',1)[-1]) for c in C};print({'vocabulary':(len(V),V[-1:]) if V else 'absent','tails':sorted(c.layout+'/'+c.shape for c in C if not (set(T)<=set(c.steps) and c.steps[-1]=='terminal' and set(c.steps)<=set(V))) if C else 'absent','replan_steps':all('replan-prepare' in c.steps for c in C if c.shape=='target-iv-replan') if C else 'absent','legacy_in_place':(L.get(('legacy','base')),L.get(('legacy','discharge-residue'))) if C else 'absent','unlisted_shards':sorted(s for s in S if s!=B and s not in X),'gate_scope_modules':sorted(s for s in S if 'gate_scope(' in Path(s.replace('.','/')+'.py').read_text(encoding='utf-8')),'depth':(all(s in F for s in S),sorted(s for s in S if s in W)) if S else 'absent'})"`. It prints seven keys:
- `vocabulary`: the length and last name of `CHAIN_STEPS`.
- `tails`: the cells whose steps miss one of the 13 non-replan steps, end anywhere but `terminal`, or leave `CHAIN_STEPS`.
- `replan_steps`: whether every `target-iv-replan` cell declares `replan-prepare`.
- `legacy_in_place`: the module and method of the legacy `base` and `discharge-residue` cells.
- `unlisted_shards`: the consumer-chain modules, other than the base module, that `SPLIT_SHARDS` in `tests/test_concurrent_test_run.py` does not list.
- `gate_scope_modules`: the consumer-chain modules whose text contains `gate_scope(`.
- `depth`: whether every consumer-chain module is a `full` member, and which are `wave` members.

proxy: `gate_scope_modules` reads `gate_scope(` as a substring of each module's text; negative control: the same command with `c.shape=='base'` in place of `c.shape=='target-iv-replan'` in `replan_steps` (`plan/leads/L2-neg.cmd`) → `'replan_steps': False` on the stand-in `4e386fff`; unreached: {vocabulary, tails, legacy_in_place, unlisted_shards, gate_scope_modules, depth}.

Re-run at the planning base `e743f232`:
- the cell prints its emission value, exit 0;
- the lead prints `{'vocabulary': 'absent', 'tails': 'absent', 'replan_steps': 'absent', 'legacy_in_place': 'absent', 'unlisted_shards': [], 'gate_scope_modules': [], 'depth': 'absent'}`;
- on the stand-in `4e386fff` it prints `{'vocabulary': (14, ('terminal',)), 'tails': [], 'replan_steps': True, 'legacy_in_place': (('tests.test_delivery_flow_e2e_2', 'test_full_flow'), ('tests.test_delivery_flow_e2e_3', 'test_discharged_partial')), 'unlisted_shards': [], 'gate_scope_modules': [], 'depth': (True, [])}`. Its negative control prints `'replan_steps': False`.

#### What to do

1. **The chain tail**, as fixture helpers in `tests/test_delivery_flow_e2e.py` that every cell calls after `launch-outcome`:
   - **Outcome publication:** a protected outcome report published through `round_close.py report`, with mechanical-report-v1 facts of role `outcome`. Its admission is bound the way `_verification_report` binds the verifier's, and every measured finding is `achieved`.
   - **`observe --outcome`:** `observe --outcome <report>` at the outcome commit, committed.
   - **`resume --outcome`:** `resume --outcome <report>`, asserting `cycle_complete` is `True`.
   - **`terminal`:** `round_close.py terminal --context <context>`, then `--collect`. An account-free CLI protocol fixture stands in for the owner, as `tests.test_terminal_owner.TerminalOwnerTests.claude_fixture` builds one, and never a real `claude` or `codex`.
   - If a subprocess chain cannot admit that fixture, the cell's terminal step is the documented refusal at terminal context admission (`G-403` (4)). The cell asserts it by exact text, the implementation report names the boundary, and the same branch holds for all 12 cells.
2. **Extend the four declared cells and the legacy discharge cell to `terminal`:**
   - `LayoutNewChainTests`' three cells;
   - `test_full_flow`, in place in `tests/test_delivery_flow_e2e_2.py`;
   - `test_discharged_partial`, in place in `tests/test_delivery_flow_e2e_3.py`, extended into the residue form through IMPL-1's package hook. It keeps the sole-planning-card discharge it drives today on a second OP (choice 6).
   - `test_discharged_partial` keeps its name and module. It may move to its own TestCase in that module, because `test_mid_round_observation` keeps the two-card package. Neither test is copied.
3. **Add seven cells**, each a new test on the fixture:
   - **`target-iv-replan`, legacy:** IMPL-1's replan cell at root `docs/`, where the alias and the physical path coincide.
   - **`landed`, both layouts:** round 1's verification emits a target `IV-` on a verified card's location. A direct commit fixes it. A committed decision report's `landed` row closes it: `Delivery commit` read from Git and resolving through `git cat-file -e <sha>^{commit}`, `Read how`, `Value at decision`. Then observe, as the IV leaves the target set, and resume `verify clean` (pattern: `tests/test_round_close_2.py` `LandedTargetIVResumeTests`). The fix commit carries no `Inline-repair:` trailer.
   - **`decision-supplement`, both layouts:**
     - round 1's verification records a card `partial`, with a `Probe defect` `IV-` and its `## Reader adjudications` row;
     - a minute-stamped supplement beside the guide carries the one `## Repair measurement corrections` row, committed before the repair, which `round_evidence.py measurement-repair` validates (`references/measurement-corrections.md`);
     - the repair round runs `prepare --cards <card> --verification <head> --measurement-repairs <supplement>`;
     - its implementation report records `- **Measurement repair supplement:** <path>`;
     - its verification records `## Repair measurement verification` `checked` and the card `verified`.
   - **`scoped-outcome`, both layouts:**
     - round 1's verification records one card `verified` and one `partial`;
     - a scoped outcome measures the finding the verified card covers, while the partial card is repaired;
     - the closing outcome measures the repaired card's finding and reuses the scoped `achieved` reading;
     - `resume --outcome` names both reports in replay order (pattern: `tests/test_round_close_outcome_resume.py` `ScopedOutcomeReplayTests` and `CycleScopedReconcileTests`).
4. **`CHAIN_MATRIX`** declares all 12 cells: layouts `legacy` and `new` × shapes `base`, `target-iv-replan`, `discharge-residue`, `landed`, `decision-supplement` and `scoped-outcome`. Each cell ends at `terminal` and cites at least one consumer report as provenance. The tail cells cite the reports whose consumers hit those steps.
5. **Size the modules by measurement.**
   - Shard by TestCase into `tests/test_consumer_chain_e2e_2.py` to `_6.py`, in order and only as many as needed.
   - Each shard reaches `tests.test_consumer_chain_e2e` and `tests.test_delivery_flow_e2e` through the module by attribute.
   - Add every shard to `SPLIT_SHARDS` in `tests/test_concurrent_test_run.py`.
   - Under the decision's option A or B, move `tests/test_delivery_flow_e2e_2.py`'s three tests other than `test_full_flow` verbatim to `tests/test_delivery_flow_e2e_4.py`, listed there too.
   - The layout-`new` replan cell never leaves `LayoutNewChainTests`, because `OP-01`'s reading runs that class.
6. **Record:** the implementation report records each matrix module's seconds and the added total from the run of record's timing log, against 150 s and the 360 module-second budget. It raises any excess to the coordinator and drops no shape (`G-403` (6)).

Reuse:
- the outcome-role facts: `grep -n '"outcome": ("Review moment"' tools/report_preflight.py` → hit, line 425.
- the terminal fixture: `grep -n "def claude_fixture" tests/test_terminal_owner.py` → hit, line 342.
- the landed resume shape: `grep -n "class LandedTargetIVResumeTests" tests/test_round_close_2.py` → hit, line 45.
- the supplement: `grep -n "def test_measurement_repair_supplement_uses_physical_consumer_path" tests/test_wave_driver.py` → hit, line 6111.
- the scoped replay: `grep -n "class ScopedOutcomeReplayTests" tests/test_round_close_outcome_resume.py` → hit, line 678.

Run each cell by name, and each existing module by class, never a module of several hundred seconds whole. A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/test_consumer_chain_e2e.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_delivery_flow_e2e_3.py`, `tests/test_concurrent_test_run.py`
- New files: `tests/test_consumer_chain_e2e_2.py`, `tests/test_consumer_chain_e2e_3.py`, `tests/test_consumer_chain_e2e_4.py`, `tests/test_consumer_chain_e2e_5.py`, `tests/test_consumer_chain_e2e_6.py`, `tests/test_delivery_flow_e2e_4.py`
- Dependencies: none

#### Definition of Done
- [ ] `OP-02`'s reading prints at the round's result commit:
  - `'cells'` = the 12 pairs of {'legacy', 'new'} × {'base', 'decision-supplement', 'discharge-residue', 'landed', 'scoped-outcome', 'target-iv-replan'};
  - `'last_steps': ['terminal']`;
  - `'cells_exit': 0`;
  - `max_module_seconds` and `added_module_seconds` from the run of record's timing log, both recorded in the implementation report beside 150 s and 360 s, as the decision binds them.

  The planning base prints `{'cells': 'absent', 'last_steps': 'absent', 'cells_exit': 'absent', 'max_module_seconds': 'unrecorded', 'added_module_seconds': 'unrecorded'}`.
- [ ] Lead L2 prints at the round's result commit `'vocabulary': (14, ('terminal',))`, `'tails': []`, `'replan_steps': True`, `'legacy_in_place': (('tests.test_delivery_flow_e2e_2', 'test_full_flow'), ('tests.test_delivery_flow_e2e_3', 'test_discharged_partial'))`, `'unlisted_shards': []`, `'gate_scope_modules': []` and `'depth': (True, [])`. The planning base prints the value under `#### Reading at guide time`. Its negative control prints `'replan_steps': False`.
- [ ] Every cell's run asserts `cycle_complete` is `True` from `resume --outcome`. Each cell's terminal step either publishes its terminal ledger with the goal-handoff line, or asserts the documented refusal at terminal context admission, by exact text. One branch holds for all 12 cells.
- [ ] The shapes' own assertions hold in both layouts:
  - **`landed`:** the row's `Delivery commit` resolves through `^{commit}`, and the closed IV leaves the target set at the next observation.
  - **`decision-supplement`:** `measurement-repair` admits the supplement, and the repair's verification records `checked` with the card `verified`.
  - **`scoped-outcome`:** the closing outcome reuses the scoped `achieved` reading, and resume names both reports.
  - **legacy `target-iv-replan`:** the first pass binds its head and every replan card.
- [ ] `test_full_flow` and `test_discharged_partial` keep their names and modules, and neither is copied. The extended discharge drives a three-card residue row and a sole-planning-card row. `test_mid_round_observation`, `test_failed_card_no_bytes` and both `_drive_iv` tests pass with every assertion they carry at the planning base.
- [ ] As the decision binds it: every module holding a matrix cell is sized from a measured run. The module set and each module's test count, exit 0 and empty `Failing records:` in the run of record are recorded in the implementation report.
- [ ] `tests.test_concurrent_test_run.SplitShardCollectionTests` passes with every new shard in `SPLIT_SHARDS`. No consumer-chain module declares `gate_scope`. No card commit changes `references/gate-depth.md` or `tools/gate_depth.py`.
- [ ] `git grep -n "/Users/" -- 'tests/test_consumer_chain_e2e*.py' 'tests/test_delivery_flow_e2e*.py'` prints nothing, and no test starts a real `claude` or `codex`.
- [ ] The whole-tree readers measured to open the card's files pass at the round's result commit:
  - `tests.test_lightweight_contract`: `ProseAssertionSubjectTests`;
  - `tests.test_gate_reader_scope_contract`: `MisdeclaredCorpusSweepTests`;
  - `tests.test_falsifiable_card_contract`: `LifecycleGlobSelectorSweepTests`;
  - `tests.test_lifecycle_gate_dispatch`: `TargetedGateModuleSelectionTests`, `CycleStateHookTests.test_the_targeted_selection_reaches_the_reader_each_measured_fix_broke`;
  - `tests.test_concurrent_test_run`: `SplitShardCollectionTests`;
  - `tests.test_probe_runner`: `InProcessCommandLineTests.test_a_refusal_renders_its_reason_in_the_table_and_returns_one`;
  - `tests.test_version_consistency`: `VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`;
  - `tests.test_gate_scope`: `DiscoveryTests`;
  - `tests.test_delivery_flow_e2e`, `tests.test_delivery_flow_e2e_2`, `tests.test_delivery_flow_e2e_3`, `tests.test_foreign_repo_gate`: every class.
- [ ] The corpus sweeps whose live subject holds the card's files pass at the round's result commit:
  - `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` over every file in the card's Scope that exists, and `python3 -m mypy`, exit 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A cell whose test drops its terminal step fails its own census at its end, naming the cell and `terminal`.
- A shard that imports a TestCase by name collects it twice and fails `SplitShardCollectionTests`, so every shard reaches classes through the module.
- `observe --outcome` runs at the outcome commit. Run before that commit, it refuses, so the helper commits the outcome first.
- A `landed` row whose `Delivery commit` is a well-formed 40-hex value that no commit carries is refused by the guard's peeled resolution. The fixture reads the SHA from Git, never typing it.
- A scoped outcome whose covering card is not `verified` in the current report is refused, so the scoped cell measures only the verified card's finding.
- The supplement grants only the probe file at the start of its IV's Location. A product path in the repair is refused, so the repair edits only that reader.
- On a quiet host every module is far under 150 s, and under load it is not. The figure is read from the run of record, and the decision says how it binds.
- Not testable inside the cycle, and why: whether a consumer's next chain defect falls in one of these shapes is later evidence.

#### Test scenarios
- **Integration:** each of the 12 declared tests passes alone and in `OP-02`'s single `unittest` run, and its step log covers its declared steps.
- **Integration:** `resume --outcome` on each cell prints `"cycle_complete": true`. Removing the outcome report from the replay makes it refuse.
- **Unit:** `chain_matrix_defects(CHAIN_MATRIX)` is `[]`, and a cell whose `steps[-1]` is not `terminal` is named.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-3: the add-a-shape rule — the `CLAUDE.md` end-to-end-guard bullet gains one sentence, and `unshaped_consumer_reports` refuses a newest release whose consumer-reported evidence report has no cell and no recorded exemption

**Source:** `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B — full matrix and the add-a-shape rule
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 6164 tests in 209.9s across 125 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `caea7c62093a11f48477b772c337a4e8824c098e` on this host by the 16.12.52 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_version_consistency` 0.4 s (32 tests), `tests.test_project_context_contract` 0.5 s (23 tests), `tests.test_binding_behaviour_claim_contract` 2.0 s (12 tests), `tests.test_lightweight_contract` 12.4 s (130 tests), `tests.test_falsifiable_card_contract` 5.4 s (231 tests), `tests.test_finding_guard` 38.3 s (178 tests), `tests.test_gate_reader_scope_contract` 2.7 s (23 tests), `tests.test_goal_loop_contract` 1.0 s (29 tests), `tests.test_review_cycle_change_brief_contract` 0.6 s (42 tests), `tests.test_runtime_execution_contract` 7.3 s (317 tests), `tests.test_skill_behaviour` 9.8 s (293 tests), `tests.test_tests_review_contract` 0.6 s (83 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Each consumer repair added in-process regressions for its own instance. None added the chain shape, so the next consumer found the next instance of the same unexercised chain: 17 of 22 releases 16.12.30–16.12.51 (`E-03`). The one standing rule, `CLAUDE.md`'s bullet "`tests/test_foreign_repo_gate.py` is the end-to-end guard for an external repository; extend it when a finding concerns what a target repository encounters", names a gate that drives no chain step (`E-04`, `E-12`). The rule belongs in that bullet, amended in place, not in `references/finding-class.md`, which every target repository receives (`G-403` (7)). The trigger is the per-report reading of `readings/motivation.py`, and a false positive takes a `NO_CHAIN_SHAPE` reason (`G-403` (8), `C-05`). On the committed `CHANGELOG.md` a stand-in of that reader returns the source's targets and the lead's (`## Planning base and evidence`).

#### Reading at guide time

`docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-03` — Read how: `python3 -c "import sys,itertools,importlib,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');B='tests.test_consumer_chain_e2e';m=importlib.import_module(B) if u.find_spec(B) else None;f=getattr(m,'unshaped_consumer_reports',None);c=getattr(m,'CHAIN_MATRIX',None);A='- '+chr(96)+'tests/test_foreign_repo_gate.py'+chr(96);t=Path('CLAUDE.md').read_text(encoding='utf-8').splitlines();i=[n for n,l in enumerate(t) if l.startswith(A)];b=' '.join([t[i[0]]]+list(itertools.takewhile(lambda l:l.startswith('  '),t[i[0]+1:]))) if i else '';r=Path('.');print({'v149_no_cells':f(r,'16.12.51',()) if f else 'absent','v149_matrix':f(r,'16.12.51',c) if f else 'absent','v147_no_cells':f(r,'16.12.50',()) if f else 'absent','cited':'tests/test_consumer_chain_e2e.py' in b})"` — from the toolkit root; the three reader values are exact structural readings (the returned lists); proxy: `cited` locates the bullet with `str.startswith` on its opening code span, joins its two-space continuation lines, and reads `tests/test_consumer_chain_e2e.py` as a substring (`in`); negative control: the same command with `A='- Lifecycle identity has one'` in place of the opening code span → `'cited': False`, at `31639119` and on a stand-in `CLAUDE.md` carrying the amended bullet, where the unmodified command printed `'cited': True` (E-16)

Value at emission: {'v149_no_cells': 'absent', 'v149_matrix': 'absent', 'v147_no_cells': 'absent', 'cited': False} at `31639119`; target: {'v149_no_cells': ['docs/audits/pragmatic-review-report-v149.md'], 'v149_matrix': [], 'v147_no_cells': [], 'cited': True}

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead reads the shapes the cell does not reach, and the final close runs it too:

`tests/test_consumer_chain_e2e.py` — From the repository root run `python3 -c "import sys,re,importlib,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');B='tests.test_consumer_chain_e2e';m=importlib.import_module(B) if u.find_spec(B) else None;f=getattr(m,'unshaped_consumer_reports',None);c=getattr(m,'CHAIN_MATRIX',None);r=Path('.');V='docs/audits/pragmatic-review-report-v149.md';n=re.search(r'(?m)^## \[([^\]]+)\]',Path('CHANGELOG.md').read_text(encoding='utf-8')).group(1);o={'v145_no_cells':f(r,'16.12.49',()) if f else 'absent','v145_matrix':f(r,'16.12.49',c) if f else 'absent','v139_no_cells':f(r,'16.12.45',()) if f else 'absent','newest_matrix':(n,f(r,n,c)) if f else 'absent'};h=f is not None and hasattr(m,'NO_CHAIN_SHAPE');s=dict(m.NO_CHAIN_SHAPE) if h else None;h and (setattr(m,'NO_CHAIN_SHAPE',{**s,V:' '}),o.__setitem__('exempt_blank',f(r,'16.12.51',())),setattr(m,'NO_CHAIN_SHAPE',{**s,V:'fixture reason'}),o.__setitem__('exempt_reason',f(r,'16.12.51',())),setattr(m,'NO_CHAIN_SHAPE',s));print(o)"`. It prints six keys:
- `v145_no_cells` and `v145_matrix`: `unshaped_consumer_reports` on `16.12.49`, with no cells and with `CHAIN_MATRIX`.
- `v139_no_cells`: `unshaped_consumer_reports` on `16.12.45` with no cells, a historical report the prospective test never sweeps.
- `newest_matrix`: the newest `CHANGELOG.md` section and the reader's result on it with `CHAIN_MATRIX`.
- `exempt_blank` and `exempt_reason`: `16.12.51` with no cells while `NO_CHAIN_SHAPE` exempts v149 with a blank reason and with a reason. The constant is restored afterwards.

proxy: `newest_matrix` locates the newest section with a regular expression over `CHANGELOG.md`'s first `## [` heading; negative control: the same command with `'16.12.50'` in place of `'16.12.49'` in `v145_no_cells` (`plan/leads/L3-neg.cmd`) → `'v145_no_cells': []` on the stand-in `4e386fff`; unreached: {v145_matrix, v139_no_cells, newest_matrix, exempt_blank, exempt_reason}.

Re-run at the planning base `e743f232`:
- the cell prints its emission value `{'v149_no_cells': 'absent', 'v149_matrix': 'absent', 'v147_no_cells': 'absent', 'cited': False}`, exit 0. Its negative control prints `'cited': False`;
- on the `CLAUDE.md` stand-in `6de76c91` the cell prints `'cited': True`, and its negative control `'cited': False`;
- on the stand-in `4e386fff` it prints its target `{'v149_no_cells': ['docs/audits/pragmatic-review-report-v149.md'], 'v149_matrix': [], 'v147_no_cells': [], 'cited': True}`;
- the lead prints `{'v145_no_cells': 'absent', 'v145_matrix': 'absent', 'v139_no_cells': 'absent', 'newest_matrix': 'absent'}` at the planning base;
- on `4e386fff` it prints `{'v145_no_cells': ['docs/audits/pragmatic-review-report-v145.md'], 'v145_matrix': [], 'v139_no_cells': ['docs/audits/pragmatic-review-report-v139.md'], 'newest_matrix': ('16.12.52', []), 'exempt_blank': ['docs/audits/pragmatic-review-report-v149.md'], 'exempt_reason': []}`. Its negative control prints `'v145_no_cells': []`.

#### What to do

1. **`tests/test_consumer_chain_e2e.py`:**
   - `NO_CHAIN_SHAPE: dict[str, str] = {}`, a report path mapped to the reason it adds no shape.
   - `unshaped_consumer_reports(root, version, cells) -> list[str]` reads the `## [version]` section of `CHANGELOG.md` and every `docs/audits/…` or `docs/plumbrule/audits/…` report it links. It reads each linked path exactly, never through a wildcard glob (`LifecycleGlobSelectorSweepTests`).
   - A report triggers when a line before its `## Summary` heading, of the form `- **Scope:**`, `- **Subject…**` or `- **Trigger:**`, names a consumer and is not preceded by "no " or "not " (`readings/motivation.py`, `G-403` (8)).
   - It returns, sorted and spelled as the section links them, each triggering report that no cell's provenance cites and that `NO_CHAIN_SHAPE` does not exempt with a non-blank reason. A provenance ref with a `#ID` fragment cites its report. It reads `NO_CHAIN_SHAPE` at call time.
   - A whole-tree test applies it to the newest `## [x.y.z]` section with `CHAIN_MATRIX` and asserts `[]`, so the rule is prospective.
   - Fixture tests pin the reader's shapes by exact value: v149, v145 and v142 with and without cells, `16.12.50`, a "no consumer" line, a consumer word outside the three labels, a line after `## Summary`, and a blank and a reasoned exemption.
2. **`CLAUDE.md`:**
   - The bullet that begins with the `tests/test_foreign_repo_gate.py` code span gains one sentence on its two-space continuation lines. A consumer-reported chain defect also adds its chain shape to `tests/test_consumer_chain_e2e.py`'s `CHAIN_MATRIX`, with its evidence report as the cell's provenance. The sentence names the reader `unshaped_consumer_reports` and its `NO_CHAIN_SHAPE` exemption.
   - Name no `test_…` code span that is not a defined test, because `tests.test_version_consistency` resolves every one.
   - Change no other line. The figure lines and `- Version:` belong to the release step. The stand-in's sentence is 319 B, the source estimated about 200 B, and shorter is fine.

Reuse:
- the trigger: `readings/motivation.py` and `plan/standin_reader.py` in the planner's folder, evidence a writer may read.
- the bullet: `grep -n "tests/test_foreign_repo_gate.py. is the end-to-end guard" CLAUDE.md` → hit, line 810.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `CLAUDE.md`, `tests/test_consumer_chain_e2e.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-03`'s reading prints at the round's result commit exactly `{'v149_no_cells': ['docs/audits/pragmatic-review-report-v149.md'], 'v149_matrix': [], 'v147_no_cells': [], 'cited': True}`, where the planning base prints its emission value. Its negative control prints `'cited': False`.
- [ ] Lead L3 prints at the round's result commit:
  - `'v145_no_cells': ['docs/audits/pragmatic-review-report-v145.md']`, `'v145_matrix': []` and `'v139_no_cells': ['docs/audits/pragmatic-review-report-v139.md']`;
  - `newest_matrix` with the newest section and `[]`;
  - `'exempt_blank': ['docs/audits/pragmatic-review-report-v149.md']` and `'exempt_reason': []`.

  The planning base prints the value under `#### Reading at guide time`. Its negative control prints `'v145_no_cells': []`.
- [ ] The newest-section test passes at the round's result commit. The fixture tests pin each shape of `What to do` 1 by exact value.
- [ ] The `CLAUDE.md` context one-liner prints `[]` for `CLAUDE.md` at the round's result commit, and `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. No card commit changes `references/finding-class.md` or a `SKILL.md`.
- [ ] The `CLAUDE.md` readers pass at the round's result commit:
  - `tests.test_version_consistency`: `VersionConsistencyTests`;
  - `tests.test_project_context_contract`: `LearnProjectFanoutContractTests`, `LearnProjectProcedureTests`;
  - `tests.test_binding_behaviour_claim_contract`: `BindingBehaviourClaimTests`, `HeadingLocationTests`;
  - `tests.test_falsifiable_card_contract`: `FindingClassDocumentationTests`;
  - `tests.test_finding_guard`: `GateScopeDeclarationTests`;
  - `tests.test_lightweight_contract`: `LightweightContractTests`, `ReportStagingBulletTests`, `ProseAssertionSubjectTests`;
  - `tests.test_runtime_execution_contract`: `RuntimeExecutionContractTests.test_the_two_measuring_runs_rule_now_lives_in_exactly_one_binding_file`, `TaskClassRoutingPolicyTests.test_top_level_entrypoints_are_neutral_pointers_not_routing_tables`;
  - `tests.test_skill_behaviour`: `ByteLiteralCaseTests`, `ContextBudgetGotchaTests`, `ContextCostTests.test_claude_context_budget_gotcha_derives_the_live_binding_pair`, `ContextCostTests.test_wrong_literal_or_live_derivation_reddens_the_gotcha_guard`, `NamingCellGotchaTests`;
  - `tests.test_tests_review_contract`: `InstallationTests`.
- [ ] The corpus sweeps whose live subject holds `CLAUDE.md` pass at the round's result commit:
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests.test_every_gate_document_states_what_its_coverage_floors_cannot_see`, `CoverageFloorLimitTests.test_no_documented_coverage_floor_includes_a_test_path`, `CoverageFloorLimitTests.test_the_limit_is_stated_outside_the_mirrored_block`;
  - `tests.test_finding_guard`: `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests.test_the_rule_has_exactly_one_home`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lightweight_contract`: `LightweightContractTests.test_every_reference_is_cited_by_an_active_instruction`, `RepeatableArtifactTests.test_no_active_instruction_mints_a_name_from_its_predecessor`, `RepeatableArtifactTests.test_no_active_instruction_names_a_fixed_output_path`, `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`;
  - `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests.test_the_effort_rule_has_exactly_one_home`, `ExecutionPlanTierTests.test_the_uplift_rule_has_exactly_one_home`, `ManagedProbeWorkspaceContractTests.test_active_instructions_expose_no_lower_level_probe_route`, `ManagedProbeWorkspaceContractTests.test_every_documented_managed_route_uses_the_fixed_grammar`, `ManagedProbeWorkspaceContractTests.test_no_active_instruction_contains_an_executable_clone_route`.
- [ ] The new tests compare exact values with `assertEqual`. Any text-presence assertion on `CLAUDE.md` declares `PROSE_CONTRACT_SUBJECT`, so `ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean` passes.
- [ ] `python3 -m ruff format --check tests/test_consumer_chain_e2e.py`, `python3 -m ruff check tests/test_consumer_chain_e2e.py` and `python3 -m mypy` exit 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A Scope line that says "no consumer repository was read" does not trigger: v148's 16.12.52 section returns `[]`.
- A consumer word in a sub-bullet that carries no `Scope`, `Subject` or `Trigger` label does not trigger. v144's consumer sub-bullet is that shape, so `16.12.49` returns only v145.
- A linked path that no tracked file carries does not trigger and raises nothing.
- A `NO_CHAIN_SHAPE` entry with a blank reason exempts nothing: `exempt_blank` returns v149.
- The release section that ships this package links an operator-findings report with no Scope, Subject or Trigger bullet, so after the release the newest-section test still returns `[]`.
- Not testable inside the cycle, and why: whether the next consumer-reported defect's release carries a cell is the next release's evidence.

#### Test scenarios
- **Unit:** `unshaped_consumer_reports(root, '16.12.51', ())` returns `['docs/audits/pragmatic-review-report-v149.md']`, and with a cell citing `…v149.md#CR-01` it returns `[]`. Dropping the fragment stripping makes the second call fail.
- **Unit:** the newest-section test, fed a section linking a synthetic report whose `- **Subject.**` line names a consumer and no cell, fails naming that report.
- **Integration:** `OP-03`'s reading prints its target, and the `CLAUDE.md` readers above pass with the amended bullet.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1's one agent runs natively on Claude at `high`, because `X-10` keeps `high` with Claude. Wave 2's one agent is delegated: it runs through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. It is `standard`, and its integrator and fix stages run at that tier. Agent 2 writes IMPL-3, then IMPL-2. IMPL-2's decision is answered before wave 2 is prepared. No commit lands between a wave's cut and its close.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: layout-new chain foundation** — IMPL-1 — files: `tests/test_delivery_flow_e2e.py`, `tests/test_consumer_chain_e2e.py` — complexity: L — reasoning: high

### Guide execution wave 2 (sequential; after wave 1)
- Relation forced by: dependency — IMPL-2 and IMPL-3 require IMPL-1's artifact-root parameter, `CHAIN_MATRIX` and census, and they cannot share Agent 1, because `X-10` delegates `standard` and keeps `high` with Claude
- Relation forced by: file ownership — wave 1 creates `tests/test_consumer_chain_e2e.py` and rewrites `tests/test_delivery_flow_e2e.py`, and IMPL-2 and IMPL-3 both write `tests/test_consumer_chain_e2e.py`, so they share Agent 2
- **Agent 2 — Workstream B: full matrix and the add-a-shape rule** — IMPL-3, IMPL-2 — files: `CLAUDE.md`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_2.py`, `tests/test_consumer_chain_e2e_3.py`, `tests/test_consumer_chain_e2e_4.py`, `tests/test_consumer_chain_e2e_5.py`, `tests/test_consumer_chain_e2e_6.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_delivery_flow_e2e_3.py`, `tests/test_delivery_flow_e2e_4.py`, `tests/test_concurrent_test_run.py` — complexity: XL — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 2 | XL | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus the tests that read its files. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- **After IMPL-1, in Agent 1:**
  - its cell, the cell's positive control, lead L1 and its control, each in its own invocation. The cell runs `LayoutNewChainTests` twice;
  - `LayoutNewChainTests` and the census tests by class name;
  - the classes of `tests.test_delivery_flow_e2e`, `tests.test_delivery_flow_e2e_2`, `tests.test_delivery_flow_e2e_3` and `tests.test_foreign_repo_gate` by class name;
  - `tests.test_source_field_census.TargetIVReplanFirstPassTests` and `tests.test_measurement_corrections.MeasurementCorrectionTests`;
  - then its Definition of Done's readers and sweep by class or test name;
  - `python3 -m ruff format --check` and `python3 -m ruff check` over its two files, and `python3 -m mypy`.
- **After IMPL-3, in Agent 2:**
  - its cell and the cell's negative control, lead L3 and its control;
  - the new reader tests by name;
  - the `CLAUDE.md` context one-liner for `CLAUDE.md`, and `python3 tools/context_budget_rerecord.py check --root .`;
  - then its readers and sweeps by class or test name.
- **After IMPL-2, in Agent 2:**
  - its cell, which runs all 12 cells in one process, lead L2 and its control;
  - each new cell by name, and each changed module by class;
  - `tests.test_concurrent_test_run.SplitShardCollectionTests`;
  - then its readers and sweep by class or test name;
  - ruff over its files, and `python3 -m mypy`.

  On a quiet host the cell's `max_module_seconds` and `added_module_seconds` read `unrecorded` until the run of record. They are measured there.
- **Not in a worker:**
  - the whole suite;
  - `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_version_consistency`, `tests.test_project_context_contract`, `tests.test_finding_guard` and `tests.test_lifecycle_gate_dispatch`, each whole;
  - `tests.test_wave_driver*`, `tests.test_report_content_contract*`, `tests.test_round_evidence*`, `tests.test_round_close*`, `tests.test_terminal_owner*` and `tests.test_review_cycle_phase_contract*`, each whole;
  - `python3 tools/context_budget_rerecord.py apply`, in any form;
  - `./install.sh`, any other repository, a real `claude` or `codex`, and any push or remote call.

  The whole-tree gate runs them.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them. If a sandbox cannot run one, it is a pending check, and the final close runs it. Every test and reading builds its repositories under the scratch root or a temporary directory it deletes.

Runs and integration:
- **Records root.** This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close-round` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Wave 1's native `prepare` passes no executor choice. Wave 2's delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- **Wave 1.** The run `c30-cce-w1` is prepared with `--cards IMPL-1` and closed by `close-round 1 c30-cce-w1`, under the integration owner `close-round` records.
- **Before wave 2.** The coordinator records IMPL-2's decision (`## Open at planning`).
- **Wave 2.** The delegated run `c30-cce-w2` is prepared with `--cards IMPL-3,IMPL-2` and closed by `close-round 2 c30-cce-w2 --final`.
  - If an integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
  - If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
  - Shard names Agent 2 does not create stay uncreated and are recorded under `## Deviations from plan`.
- **Context.** None is owed. The final close's `context` step prints `context budget: apply OK; 0 files changed`, and anything else stops the close for the coordinator.
- **Whole-tree gate.** The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit. It runs under the host gate lock on a quiet host (`## Open at planning`), with `/usr/local/opt/node@22/bin` first on `PATH`. Its timing records at that commit are the ones `OP-02`'s reading reads.
- **Final readings.** `close-round --final` runs the cards' readings in its clean clone:
  - IMPL-1: `OP-01`'s command and lead L1;
  - IMPL-2: `OP-02`'s command and lead L2;
  - IMPL-3: `OP-03`'s command and lead L3.
- **Report kit.** Run this round's `round_close.py report-kit` from this repository at the round's final integration commit. Pass `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-cce` and the run directories `records.noindex/c30-cce-w1` and `records.noindex/c30-cce-w2`. The report records each matrix module's seconds and the added total against 150 s and 360 s, with IMPL-2's decision.
- **Before the verifier.** With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`, with the `--integration-path`/`--integration-repair` pairs the final close's handover carries. The verifier re-runs `OP-01`'s revert control in its own scratch clone, and may re-run `plan/probe_firstpass.py`, read-only.
- **Release step.** Under `G-162` and `G-175` the coordinator releases once, after every card is verified. `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the release, after `CLAUDE.md`'s readers run.
- **Closing outcome,** at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md` re-runs `OP-01` to `OP-03`'s readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-7.

## Handoff
- Source: `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md`
- Scope: `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-01`, `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-02`, `docs/audits/operator-findings-20261129-2129-consumer-chain-e2e.md#OP-03`
- State: `planned`
- Evidence: `uncommitted`; planned at `e743f232d24079797741ad62c51506ab190c57a2`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261129-2129-consumer-chain-e2e-impl-guide-20261129-2325.md`
