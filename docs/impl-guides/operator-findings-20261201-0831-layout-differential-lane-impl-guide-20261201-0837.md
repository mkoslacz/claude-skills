# Implementation guide — layout-differential lane: one seam, `tests/artifact_layout.py`, rewrites every lifecycle literal a lane module spells under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` except an `identity()` literal, and a census places every lifecycle test module (OP-01); the runner runs the 11 lane modules in both layouts inside `full` and fails on a `DIFFERENTIAL` record (OP-02); a `First found by:` clause on every new `CR-`, `LCR-` and `IV-` row, with a code-owned seed and per-release counter in `tools/first_found_by.py` (OP-03)

**Toolkit version:** 16.12.57
**Source:** `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md`
**Generated:** 2026-12-01 08:37 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261201-0831-layout-differential-lane-impl-guide-20261201-0837-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261201-0831-layout-differential-lane-impl-guide-20261201-0837.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261201-0837.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the layout-differential lane package from one root, `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md`. Its three findings become nine cards in eight agents and three waves:
- `OP-01` → IMPL-1: the seam `tests/artifact_layout.py` (the selector, the import hook, `identity()`, the population rule, `LANE`, `NOT_IN_LANE`, `NOT_A_LIFECYCLE_SEGMENT`), its installation in `tests/__init__.py`, the census `tests/test_artifact_layout.py`, and the 38 bare segments of the lane modules: 28 written as full path literals and 10 classified under four keys (`## Bare-segment classification at the planning base`). Then IMPL-2 to IMPL-5, one per group of lane modules. Each runs its modules under the selector, marks every literal that names a folded identity with `identity()`, completes every spelling the hook cannot see, and lists what remains (`G-421-Q1` to `Q3`).
- `OP-02` → IMPL-8: the lane in `tools/concurrent_test_run.py` (`--layout-differential`, a second layout-`new` child per lane member inside `full`, the isolated re-run and the run's records), the `KNOWN_DIFFERENTIAL` table, one `references/gate-depth.md` sentence, the `CLAUDE.md` bullet and the runner self-tests (`G-421-Q4`, `Q5`, `Q10`). Then IMPL-9: the first lane run's adjudication of what wave 2 leaves, every product differential held under its filed ref, the source's negative control and the measured lane time (`G-421-Q5`, `Q9`).
- `OP-03` → IMPL-6: the clause rule in `references/finding-class.md` and `finding_classes`, plus every fixture and worked template the rule reaches (`G-421-Q6`, `Q7`). IMPL-7: `tools/first_found_by.py` with `SEED` and the per-release CLI (`G-421-Q8`).

IMPL-1 is `high`: its triage line names a new shared mechanism, the seam, that every later lane card depends on. IMPL-2 to IMPL-9 are `standard`. Under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`, `standard` runs on Codex Luna and `high` stays with Claude. So IMPL-1 takes wave 1 alone, IMPL-2 to IMPL-7 take six parallel delegated agents in wave 2, and IMPL-8 and IMPL-9 share one delegated agent in wave 3.

The decisions are recorded in three places:
- `docs/audits/operator-decisions-20261130-0909-structural-class-queue-and-iv01-carding.md#G-408` holds Mateusz's "D1-B"; this package is its item (2).
- `docs/audits/operator-decisions-20261201-0836-ldr-source-defaults.md` holds the coordinator's continuous-mode defaults `G-421-Q1` to `G-421-Q14`, for Mateusz's review; the source's `G-DECISION` row carries the same choices.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10` sends economy and standard implementation to Codex Luna.

The floor is `medium`, all three findings are `medium`, and the source's own Handoff names this invocation.

**The brief's direction, carried.** The coordinator's planner brief says: "Plan OP-01 so the seam absorbs the first two classes before OP-02 runs. Size OP-02 so one agent can adjudicate the rest." The two classes are fixtures written through spellings the rewrite cannot see and expected values that name a folded identity. IMPL-1 writes the bare segments as full literals before any lane module is adapted. IMPL-2 to IMPL-5 mark the identity literals and complete the remaining spellings in wave 2, and report every residual. IMPL-9 then adjudicates only those residuals and the product differentials, in one agent.

**Two cards need a decision.** Both are measured below, and the coordinator answers both before wave 2 is prepared (`## Open at planning`):
- IMPL-6: how the six `SKILL.md` worked templates take the clause. `FindingClassTemplateTests` asserts that `finding_class_errors` finds nothing in them, so the source's mechanism reddens all six.
- IMPL-7: how `review-cycle/SKILL.md`'s step table claims `tools/first_found_by.py`. This is `G-419`'s question for a second module.

The package stamp `0837` is the coordinator's: the parent cycle plan `docs/impl-guides/review-cycle-direct-change-20261201-0837.md` carries it, and the coordinator writes that plan after this guide. This planning run started after the coordinator's brief; its first reading ran at 08:41 CET. The planner wrote this guide and its Goal doc off-tree, and ran the staged gate and plan admission in a shared clone.

`python3 references/finding_guard.py open --root .` at the planning base prints `open findings: 63 / 1928` (`plan/runs/open-base.txt`). `OP-01` to `OP-03` are among them, all `unplanned`. Each open ref's own finding row was matched against the subject's keywords with `plan/lineage.py`: layout `new`, `docs/plumbrule`, differential, first found by, `artifact_layout`, both or two layouts, layout seam and lane (`plan/runs/lineage-open.txt`). Four other open rows match, each on one word:
- `docs/audits/operator-findings-20260908-1720-round-23-package.md#OP-04`, `docs/audits/outcome-review-operator-findings-20260908-1112-round-21-package-20260908-1655.md#EFF-03` and `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02` on `docs/plumbrule`: they concern the layout's writer side, where a new artifact is born.
- `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-43` on "lane": it concerns `tests-review`'s lane vocabulary.

None is this subject, so no card carries an extra recurrence Source.

The subject's lineage, walked before any card was written:
- The 35 `CR-` rows of `docs/audits/pragmatic-review-report-v130.md` to `-v157.md` (`E-09`) are instance repairs, among them the layout-`new` ones of v149, v150 `CR-03` and v156 `CR-02`. Each closed the findings it named, so each is a converged cycle on its own instance.
- No earlier card built a layout seam for the unit and integration modules (`E-04`: `DeliveryFlowFixture.artifact_root` serves the six end-to-end modules only), ran a lane, or recorded an origin (`E-10`).

The convergence gate:
- **`OP-01`, the seam and its census.** Attempted count 0.
- **`OP-02`, the lane.** Attempted count 0.
- **`OP-03`, the record.** Attempted count 0.

Neither arm fires. The paperwork gate does not fire either: every earlier cycle on the neighbouring subjects changed tool or test files.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row.

## Planning base and evidence

- **Base.** The planning base is `6540e2ecdb7fea31267b88e387f9f28c88a51c3b`, the register's commit. The source read the tree at `efd071dc`. `git diff --stat efd071dc 6540e2ec` names three lifecycle documents only (the spec, the source and the register), and `git diff --quiet efd071dc 6540e2ec -- tools tests references` exits 0. Every source reading at the planning base prints its emission value byte for byte: `OP-01` 84 lines, `OP-02` 1, `OP-03` 35 (`plan/runs/base-OP-01.out` to `base-OP-03.out`, identical to the source author's `readings/op01-head.out`, `op02-head.out` and `op03-head.out`).
- **Trees,** all `git clone --shared` clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/ldr/`:
  - `pclone`, at the planning base. The staged gate and plan admission ran there over this guide and its Goal doc, staged. It is left in place.
  - `pbase`, at the planning base. Every base reading, census and reader derivation ran there.
  - `pctl`, the planning base for the fold-off control, restored after each run.
  - `pstand3`, the planner's `OP-03` stand-in, branch `standin-op03`, commit `8e93e7b8`. It holds a stand-in clause check inside `report_preflight._finding_class_declarations`, byte-neutral clauses in `pragmatic-review/SKILL.md`'s three worked rows, a stub `tools/first_found_by.py` with a +27 B step claim, and a +245 B stand-in `references/gate-depth.md` sentence. The stand-ins are planning evidence, not deliverables; a writer may word and build everything differently.
- **How the readings ran.** `plan/` below is this planner's folder in that `ldr/` directory. Every command runs through `/bin/sh -c` from the tree's root, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`) and `PYTHONDONTWRITEBYTECODE=1`. `plan/readings.py` extracts each `Read how` command from the committed source report and runs it. The leads are `plan/leads/L1.cmd` to `L9.cmd`, one line each. Logs are in `plan/runs/`. Every run exited 0.
- **What the naive rewrite leaves, per module and class** (`plan/inventory.py` over the source author's `readings/lane/*.new.out`). The 681 layout-`new` non-ok results are 602 distinct test methods:
  - `tests.test_wave_driver` 152, in 23 classes. Every one is a path absent under `docs/plumbrule/`: `GitFixture.setUp` makes `docs/impl-guides` through the bare segment at line 390, and `tests.test_wave_driver_2` (117) and `tests.test_wave_driver_routes` (16) reuse that fixture.
  - `tests.test_finding_guard_2` 92 (87 in `FindingGuardTestsShard2`) and `tests.test_finding_guard` 41: assertions on folded identities, and `ArtifactRootTests`, which builds both roots by hand.
  - `tests.test_round_close` 68 (35 in `RoundCloseProgressTests`, whose `setUp` holds the bare segments at lines 5081 to 5083) and `tests.test_round_close_2` 55.
  - `tests.test_round_evidence` 32, `tests.test_context_packet` 11, `tests.test_lifecycle_paths` 9 and `tests.test_report_preflight` 9.
- **Two sample adjudications** (`plan/standin_trace.py`):
  - `tests.test_finding_guard_2.AbandonedPlanningTests.test_a_card_in_a_guide_nothing_supersedes_and_nothing_verified_keeps_it_open` expects `docs/impl-guides/abandoned-impl-guide-20260201-1000.md#IMPL-01`. The guard prints that ref as a folded identity, while the rewrite turns the expectation into `docs/plumbrule/…`. It is an `identity()` literal.
  - `tests.test_context_packet.LosslessContextPacketTests.test_changed_digest_selects_every_recursive_original_for_full_read` receives `full_read_paths` listing one artifact twice, as `docs/audits/source.md` and `docs/plumbrule/audits/source.md`. `PacketBuilder.document` keys `documents` by the spelling a ref names: the card's Source refs arrive folded through the guard's card reader, while the linked refs keep the physical spelling. So one blob sits under two keys, and one of them names no file in layout `new`. This is the source's candidate product differential. IMPL-5 confirms or refutes it from the real seam, and IMPL-9 holds it under its filed ref.
- **Bare segments** (`plan/sites.py`, `plan/runs/lane-sites.txt`): 38 constants in eight lane modules, classified in `## Bare-segment classification at the planning base`. Under the stand-in, the four classified keys' tests were already `ok` in layout `new`, with one exception: `RoundCloseProgressTests.test_toolkit_root_aliases_and_same_attempt_report_successor` erred, because it migrates a legacy fixture by hand. That is IMPL-2's to adjudicate.
- **The classification closes `OP-01`'s reading** (`pctl`, `plan/runs/op01-classified-standin.out`, restored afterwards). A stand-in seam keyed by module stem was measured: the 56 non-lane population modules in `NOT_IN_LANE`, the four classified keys in `NOT_A_LIFECYCLE_SEGMENT`, a module-level `def identity`, and `tests/__init__.py` naming the seam. With it, `OP-01`'s reading prints exactly the 28 `rewrite` sites, as a multiset, and nothing else. So IMPL-1's 28 rewrites take it to nothing. The reading compares `NOT_IN_LANE` by stem (`m not in X`), so a dotted key would leave the 45 non-lane sites printed.
- **Helpers a lane test reaches** (`plan/imports.py`). The 11 lane modules import from 17 non-lane `tests` modules. One helper spells a fixture guide through a bare segment: `tests/test_codex_native_flow.py:108` in `NativeFlowTests.setup_guide`. `tests.test_round_evidence.RoundEvidenceTests.test_native_declaration_rederives_the_retry_pair` drives it with `grouped=True`. That test was `ok` under the stand-in, because its guide silently stayed under the legacy root. IMPL-5 writes the segment as a full literal, so the test exercises layout `new`.
- **What the clause rule reaches** (`plan/runs/op03-standin-rule.txt`, on `pstand3`). A stand-in check inside `_finding_class_declarations` reddens 19 checks of `tests/test_falsifiable_card_contract.py`:
  - `FindingClassReaderTests.test_class_reader_refuses_duplicate_clauses_and_invalid_effects`, 9 subtests;
  - `FindingClassReaderTests.test_op01_fixtures_pin_each_reader_value`;
  - `FindingClassTemplateTests.test_each_worked_block_declares_all_rows_and_one_removed_clause_reddens`, the parent and all six templates;
  - `TemplateTableShapeTests.test_a_worked_sweep_off_its_value_form_is_named_by_its_effect_row`, through its `WORKED` fixture;
  - `StagedFindingClassTests.test_staged_instance_only_source_reddens_and_class_wide_passes`.

  Seven fixture rows in six end-to-end modules publish `CR-` or `IV-` rows through the staged gate, and each already carries a `Class:` clause for that reason. The precedent is `61518a83`, the class rule's own unplanned integration repair. The rows: `tests/test_delivery_flow_e2e.py:310` (`_fixture_package`) and `:2791` (`DeliveryFlowFixture._mid_round_observation`), `tests/test_delivery_flow_e2e_4.py:80` (`_drive_iv`), `tests/test_delivery_flow_e2e_5.py:57` (`RecordOnlyFinalWaveTests.iv_finding`), `tests/test_consumer_chain_e2e.py:709` (`LayoutNewChainTests.iv_finding`), `tests/test_consumer_chain_e2e_5.py:41` (`DecisionSupplementChainCell.exercise_decision_supplement`) and `tests/test_replan_admission_e2e.py:65` (`head_ivs`). No lane module carries a `Class:` row, so the rule touches no lane-module fixture.
- **The templates, answer A measured** (`pstand3`). Three clauses were added to `pragmatic-review/SKILL.md`'s worked rows, and the same rows' example prose was trimmed: the file stays at 12,351 B. Its template subtest passes, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, `python3 tools/skill_payload_budget.py` exits 0 and `tests.test_artifact_roots` passes (3 tests).
- **What a new `tools/` module trips** (`pstand3`). A stub `tools/first_found_by.py` reddens `tests.test_continuous_mode_contract.StepOwnershipTests.test_every_shipped_tool_is_claimed_by_a_step`, naming `first_found_by.py`. Answer B's claim was then measured: a semicolon and the module's path in a code span, appended to the row `read open set and parked branches`, add 27 B (47,764 → 47,791 B). With it, `StepOwnershipTests` and `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests` pass (22 tests), the context check prints `context budget: check OK; 0 files changed`, and the `CLAUDE.md` context one-liner prints `(39444, 'delivery')` for `review-cycle/SKILL.md` (from `(39471, 'delivery')`).
- **What the fold-off control shows** (`pctl`, `plan/runs/fold-head-*.txt` and `fold-off-*.txt`). `plan/fold-off-control.patch` (SHA-256 `c4d7e6aa…`) makes the guard's `_canonical_artifact_path` return its input; legacy spellings never fold, so legacy outcomes cannot move. It was measured under the source author's naive stand-in over `tests.test_lifecycle_paths` and `tests.test_context_packet` (78 tests). With the fold, layout `new` has 20 red. Without it, layout `new` has 9 red and legacy 5: the five tests that build both layouts by hand. Disabling the fold removes layout-`new` reds while expectations are unmarked, because the unfolded output then matches the rewritten expectation. Once IMPL-2 to IMPL-5 mark the folded expectations, the same patch reddens them in layout `new` only. That makes it the anti-vacuity check against over-marking, which IMPL-2 to IMPL-5 and IMPL-9 run.
- **The source's negative control applies.** `git apply --check readings/negative-control-v156-cr02.patch` exits 0 at the planning base.
- **Context and size.**
  - At the planning base the `CLAUDE.md` context one-liner prints `(26302, 'delivery')` for `references/gate-depth.md`, and `[]` for `references/finding-class.md`, `CLAUDE.md`, `tools/concurrent_test_run.py`, `tools/report_preflight.py`, `tools/gate_depth.py`, `tests/__init__.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_round_close.py` and `tests/test_delivery_flow_e2e.py`.
  - The six templates print: `extended-code-review/SKILL.md` `(97444, 'review')`, `pragmatic-review/SKILL.md` `(142844, 'review')`, `redo-code-review/SKILL.md` `(20064, 'review')`, `latest-changes-review/SKILL.md` `(112948, 'review')`, `tests-review/SKILL.md` `(127402, 'review')` and `impl-verify/SKILL.md` `(25289, 'delivery')`. Their sizes are 14,843, 12,351, 20,152, 14,866, 14,907 and 47,205 B.
  - `python3 tools/skill_payload_budget.py` reports `impl-guide` at 47,953 B against the 48,000 B target, a pre-existing warning; no card touches that file. `CLAUDE.md` is 74,367 B.
  - The stand-in `references/gate-depth.md` sentence (+245 B, 2,988 → 3,233 B) moves two recorded context figures. The context check names `mandated_delivery_round.mandatory_path_bytes` (879,573 → 879,818) and `mandated_delivery_round.distinct_bytes` (433,294 → 433,539). `tests.test_skill_behaviour.ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` fails until they are re-recorded, and the one-liner then prints `(26057, 'delivery')`.
- **Version.** The toolkit read `16.12.57` from `version.txt` at the start of this run, and that is the version recorded above.
- **Whole-tree baseline.** `Ran 6275 tests in 561.6s across 151 modules (0 failed)`: `python3 tools/concurrent_test_run.py`, the 16.12.57 release gate at `ab4460c1b23c6f4d152f17c3617dc1364169df14` on this host. Its 151 timing records are at `jobs` 18, total 6,275 tests, and every `returncode` is 0. Later commits are the release commit, the spec, this source and its register. They change gate inputs (`version.txt`, `CHANGELOG.md`, `CLAUDE.md`), so no run is reused. The round's own integrated whole-tree run, at its result commit, is its measurement. IMPL-1, IMPL-6, IMPL-7 and IMPL-8 add tests, so the round's count rises.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261130-0909-structural-class-queue-and-iv01-carding.md#G-408`: "D1-B", item (2).
- `docs/audits/operator-decisions-20261201-0836-ldr-source-defaults.md`, `G-421-Q1` to `G-421-Q14`. Among them: Q3 keeps the lane at the brief's 11 modules (P1 not promoted), Q5 files a product defect instead of fixing it, Q9 names the negative control, Q13 keeps G-405, D8-B and G-408 items 3 and 4 out, and Q14 sets the round bound 20.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline; `high` stays with Claude.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. The seam goes to `tests/`, beside `tests/gate_scope.py` and `tests/support.py`, which hold the suite's other shared helpers. The counter goes to `tools/`, as `G-421-Q8` names it. IMPL-1's and IMPL-7's Contexts say why no existing module suffices.
- Memory: the operator's global instructions tell a planner launched by a stage brief not to read the vault, because the cycle coordinator owns memory. No project memory index exists for this worktree.

**Deviations from the source, with reasons.** None narrows a requirement:
1. **The identity marks are carded under `OP-01`, in wave 2.** `OP-02`'s Area lists "The identity literals of the 11 lane modules"; `OP-01`'s requested outcome already defines them ("except a literal marked `identity()`, which names a folded identity"). The brief directs that the seam absorb them before `OP-02` runs. So IMPL-2 to IMPL-5 cite `OP-01` and mark them, and IMPL-9 keeps every lane module in its Scope for the marks wave 2 leaves.
2. **`OP-03`'s rule reaches files the source did not count.** `E-13` counted no `SKILL.md` change and `E-11` said the rule needs "no new test entry point". Both stay true of the entry point; the measured reach is above. The six worked templates are IMPL-6's decision, and the seven end-to-end fixture rows are in its Scope.
3. **`tools/first_found_by.py` needs a step claim.** `review-cycle/SKILL.md`'s step table must claim every shipped tool (measured above); this is IMPL-7's decision.
4. **The `references/gate-depth.md` sentence moves two recorded context figures.** `E-13` recorded the headroom only. The integration owner re-records them (`## Open at planning`), and `ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` is red from IMPL-8's commit until that re-record (measured).
5. **Planner additions that make the source's requirements checkable.** IMPL-1 adds:
   - bytecode isolation, so a rewritten module never reaches a legacy import;
   - the selector reaching only the process it selects, so a nested gate reader stays as shipped;
   - an unknown selector refused by name;
   - stale-key refusals in both tables.

   IMPL-8 adds the `STALE`, `FLAKE` and `LANE` records beside the source's `DIFFERENTIAL` and `HELD`. They make "a held entry that no longer differs fails as stale" and "named a flake" readable. IMPL-2 to IMPL-5 and IMPL-9 add the fold-off control against over-marking, and IMPL-9's L9 reads the lane's exit status and summary, because `OP-02`'s cell prints nothing when the runner refuses or crashes.
6. **The product-differential filing route.** `KNOWN_DIFFERENTIAL` holds exact refs of filed findings, and an implementation card cannot write a pragmatic-review report. So the coordinator files each product differential wave 2 reports through the P1 route between waves 2 and 3, and hands each exact ref to Agent 8 through `prepare --decisions`. A product differential that IMPL-9 meets without a supplied ref stops it `blocked`, naming the test, both outcomes and the mechanism. This is the `G-403` (9) shape of the consumer-chain guide.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **Three waves.**
   - Wave 1: Agent 1, native Claude at `high`, runs IMPL-1.
   - Wave 2: six delegated agents at `standard`, one card each, IMPL-2 to IMPL-7, on disjoint files.
   - Wave 3: one delegated agent at `standard`, IMPL-8 then IMPL-9.
   - The wave 1 → 2 boundary is forced by dependency (IMPL-2 to IMPL-5 need the seam) and by file ownership (IMPL-1 rewrites the bare segments of seven lane modules that wave 2 owns). It is also forced by the delegation scope, because one agent cannot carry both runtimes, which is also why IMPL-6 and IMPL-7 cannot join wave 1. The wave 2 → 3 boundary is relation 1: IMPL-9's lane run measures every lane-module byte wave 2 rewrites.
2. **Helper ownership.** Each wave-2 card owns its lane modules; IMPL-5 also owns `tests/test_codex_native_flow.py` for its one reached bare segment. A cause found in any other file is a residual the card reports, never a cross-card edit. IMPL-9 then owns the 11 lane modules and the 17 helper modules they import, so it can complete any residual seam spelling.
3. **The four wave relations, derived:**
   - Relation 1: IMPL-9's lane reading and its controls are measurements over every lane-module byte IMPL-2 to IMPL-5 rewrite, so IMPL-9 takes wave 3. IMPL-1's census measures `tests/*.py` at its own result; every wave-2 card keeps it green, and IMPL-7's new test module builds no Git fixture, so it stays outside the population.
   - Relation 2: IMPL-9 fills the `KNOWN_DIFFERENTIAL` table IMPL-8 adds and runs the lane IMPL-8 builds. Neither file is a lifecycle artifact, but the two cards share one agent anyway.
   - Relation 3, derived by running the readers that hold the values:
     - IMPL-6's rule moves 19 checks in its own test file, the 16 worked template rows (decision) and seven end-to-end fixture rows (its Scope).
     - IMPL-7's module moves `StepOwnershipTests`' claimed set (decision).
     - IMPL-8's sentence moves two recorded context figures (the integration owner).
     - IMPL-1's tables move nothing recorded elsewhere.
     - No card changes `pyproject.toml`, a fixture under `tests/fixtures/` or a payload figure.
   - Relation 4: no card removes anything another card measures.
4. **No claim conflicts.** IMPL-1 claims the seam and the bare segments. IMPL-2 to IMPL-5 claim disjoint module groups. IMPL-6 claims the rule, IMPL-7 the counter, IMPL-8 the runner's lane and IMPL-9 the residuals. IMPL-6's rule reaches no lane-module fixture, because no lane module carries a `Class:` row.
5. **A per-card lead beside the source's reading.** `OP-01`'s reading reaches its target in wave 1, so IMPL-2 to IMPL-5 each also read a lead their own work moves: the `identity()` marks and the rewritable lifecycle literals of their modules. `OP-02`'s and `OP-03`'s readings are each shared by two cards, and each card adds a lead of its own.
6. **Scope floor, derived.** Each Area cell's tracked paths are covered:
   - `OP-01`'s are `tests/__init__.py` and the eight bare-segment modules, all IMPL-1's. IMPL-2 to IMPL-5 cite `OP-01` too and leave those paths to IMPL-1, as each card's Context says.
   - `OP-02`'s are `tools/concurrent_test_run.py`, `references/gate-depth.md`, `CLAUDE.md` and `tests/test_concurrent_test_run.py` (IMPL-8), and the lane modules' identity literals (IMPL-9). IMPL-8 and IMPL-9 name each other's paths.
   - `OP-03`'s are `references/finding-class.md`, `tools/report_preflight.py` and `tests/test_falsifiable_card_contract.py` (IMPL-6). `CLAUDE.md` is "the OP-02 bullet", so IMPL-8 writes it (`G-421-Q10`: one bullet). The two new files are IMPL-7's.
   - Of the tracked `tests/*.py` that name a scoped file, only the template, fixture and census readers bind a value to it, and each sits in its card's Scope or Definition of Done.
7. **Gate reader.** IMPL-1 scopes `tests/test_finding_guard.py` and IMPL-4 scopes both finding-guard modules. IMPL-6 scopes `tests/test_falsifiable_card_contract.py`. IMPL-9 scopes both finding-guard modules, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py` and `tests/test_runtime_execution_contract.py`. Each declares them in `**Gate reader:**`.
8. **Whole-tree readers, named.** Each Definition of Done names the reader classes that read its files, derived by `plan/readers_of.py`, `plan/path_readers.py` and `plan/glob_readers.py` (AST scans of `tests/*.py`), and the corpus sweeps whose live subject holds them. New tests compare exact values with `assertEqual`, and a text-presence assertion on `CLAUDE.md` or a `SKILL.md` declares `PROSE_CONTRACT_SUBJECT`.
9. **No product behaviour change.** Three `tools/` files change: `tools/concurrent_test_run.py` (the runner), `tools/report_preflight.py` (the staged reader) and the new `tools/first_found_by.py`. No other `tools/` or `references/*.py` byte moves (`G-421-Q5`). The end-to-end modules run at the round's result commit as regression checks, one module per process: `tests.test_consumer_chain_e2e` and `_2` to `_10`, `tests.test_delivery_flow_e2e` and `_2` to `_6`, `tests.test_admission_parity_e2e` with `_2` and `_3`, `tests.test_replan_admission_e2e` with `_2`, `tests.test_repair_round_label_e2e` with `_2`, `tests.test_protected_on_demand_e2e` with `_2`, and `tests.test_foreign_repo_gate`.

Source assumptions carried into the cards:
- `A-01`: a lane test that reads a fixture data file under `tests/fixtures/` surfaces on its module's layout-`new` run. IMPL-2 to IMPL-5 name it as a residual, and IMPL-9 adjudicates it.
- `A-02`: the `cycle-state` root needs no rewrite; the seam rewrites the two artifact roots only.
- `A-03`: the price comes from recorded timings; IMPL-9 records the lane's own measured time, alone and inside `full`.
- `A-04`: product defects beyond the context-packet candidate are unknown; each is filed and held, never fixed here.

## Open at planning

- **IMPL-6's and IMPL-7's decisions.** The coordinator answers both before wave 2 is prepared, in a decision register. The answers bind the two cards' Definition-of-Done bullets on `SKILL.md` sizes and reach Agents 6 and 7 through `prepare --decisions`.
- **Filing between waves 2 and 3.** IMPL-2 to IMPL-5 each list their residual product differentials. The coordinator files each confirmed one through the P1 route, as a pragmatic-review `CR-` row carrying `First found by: differential`, and commits it before wave 3 is prepared. Each exact ref then reaches Agent 8 through `prepare --decisions`. If no product differential is confirmed, nothing is filed and `KNOWN_DIFFERENTIAL` ships empty; its self-tests then use a planted entry.
- **From wave 2's integration on, the staged gate refuses a new `CR-`, `LCR-` or `IV-` row without the clause.** That binds the coordinator's P1 filing, this cycle's verification report (its `IV-` rows) and any review written afterwards.
- **The seed boundary.** `SEED` covers v130 to v157. If a pragmatic review is committed before IMPL-7 integrates, `SEED` covers it too, unless its rows already carry the clause.
- **The executor act's invocation.** `X-10` binds `claude-code:04987605-2793-42c9-8947-388e1b544925`, and this planning run's environment carries that session id. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act, or runs those agents natively at their tier.
- **The round bound.** 20, `G-421-Q14`; the parent plan's `**Budget decision:**` carries it.
- **A context re-record is owed.** IMPL-8's `references/gate-depth.md` sentence moves `mandated_delivery_round.mandatory_path_bytes` and `distinct_bytes`. The final close's `context` step re-records and commits them, followed by the second pass the `CLAUDE.md` gotcha names, if the first one moves its own provenance. Writers never run `python3 tools/context_budget_rerecord.py apply`. If a decision answer B grows a template, the same step re-records that growth too.
- **A toolkit defect a card exposes** stops that card `blocked`, naming it. A card does not repair code outside its own Scope, and never changes another card's file.
- **The P1 targeted gate.** A P1 commit that stages a non-`.py` path outside `docs/` runs every test module: `CLAUDE.md`, `references/*.md`, a `SKILL.md` or `tests/fixtures/`. Writers never commit, so this binds only the integration owner.
- **Delegated sandboxes.** A Codex `workspace-write` sandbox may refuse `ps`, a disposable clone outside the worktree, or a managed probe worktree. A check the sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure, and the final close runs it. The verifier re-runs every negative control in its own scratch clone regardless.
- **Host load in wave 2.** Four agents run whole lane modules in both layouts, each module up to about 256 s at `jobs` 18 (`tests.test_wave_driver_2`). Each agent runs one module process at a time.
- **A gate under load.** At the baseline, the slowest modules on this host were `tests.test_consumer_chain_e2e_5` (318.1 s) and `tests.test_consumer_chain_e2e` (285.1 s), at `jobs` 18. The lane adds about +50 to 60 s of wall time to `full` (`E-08`). A timeout or error under load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- **The release step.** `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change once, after every card is verified and `CLAUDE.md`'s readers run (`G-162`, `G-175`). No card adds a skill, so `./install.sh` links nothing new.
- **Evidence retention.** Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. Its `ldr/` folder holds this guide's planning evidence, the stand-ins, both control patches and the probes the verifier may re-run.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 60 refs `finding_guard.py open` lists at the planning base;
- the specification's P1 (widening the lane to all 61 non-seam modules), P2 (splitting `review`) and P3 (retiring hand-written two-layout tests), unanswered and not promoted;
- G-405, D8-B and `G-408` items (3) and (4) (`G-421-Q13`);
- the `cycle-state` roots and fixture data files under `tests/fixtures/` (`A-01`, `A-02`), unless a lane test reads one;
- repairing any product differential the lane finds: it is filed and held (`G-421-Q5`);
- any committed report: the clause is prospective.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01` | Every test process imports `tests/__init__.py`, which reads `PLUMBRULE_TEST_ARTIFACT_LAYOUT` and, under `new`, installs `tests/artifact_layout.py`'s hook before a lane module loads. The release gate, `python3 tools/concurrent_test_run.py` at depth `full`, runs `tests/test_artifact_layout.py`. IMPL-1, Agent 1; IMPL-2 to IMPL-5, Agents 2 to 5 | `OP-01`'s reading; leads L1 to L5; the census test | Orchestrator integration owner |
| `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-02` | `python3 tools/concurrent_test_run.py` at depth `full`, and with `--layout-differential`, starts a second child per lane member under the selector, re-runs a differing test alone, and prints and exits on the records. IMPL-8 and IMPL-9, Agent 8 | `OP-02`'s reading; leads L8 and L9; the negative and fold-off controls | Orchestrator integration owner |
| `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-03` | A source or verification report staged through `tools/lifecycle_gate_dispatch.py` reaches `tests.test_falsifiable_card_contract.StagedFindingClassTests`, which calls `report_preflight.finding_class_errors`. `python3 tools/first_found_by.py` prints the per-release counts. IMPL-6, Agent 6; IMPL-7, Agent 7 | `OP-03`'s reading; leads L6 and L7 | Orchestrator integration owner |

No reading opens another repository, and no test reads one: every repository a test builds is synthetic, under a temporary directory it deletes.

## Bare-segment classification at the planning base

`OP-01`'s reading prints 38 `path:line` constants in the 11 lane modules (`plan/runs/lane-sites.txt`). The planner read each site. `rewrite` means IMPL-1 writes the segment as a full path literal (`root / "docs" / "audits"` → `root / "docs/audits"`), which the hook then moves under `docs/plumbrule/`. `classify` means IMPL-1 keys the site's `path:function` in `NOT_A_LIFECYCLE_SEGMENT` with the reason given.

| Site | Function | Disposition | Reason |
|---|---|---|---|
| `tests/test_round_close.py:886` | `setUp` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_close.py:899` | `write_report` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_close.py:1030` | `test_two_open_sets_give_the_digest_and_the_left_and_entered_lists` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_close.py:1162` | `test_a_guard_that_prints_no_open_row_refuses_rather_than_writing_an_empty_set` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_close.py:1919` | `setUp` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_close.py:1920` | `setUp` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_close.py:1936` | `setUp` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_close.py:5081` | `setUp` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_close.py:5082` | `setUp` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_close.py:5083` | `setUp` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_close.py:5343` | `test_toolkit_root_aliases_and_same_attempt_report_successor` | classify | the test migrates its own legacy fixture into `docs/plumbrule/` by hand; the segment names the moved kinds, which its subject, the alias across a move, needs in both lane layouts |
| `tests/test_round_close.py:5343` | `test_toolkit_root_aliases_and_same_attempt_report_successor` | classify | the test migrates its own legacy fixture into `docs/plumbrule/` by hand; the segment names the moved kinds, which its subject, the alias across a move, needs in both lane layouts |
| `tests/test_wave_driver.py:390` | `setUp` | rewrite | `GitFixture.setUp`, the fixture `tests.test_wave_driver_2` and `tests.test_wave_driver_routes` reuse |
| `tests/test_wave_driver.py:4030` | `test_the_newest_stamped_guide_carries_distinct_card_headings` | classify | the test globs this repository's own committed guides under `ROOT`, which the toolkit keeps under its legacy root; not a fixture path |
| `tests/test_wave_driver_2.py:649` | `test_close_round_captures_orchestrator_commits_made_before_integration` | rewrite | a fixture path under the test's temporary root |
| `tests/test_wave_driver_2.py:988` | `test_real_single_wave_collection_is_admitted_from_the_handover_base` | rewrite | a fixture path under the test's temporary root |
| `tests/test_wave_driver_2.py:3921` | `test_launch_verify_binds_all_guide_source_paths` | rewrite | a fixture path under the test's temporary root |
| `tests/test_wave_driver_2.py:3923` | `test_launch_verify_binds_all_guide_source_paths` | rewrite | a fixture path under the test's temporary root |
| `tests/test_wave_driver_2.py:5882` | `test_wholly_refused_workstream_is_not_selected_for_collect` | rewrite | a fixture path under the test's temporary root |
| `tests/test_wave_driver_2.py:6410` | `test_close_refreshes_integration_capture_and_keeps_prior_on_failure` | rewrite | a fixture path under the test's temporary root |
| `tests/test_wave_driver_routes.py:490` | `test_between_collection_commit_uses_integration_only_collect_route` | rewrite | a fixture path under the test's temporary root |
| `tests/test_wave_driver_routes.py:683` | `test_leading_gap_skips_equal_base_and_lifecycle_only_changes` | rewrite | a fixture path under the test's temporary root |
| `tests/test_wave_driver_routes.py:763` | `test_target_iv_replan_initial_feedback_resolves_only_with_unspent_verification` | rewrite | a fixture path under the test's temporary root |
| `tests/test_finding_guard.py:2260` | `symlinked_audit_directory` | rewrite | the symlinked audit-directory fixture; in layout `new` its parent directory is IMPL-4's |
| `tests/test_finding_guard.py:5998` | `test_the_pool_route_and_the_serial_route_return_the_same_parse` | rewrite | the fan-out corpus the parse subprocess reads |
| `tests/test_finding_guard.py:5999` | `test_the_pool_route_and_the_serial_route_return_the_same_parse` | rewrite | the fan-out corpus the parse subprocess reads |
| `tests/test_report_preflight.py:1581` | `test_both_readers_refuse_malformed_source_tuples_and_author_mutations` | classify | a substring each mutation replaces inside a Source path the hook has already rewritten; it joins no path |
| `tests/test_report_preflight.py:1583` | `test_both_readers_refuse_malformed_source_tuples_and_author_mutations` | classify | a substring each mutation replaces inside a Source path the hook has already rewritten; it joins no path |
| `tests/test_report_preflight.py:1585` | `test_both_readers_refuse_malformed_source_tuples_and_author_mutations` | classify | a substring each mutation replaces inside a Source path the hook has already rewritten; it joins no path |
| `tests/test_report_preflight.py:1586` | `test_both_readers_refuse_malformed_source_tuples_and_author_mutations` | classify | a substring each mutation replaces inside a Source path the hook has already rewritten; it joins no path |
| `tests/test_report_preflight.py:1586` | `test_both_readers_refuse_malformed_source_tuples_and_author_mutations` | classify | a substring each mutation replaces inside a Source path the hook has already rewritten; it joins no path |
| `tests/test_report_preflight.py:1962` | `repository` | rewrite | a fixture path under the test's temporary root |
| `tests/test_context_packet.py:1512` | `repository` | classify | the hand-built two-layout helper joins the segment to its own `artifact_root` parameter, so each `OnDemandArtifactRootTests` case builds the layout it names in both lane layouts |
| `tests/test_context_packet.py:1513` | `repository` | classify | the hand-built two-layout helper joins the segment to its own `artifact_root` parameter, so each `OnDemandArtifactRootTests` case builds the layout it names in both lane layouts |
| `tests/test_round_evidence.py:940` | `test_a_minute_stamped_capture_is_owned_by_its_directory_boundary` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_evidence.py:941` | `test_a_minute_stamped_capture_is_owned_by_its_directory_boundary` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_evidence.py:3551` | `test_an_integration_repair_adopts_a_named_writer_s_path_and_names_it` | rewrite | a fixture path under the test's temporary root |
| `tests/test_round_evidence.py:3552` | `test_an_integration_repair_adopts_a_named_writer_s_path_and_names_it` | rewrite | a fixture path under the test's temporary root |

The four keys: `tests/test_round_close.py:test_toolkit_root_aliases_and_same_attempt_report_successor`, `tests/test_wave_driver.py:test_the_newest_stamped_guide_carries_distinct_card_headings`, `tests/test_report_preflight.py:test_both_readers_refuse_malformed_source_tuples_and_author_mutations` and `tests/test_context_packet.py:repository`. Ten constants are classified and 28 rewritten.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One test-side layout seam: a selector, an import hook over `tests.*` modules, and the population census | IMPL-1 | `tests/artifact_layout.py`, `tests/__init__.py` | IMPL-2 to IMPL-5, IMPL-8, IMPL-9 |
| `identity()`, the marker that keeps a folded identity unrewritten | IMPL-1 | `tests/artifact_layout.py` | IMPL-2 to IMPL-5, IMPL-9 |
| The layout-differential lane and its records | IMPL-8 | `tools/concurrent_test_run.py` | IMPL-9; every later `full` gate |
| `KNOWN_DIFFERENTIAL`, a product differential held under its filed ref | IMPL-8 | `tests/artifact_layout.py` | IMPL-9 |
| The `First found by:` clause on `CR-`, `LCR-` and `IV-` rows | IMPL-6 | `references/finding-class.md`, `tools/report_preflight.py` | every new source and verification report; the coordinator's P1 filing |
| A code-owned seed and per-release counter | IMPL-7 | `tools/first_found_by.py` | later releases |

**Note:** IMPL-1 creates the seam in wave 1, before IMPL-2 to IMPL-5 adapt the lane modules in wave 2, and IMPL-8 builds the lane in wave 3 before IMPL-9 runs it.

## Cards

### IMPL-1: the layout seam `tests/artifact_layout.py` — the selector, the import hook over `tests.*` modules, `identity()`, the population rule with `LANE`, `NOT_IN_LANE` and `NOT_A_LIFECYCLE_SEGMENT`, its installation in `tests/__init__.py`, the census and self-tests in `tests/test_artifact_layout.py`, and the 38 lane bare segments rewritten or classified

**Source:** `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — the layout seam
**Wave:** 1
**Reasoning tier:** high
**Gate reader:** `tests/test_finding_guard.py`
**Test baseline:** `Ran 6275 tests in 561.6s across 151 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ab4460c1b23c6f4d152f17c3617dc1364169df14` on this host by the 16.12.57 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_round_close` 148.4 s (187 tests), `tests.test_wave_driver` 150.0 s (181 tests), `tests.test_wave_driver_2` 255.8 s (117 tests), `tests.test_wave_driver_routes` 30.7 s (19 tests), `tests.test_finding_guard` 46.5 s (178 tests), `tests.test_report_preflight` 48.5 s (72 tests), `tests.test_context_packet` 26.0 s (56 tests), `tests.test_round_evidence` 159.4 s (234 tests), `tests.test_concurrent_test_run` 2.9 s (54 tests), `tests.test_lifecycle_gate_dispatch` 68.0 s (125 tests), `tests.test_gate_reader_scope_contract` 3.4 s (23 tests), `tests.test_lightweight_contract` 15.8 s (130 tests), `tests.test_probe_runner` 28.9 s (169 tests), `tests.test_version_consistency` 0.4 s (32 tests), `tests.test_artifact_layout` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

The suite runs layout `new` almost nowhere: 61 of 4,525 tests in the 67 lifecycle test modules name `docs/plumbrule/` (`E-03`). Its one layout seam, `DeliveryFlowFixture.artifact_root`, serves six end-to-end modules (`E-04`). Every other module spells its fixture paths as literals, so no switch can move it. A literal rewrite alone misses the 38 lane bare segments (`E-05`), the cause of most of the 366 path-absent failures of the naive stand-in (`E-06`).

No existing module can carry the seam:
- `tests/test_delivery_flow_e2e.py`'s `rooted()` and `artifact_root` are a per-fixture parameter. `G-421-Q1` refuses routing the 2,042 legacy literals of the 11 modules through it.
- `tests/gate_scope.py` declares gate classes and must stay unrewritten. `tests/support.py` loads the guard.
- `tests/__init__.py` is the suite's single entry point, so it installs the hook, while the seam itself lives in its own module that the census and the runner can import.

This card owns all of `OP-01`'s Area: the new seam and its census, `tests/__init__.py`, and the eight lane modules holding bare segments. IMPL-2 to IMPL-5 then adapt the lane modules' remaining literals in wave 2. The census population at the planning base is the source author's 67 modules (`…/ldr/readings/layout_census.out`). Its `NOT_IN_LANE` entries fall into three reasons:
- the six seam modules build both layouts through `DeliveryFlowFixture.artifact_root`;
- `tests/test_outcome_measurement_recovery.py` builds layout `new` itself;
- the other 49 are outside `G-421-Q3`'s lane: widening it is the specification's P1, unanswered and not promoted.

#### Reading at guide time

`docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.artifact_layout';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;X=set(getattr(M,'NOT_IN_LANE',{}));N=getattr(M,'NOT_A_LIFECYCLE_SEGMENT',{});K=('lifecycle_paths','_canonical_artifact_path','canonical_ref');R={p.stem for p in [*Path('tools').glob('*.py'),Path('references/finding_guard.py')] if any(k in p.read_text(encoding='utf-8') for k in K)};T={p.stem:ast.parse(p.read_text(encoding='utf-8')) for p in sorted(Path('tests').glob('*.py'))};C=lambda t:[n.value for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str)];I=lambda t:any(isinstance(n,ast.Call) and any(getattr(a,'value',None)=='init' or isinstance(a,(ast.List,ast.Tuple)) and any(getattr(e,'value',None)=='init' for e in a.elts) for a in n.args) or isinstance(n,ast.Tuple) and n.elts and getattr(n.elts[0],'value',None)=='init' for n in ast.walk(t));H=lambda t:{n.module.split('.',1)[1] for n in ast.walk(t) if isinstance(n,ast.ImportFrom) and (n.module or '').startswith('tests.')}.union(a.name for n in ast.walk(t) if isinstance(n,ast.ImportFrom) and n.module=='tests' for a in n.names);D=lambda t:any(isinstance(n,ast.ImportFrom) and (n.module=='tools' and any(a.name in R for a in n.names) or (n.module or '').startswith('tools.') and n.module.split('.')[1] in R) or isinstance(n,ast.Import) and any(a.name.startswith('tools.') and a.name.split('.')[1] in R for a in n.names) for n in ast.walk(t)) or any(v.endswith('finding_guard.py') for v in C(t));L=lambda t:any(k in v for v in C(t) for k in ('docs/audits/','docs/impl-guides/','docs/plumbrule/'));P=[m for m,t in T.items() if m.startswith('test_') and m not in X and D(t) and L(t) and (I(t) or any(I(T[h]) for h in H(t) if h in T))];W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};[print(f'tests/{m}.py:{n.lineno}') for m in P for w in [W(T[m])] for n in sorted((n for n in ast.walk(T[m]) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.rstrip('/') in ('audits','impl-guides')),key=lambda n:n.lineno) if f'tests/{m}.py:'+w.get(id(n),'<module>') not in N];q=Path('tests/artifact_layout.py');A=ast.parse(q.read_text(encoding='utf-8')) if q.exists() else None;(A is not None and any(isinstance(f,ast.FunctionDef) and f.name=='identity' for f in A.body) and 'artifact_layout' in Path('tests/__init__.py').read_text(encoding='utf-8') and not X.intersection(('test_round_close','test_round_close_2','test_wave_driver','test_wave_driver_2','test_wave_driver_routes','test_finding_guard','test_finding_guard_2','test_report_preflight','test_context_packet','test_lifecycle_paths','test_round_evidence'))) or print('tests/artifact_layout.py')"` — from the toolkit root. An AST walk of `tests/*.py`, with table membership and the owner's definitions read as AST values. Proxy: three substring or constant tests stand in for "lifecycle test module": a string constant containing `docs/audits/`, `docs/impl-guides/` or `docs/plumbrule/` stands in for "spells a lifecycle path", a `tools` source naming `lifecycle_paths`, `_canonical_artifact_path` or `canonical_ref` for "lifecycle reader", and an `"init"` call argument for "builds a Git fixture"; negative control: a planted `tests/test_planted_layout.py` importing `tools.round_close`, calling `git init` and spelling only `"docs/audit-trail/x.md"` and `"auditsy"` → the same 84 lines, nothing added (E-14); unreached: {`tests/artifact_layout.py`}. Positive control: the same module spelling `"docs/audits/x.md"` and `"audits"` → adds `tests/test_planted_layout.py:9`. The stand-in seam `…/ldr/readings/standin_artifact_layout.py` (all 56 `path:function` keys classified, `identity` defined, `tests/__init__.py` naming it) → no output. Without `identity`, or with `test_round_close` in `NOT_IN_LANE` → `tests/artifact_layout.py` (E-14)

Value at emission: 84 instances: `tests/test_codex_native_flow.py:108`, `tests/test_codex_wave.py:2182`, `tests/test_codex_wave.py:2263`, `tests/test_codex_wave.py:2669`, `tests/test_codex_wave.py:4468`, `tests/test_context_packet.py:1512`, `tests/test_context_packet.py:1513`, `tests/test_falsifiable_card_contract.py:5651`, `tests/test_finding_guard.py:2260`, `tests/test_finding_guard.py:5998`, `tests/test_finding_guard.py:5999`, `tests/test_foreign_repo_gate.py:166`, `tests/test_foreign_repo_gate.py:167`, `tests/test_foreign_repo_gate.py:444`, `tests/test_foreign_repo_gate.py:462`, `tests/test_foreign_repo_gate.py:747`, `tests/test_foreign_repo_gate.py:887`, `tests/test_foreign_repo_gate.py:925`, `tests/test_foreign_repo_gate.py:926`, `tests/test_foreign_repo_gate.py:1178`, `tests/test_foreign_repo_gate.py:1220`, `tests/test_foreign_repo_gate.py:2181`, `tests/test_foreign_repo_gate.py:2200`, `tests/test_foreign_repo_gate.py:2219`, `tests/test_goal_loop_contract.py:230`, `tests/test_inner_redispatch.py:2093`, `tests/test_inner_redispatch.py:2122`, `tests/test_inner_redispatch.py:2150`, `tests/test_inner_redispatch.py:2220`, `tests/test_inner_redispatch.py:2221`, `tests/test_lifecycle_gate_dispatch.py:1872`, `tests/test_measurement_corrections.py:148`, `tests/test_measurement_corrections.py:148`, `tests/test_report_content_contract_3.py:285`, `tests/test_report_kit.py:46`, `tests/test_report_kit.py:397`, `tests/test_report_preflight.py:1581`, `tests/test_report_preflight.py:1583`, `tests/test_report_preflight.py:1585`, `tests/test_report_preflight.py:1586`, `tests/test_report_preflight.py:1586`, `tests/test_report_preflight.py:1962`, `tests/test_resume_closures.py:1133`, `tests/test_resume_closures.py:1133`, `tests/test_round_close.py:886`, `tests/test_round_close.py:899`, `tests/test_round_close.py:1030`, `tests/test_round_close.py:1162`, `tests/test_round_close.py:1919`, `tests/test_round_close.py:1920`, `tests/test_round_close.py:1936`, `tests/test_round_close.py:5081`, `tests/test_round_close.py:5082`, `tests/test_round_close.py:5083`, `tests/test_round_close.py:5343`, `tests/test_round_close.py:5343`, `tests/test_round_close_outcome_resume.py:693`, `tests/test_round_close_outcome_resume.py:693`, `tests/test_round_evidence.py:940`, `tests/test_round_evidence.py:941`, `tests/test_round_evidence.py:3551`, `tests/test_round_evidence.py:3552`, `tests/test_runtime_execution_contract.py:11264`, `tests/test_runtime_execution_contract.py:13638`, `tests/test_runtime_execution_contract.py:13639`, `tests/test_skill_behaviour.py:2126`, `tests/test_skill_behaviour.py:2163`, `tests/test_skill_behaviour.py:6297`, `tests/test_source_field_census.py:1172`, `tests/test_source_field_census.py:1261`, `tests/test_source_field_census.py:1261`, `tests/test_terminal_effect_gate.py:469`, `tests/test_wave_driver.py:390`, `tests/test_wave_driver.py:4030`, `tests/test_wave_driver_2.py:649`, `tests/test_wave_driver_2.py:988`, `tests/test_wave_driver_2.py:3921`, `tests/test_wave_driver_2.py:3923`, `tests/test_wave_driver_2.py:5882`, `tests/test_wave_driver_2.py:6410`, `tests/test_wave_driver_routes.py:490`, `tests/test_wave_driver_routes.py:683`, `tests/test_wave_driver_routes.py:763`, `tests/artifact_layout.py`; target: 0

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Re-run at the planning base `6540e2ec`, it prints the same 84 lines. This lead reads the seam's own values, which the cell does not:

`tests/artifact_layout.py` — From the repository root run `python3 -c "import sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.artifact_layout';m=__import__(S,fromlist=['x']) if u.find_spec(S) else None;g=lambda n,d=None:getattr(m,n,d) if m else d;P=g('lifecycle_test_population');U=g('unplaced_modules');C=g('unclassified_segments');print({'lane':sorted(g('LANE',())),'population':len(P(Path('.'))) if P else 'absent','not_in_lane':len(dict(g('NOT_IN_LANE',{}))),'unplaced':U(Path('.')) if U else 'absent','unclassified':C(Path('.')) if C else 'absent','segments':sorted(dict(g('NOT_A_LIFECYCLE_SEGMENT',{})))})"`. It prints six keys:
- `lane`: the sorted `LANE` names;
- `population`: how many modules `lifecycle_test_population` returns for the live tree;
- `not_in_lane`: the number of `NOT_IN_LANE` keys;
- `unplaced`: what `unplaced_modules` returns, a population module in neither table and every stale key;
- `unclassified`: what `unclassified_segments` returns, a lane-module bare segment outside `NOT_A_LIFECYCLE_SEGMENT` and every stale key;
- `segments`: the sorted `NOT_A_LIFECYCLE_SEGMENT` keys.

At the planning base it prints `{'lane': [], 'population': 'absent', 'not_in_lane': 0, 'unplaced': 'absent', 'unclassified': 'absent', 'segments': []}`. Every key is an exact structural reading of the module's own values.

#### What to do

1. Create `tests/artifact_layout.py`, the seam. It holds:
   - **The selector.** `PLUMBRULE_TEST_ARTIFACT_LAYOUT` reads `legacy`, the default when absent, or `new`; any other value refuses by name, the variable and the value.
   - **The roots.** Take them from `tools.lifecycle_paths` (`ARTIFACT_ROOTS`, `TOOLKIT_ROOT`), never a second literal list.
   - **The hook.** A meta-path finder with a source loader compiles every `tests.*` module from its source with its `str` constants rewritten, f-string constant parts included. A root occurrence is `docs/audits` or `docs/impl-guides` with or without a trailing slash, not preceded by a word character or `/`, and not continued by a path character. It becomes `docs/plumbrule/audits` or `docs/plumbrule/impl-guides`. A spelling already under `docs/plumbrule/` stays as it is, as do `docs/audit-trail/x.md` and `docs/auditsy`. `tests` itself, `tests.artifact_layout` and `tests.gate_scope` are never rewritten, and nothing outside `tests.*` is.
   - **Bytecode isolation.** Under `new`, the loader compiles from source even when a valid `__pycache__` entry exists, and writes nothing a legacy import reads. A rewritten code object must never reach a legacy run: the full gate writes bytecode, and the lane's two children of one module may run at once.
   - **`identity(ref)`, a module-level `def`.** `OP-01`'s Read how cell requires exactly that form: an import alias or a lambda does not satisfy it. The hook leaves a constant that is a direct argument of a call to `identity` unrewritten, whether called by name or as an attribute. `identity` returns the folded identity of its argument through `tools.lifecycle_paths.canonical_ref`, so a name bound to a rewritten constant also folds, while a sentence-shaped literal keeps its legacy spelling.
   - **Module keys.** `LANE`, `NOT_IN_LANE` and the population key a module by its bare stem (`test_round_close`), the form `OP-01`'s Read how cell compares (`m not in X`, with `m` a file stem). A dotted key would leave every non-lane module's bare segments printed. The runner adds the `tests.` package itself.
   - **`LANE`.** The 11 modules `G-421-Q3` names: `test_round_close`, `test_round_close_2`, `test_wave_driver`, `test_wave_driver_2`, `test_wave_driver_routes`, `test_finding_guard`, `test_finding_guard_2`, `test_report_preflight`, `test_context_packet`, `test_lifecycle_paths` and `test_round_evidence`.
   - **`lifecycle_test_population(root)`.** `E-03`'s rule as code: the same three predicates as `OP-01`'s Read how cell (a direct lifecycle-reader import, an `"init"` Git fixture in the module or one `tests` module it imports, and a lifecycle path in a string constant).
   - **`NOT_IN_LANE: dict[str, str]`.** Every population module outside `LANE`, by stem, with one non-blank reason each (`#### Context`).
   - **`NOT_A_LIFECYCLE_SEGMENT: dict[str, str]`.** The four `classify` keys of `## Bare-segment classification at the planning base`, each with its reason.
   - **`unplaced_modules(root)` and `unclassified_segments(root)`.** They return what L1 reads, and each also returns a stale key: a `NOT_IN_LANE` key outside the population, or a `NOT_A_LIFECYCLE_SEGMENT` key whose function holds no bare segment.
2. Extend `tests/__init__.py` to read the selector once and install the hook only under `new`, before any lane module loads. Then remove the variable from the environment the process hands its children. A lane test's child (a dispatcher gate, a nested reader run or a CLI) then runs the shipped, unrewritten modules, and only the runner's own child runs rewritten. The existing fail-soft speed changes, the agent-CLI refusal and the host-gate-lock isolation stay as they are. A refused selector stops the suite.
3. Rewrite the 28 `rewrite` sites of `## Bare-segment classification at the planning base` into full path literals, in `tests/test_round_close.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/test_finding_guard.py`, `tests/test_report_preflight.py` and `tests/test_round_evidence.py`. Each keeps the same legacy path (`root / "docs/audits"` is `root / "docs" / "audits"`), so no legacy outcome moves. `tests/test_context_packet.py`'s two sites are classified, so its bytes stay as they are.
4. Create `tests/test_artifact_layout.py` with:
   - **The census.** On the live tree, `unplaced_modules` and `unclassified_segments` return nothing, every reason in both tables is non-blank, `LANE` is exactly `G-421-Q3`'s 11, and the population equals what `OP-01`'s Read how cell's predicates select.
   - **Self-tests on a temporary tree.** A planted bare `"audits"` segment in a lane-shaped module is returned by `unclassified_segments`, and keying its function returns nothing. A planted lifecycle test module (importing `tools.round_close`, calling `git init`, spelling `docs/audits/x.md`) is returned by `unplaced_modules` until it is placed. A blank reason and a stale key are refused.
   - **Hook self-tests.** Under the selector `new`, a planted `tests` module's `"docs/audits/x.md"`, `"docs/impl-guides"` and f-string part read `docs/plumbrule/…`, and `identity("docs/audits/x.md#OP-01")` reads `docs/audits/x.md#OP-01`. Without the selector nothing is rewritten, and `docs/audit-trail/x.md` and `docs/auditsy` are never rewritten. In subprocesses, a legacy import, then a layout-`new` import, then a legacy import of one module read legacy, rewritten and legacy constants. A child started by a layout-`new` test sees no selector, and an unknown selector value refuses.
5. Record, for each lane module, its failing-record count under the selector at this card's result commit (`python3 -m unittest <module>` with `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new`, one module per process). This is wave 2's starting point, not a target.

Reuse:
- `tools.lifecycle_paths`: `ARTIFACT_ROOTS`, `TOOLKIT_ROOT`, `canonical_ref`. `grep -n "^ARTIFACT_ROOTS\|^TOOLKIT_ROOT\|^def canonical_ref" tools/lifecycle_paths.py` → hit.
- the population predicates: `OP-01`'s Read how cell, and the source author's `…/ldr/readings/layout_census.py`.
- the hook's shape: the source author's evidence-only `…/ldr/readings/lane_standin.py` (`Finder`, `Loader`, `Rewrite`), which rewrote with bytecode writing off.
- `importlib.machinery.SourceFileLoader` and `importlib.abc.MetaPathFinder`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/__init__.py`, `tests/test_round_close.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/test_finding_guard.py`, `tests/test_report_preflight.py`, `tests/test_context_packet.py`, `tests/test_round_evidence.py`
- New files: `tests/artifact_layout.py`, `tests/test_artifact_layout.py`
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints nothing at the round's result commit, where the planning base prints its 84 lines.
- [ ] Lead L1 prints `'lane': ['test_context_packet', 'test_finding_guard', 'test_finding_guard_2', 'test_lifecycle_paths', 'test_report_preflight', 'test_round_close', 'test_round_close_2', 'test_round_evidence', 'test_wave_driver', 'test_wave_driver_2', 'test_wave_driver_routes']`, `'unplaced': []`, `'unclassified': []` and `'segments'` equal to the four keys of `## Bare-segment classification at the planning base`, with `'not_in_lane'` plus 11 equal to `'population'`, at this card's result commit. The planning base prints the value under `#### Reading at guide time`.
- [ ] The census and every self-test pass, and on a disposable clone of the result commit `E-14`'s controls fire:
  - a planted `tests/test_planted_layout.py` spelling `"docs/audits/x.md"` and `"audits"` makes `OP-01`'s reading add `tests/test_planted_layout.py:9` and the census fail;
  - spelling `"docs/audit-trail/x.md"` and `"auditsy"` adds nothing;
  - removing `identity` makes the reading print `tests/artifact_layout.py`.
- [ ] Legacy is unchanged: with no selector, no `tests.*` module is rewritten, and every module this card changes passes as it did at the planning base.
- [ ] Under the selector `new`, `tools.*` and `references` modules are never rewritten, the selector never reaches a child process, and bytecode never crosses layouts in either direction (the self-tests above).
- [ ] Each lane module's failing-record count under the selector at this card's result commit is recorded in the implementation report (step 5).
- [ ] The readers of `tests/__init__.py` pass at the round's result commit: `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`, `TargetedGateModuleSelectionTests`; `tests.test_concurrent_test_run`: `RunnerSelectionTests`; `tests.test_host_gate_lock`: `HostGateCase`; `tests.test_install_contract`: `InstallContractTests`; `tests.test_guardian_register`: `GuardianRegisterTests`; `tests.test_evidence_retention`: `WorkRootResolverTests`; `tests.test_probe_runner`: `DiscoverCollapseProportionTests`.
- [ ] The readers of a new test module pass at the round's result commit: `tests.test_concurrent_test_run`: `DiscoveryTests`, `TimingLogTests`; `tests.test_gate_reader_scope_contract`: `MisdeclaredCorpusSweepTests`; `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`, `TargetedGateModuleSelectionTests`; `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests`, `ReportStagingBulletTests`, `ProseAssertionSubjectTests`; `tests.test_falsifiable_card_contract`: `LifecycleGlobSelectorSweepTests`; `tests.test_probe_runner`: `NodeTestInventoryTests`, `InProcessCommandLineTests`; `tests.test_version_consistency`: `VersionConsistencyTests`.
- [ ] `tests/test_finding_guard.py`'s readers pass at the round's result commit, and it is still a whole-module `markdown-finding-reader`: `tests.test_finding_guard` whole and `tests.test_gate_reader_scope_contract` whole.
- [ ] `tests/test_artifact_layout.py` declares no `gate_scope`, and `tools.gate_depth.members_for_depth('full', root)` includes it. No card commit changes `tools/gate_depth.py`.
- [ ] The new tests compare exact values with `assertEqual`, and `ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean` passes.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `python3 -m mypy` exits 0.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- `"docs/audits"` with no trailing slash becomes `"docs/plumbrule/audits"`, and `"see docs/audits/x.md#OP-01 here"` is rewritten inside the sentence.
- `"docs/plumbrule/audits/x.md"` is never rewritten twice.
- A constant inside `identity(...)` stays legacy, and `identity("docs/plumbrule/audits/x.md#OP-01")` returns `docs/audits/x.md#OP-01`.
- A module-level bare segment keys as `path:<module>`.
- A `NOT_IN_LANE` key naming a module outside the population, and a `NOT_A_LIFECYCLE_SEGMENT` key whose function holds no bare segment, are each refused as stale.
- A legacy run after a layout-`new` run of the same module, in the same checkout, reads legacy constants.
- Not testable inside this card, and why: whether a lane test reaches a lifecycle path built at run time from parts (a concatenation of `"docs"` and `"/audits"`) is found by IMPL-2 to IMPL-5's runs; the hook rewrites constants only.

#### Test scenarios
- **Unit:** a temporary tree whose lane-shaped module holds `root / "docs" / "audits"` in `f` returns `['tests/test_x.py:N']` from `unclassified_segments`; keying `tests/test_x.py:f` returns `[]`; removing the segment with the key kept is refused as stale.
- **Unit:** under the selector `new`, a planted module's `"docs/impl-guides/g.md"` reads `docs/plumbrule/impl-guides/g.md`, and its `identity("docs/impl-guides/g.md#IMPL-1")` reads `docs/impl-guides/g.md#IMPL-1`.
- **Integration:** a subprocess runs a legacy import, a layout-`new` import and a legacy import of one module in one checkout, and the three constants read legacy, rewritten and legacy.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-8, IMPL-9

### IMPL-2: the `round_close` lane modules under the seam — `tests/test_round_close.py` and `tests/test_round_close_2.py` run in layout `new` with every folded-identity literal marked `identity()` and every spelling the hook cannot see completed, legacy unchanged, residuals listed

**Source:** `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01`
**Severity/Priority:** medium
**Workstream:** B — `round_close` lane modules
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 6275 tests in 561.6s across 151 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ab4460c1b23c6f4d152f17c3617dc1364169df14` on this host by the 16.12.57 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_round_close` 148.4 s (187 tests), `tests.test_round_close_2` 252.9 s (131 tests), `tests.test_artifact_layout` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Under the naive stand-in, `tests.test_round_close` had 70 layout-`new` non-ok results (68 methods) and `tests.test_round_close_2` 59 (55 methods) (`E-06`, `## Planning base and evidence`). By cause, `test_round_close` had 36 path-absent and 34 assertion failures; `test_round_close_2` had 38 assertion, 16 path-absent, 3 `KeyError` and 2 `RoundCloseError`. IMPL-1 writes this module group's ten lifecycle bare segments as full literals, which the hook then moves. Among them are the `setUp`s of `RoundCloseObserveTests` (lines 886 to 1162), `RoundCloseReportCommandTests` (1919 to 1936) and `RoundCloseProgressTests` (5081 to 5083), the last behind 35 failing methods. What remains is this card's to adjudicate:
- expected refs the tools print folded;
- `RoundCloseProgressTests.test_toolkit_root_aliases_and_same_attempt_report_successor`, which migrates a legacy fixture into `docs/plumbrule/` by hand (its segment is classified, but its fixture is not);
- whatever spells a path the hook cannot see.

`tests.test_round_close_2` imports `tests.test_round_close` as `base`, so a mark in a shared helper serves both. Of `OP-01`'s Area, the seam, `tests/__init__.py` and the other lane modules are IMPL-1's or a sibling card's; this card owns its two modules only.

#### Reading at guide time

`docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.artifact_layout';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;X=set(getattr(M,'NOT_IN_LANE',{}));N=getattr(M,'NOT_A_LIFECYCLE_SEGMENT',{});K=('lifecycle_paths','_canonical_artifact_path','canonical_ref');R={p.stem for p in [*Path('tools').glob('*.py'),Path('references/finding_guard.py')] if any(k in p.read_text(encoding='utf-8') for k in K)};T={p.stem:ast.parse(p.read_text(encoding='utf-8')) for p in sorted(Path('tests').glob('*.py'))};C=lambda t:[n.value for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str)];I=lambda t:any(isinstance(n,ast.Call) and any(getattr(a,'value',None)=='init' or isinstance(a,(ast.List,ast.Tuple)) and any(getattr(e,'value',None)=='init' for e in a.elts) for a in n.args) or isinstance(n,ast.Tuple) and n.elts and getattr(n.elts[0],'value',None)=='init' for n in ast.walk(t));H=lambda t:{n.module.split('.',1)[1] for n in ast.walk(t) if isinstance(n,ast.ImportFrom) and (n.module or '').startswith('tests.')}.union(a.name for n in ast.walk(t) if isinstance(n,ast.ImportFrom) and n.module=='tests' for a in n.names);D=lambda t:any(isinstance(n,ast.ImportFrom) and (n.module=='tools' and any(a.name in R for a in n.names) or (n.module or '').startswith('tools.') and n.module.split('.')[1] in R) or isinstance(n,ast.Import) and any(a.name.startswith('tools.') and a.name.split('.')[1] in R for a in n.names) for n in ast.walk(t)) or any(v.endswith('finding_guard.py') for v in C(t));L=lambda t:any(k in v for v in C(t) for k in ('docs/audits/','docs/impl-guides/','docs/plumbrule/'));P=[m for m,t in T.items() if m.startswith('test_') and m not in X and D(t) and L(t) and (I(t) or any(I(T[h]) for h in H(t) if h in T))];W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};[print(f'tests/{m}.py:{n.lineno}') for m in P for w in [W(T[m])] for n in sorted((n for n in ast.walk(T[m]) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.rstrip('/') in ('audits','impl-guides')),key=lambda n:n.lineno) if f'tests/{m}.py:'+w.get(id(n),'<module>') not in N];q=Path('tests/artifact_layout.py');A=ast.parse(q.read_text(encoding='utf-8')) if q.exists() else None;(A is not None and any(isinstance(f,ast.FunctionDef) and f.name=='identity' for f in A.body) and 'artifact_layout' in Path('tests/__init__.py').read_text(encoding='utf-8') and not X.intersection(('test_round_close','test_round_close_2','test_wave_driver','test_wave_driver_2','test_wave_driver_routes','test_finding_guard','test_finding_guard_2','test_report_preflight','test_context_packet','test_lifecycle_paths','test_round_evidence'))) or print('tests/artifact_layout.py')"` — from the toolkit root. An AST walk of `tests/*.py`, with table membership and the owner's definitions read as AST values. Proxy: three substring or constant tests stand in for "lifecycle test module": a string constant containing `docs/audits/`, `docs/impl-guides/` or `docs/plumbrule/` stands in for "spells a lifecycle path", a `tools` source naming `lifecycle_paths`, `_canonical_artifact_path` or `canonical_ref` for "lifecycle reader", and an `"init"` call argument for "builds a Git fixture"; negative control: a planted `tests/test_planted_layout.py` importing `tools.round_close`, calling `git init` and spelling only `"docs/audit-trail/x.md"` and `"auditsy"` → the same 84 lines, nothing added (E-14); unreached: {`tests/artifact_layout.py`}. Positive control: the same module spelling `"docs/audits/x.md"` and `"audits"` → adds `tests/test_planted_layout.py:9`. The stand-in seam `…/ldr/readings/standin_artifact_layout.py` (all 56 `path:function` keys classified, `identity` defined, `tests/__init__.py` naming it) → no output. Without `identity`, or with `test_round_close` in `NOT_IN_LANE` → `tests/artifact_layout.py` (E-14)

Value at emission: 84 instances: `tests/test_codex_native_flow.py:108`, `tests/test_codex_wave.py:2182`, `tests/test_codex_wave.py:2263`, `tests/test_codex_wave.py:2669`, `tests/test_codex_wave.py:4468`, `tests/test_context_packet.py:1512`, `tests/test_context_packet.py:1513`, `tests/test_falsifiable_card_contract.py:5651`, `tests/test_finding_guard.py:2260`, `tests/test_finding_guard.py:5998`, `tests/test_finding_guard.py:5999`, `tests/test_foreign_repo_gate.py:166`, `tests/test_foreign_repo_gate.py:167`, `tests/test_foreign_repo_gate.py:444`, `tests/test_foreign_repo_gate.py:462`, `tests/test_foreign_repo_gate.py:747`, `tests/test_foreign_repo_gate.py:887`, `tests/test_foreign_repo_gate.py:925`, `tests/test_foreign_repo_gate.py:926`, `tests/test_foreign_repo_gate.py:1178`, `tests/test_foreign_repo_gate.py:1220`, `tests/test_foreign_repo_gate.py:2181`, `tests/test_foreign_repo_gate.py:2200`, `tests/test_foreign_repo_gate.py:2219`, `tests/test_goal_loop_contract.py:230`, `tests/test_inner_redispatch.py:2093`, `tests/test_inner_redispatch.py:2122`, `tests/test_inner_redispatch.py:2150`, `tests/test_inner_redispatch.py:2220`, `tests/test_inner_redispatch.py:2221`, `tests/test_lifecycle_gate_dispatch.py:1872`, `tests/test_measurement_corrections.py:148`, `tests/test_measurement_corrections.py:148`, `tests/test_report_content_contract_3.py:285`, `tests/test_report_kit.py:46`, `tests/test_report_kit.py:397`, `tests/test_report_preflight.py:1581`, `tests/test_report_preflight.py:1583`, `tests/test_report_preflight.py:1585`, `tests/test_report_preflight.py:1586`, `tests/test_report_preflight.py:1586`, `tests/test_report_preflight.py:1962`, `tests/test_resume_closures.py:1133`, `tests/test_resume_closures.py:1133`, `tests/test_round_close.py:886`, `tests/test_round_close.py:899`, `tests/test_round_close.py:1030`, `tests/test_round_close.py:1162`, `tests/test_round_close.py:1919`, `tests/test_round_close.py:1920`, `tests/test_round_close.py:1936`, `tests/test_round_close.py:5081`, `tests/test_round_close.py:5082`, `tests/test_round_close.py:5083`, `tests/test_round_close.py:5343`, `tests/test_round_close.py:5343`, `tests/test_round_close_outcome_resume.py:693`, `tests/test_round_close_outcome_resume.py:693`, `tests/test_round_evidence.py:940`, `tests/test_round_evidence.py:941`, `tests/test_round_evidence.py:3551`, `tests/test_round_evidence.py:3552`, `tests/test_runtime_execution_contract.py:11264`, `tests/test_runtime_execution_contract.py:13638`, `tests/test_runtime_execution_contract.py:13639`, `tests/test_skill_behaviour.py:2126`, `tests/test_skill_behaviour.py:2163`, `tests/test_skill_behaviour.py:6297`, `tests/test_source_field_census.py:1172`, `tests/test_source_field_census.py:1261`, `tests/test_source_field_census.py:1261`, `tests/test_terminal_effect_gate.py:469`, `tests/test_wave_driver.py:390`, `tests/test_wave_driver.py:4030`, `tests/test_wave_driver_2.py:649`, `tests/test_wave_driver_2.py:988`, `tests/test_wave_driver_2.py:3921`, `tests/test_wave_driver_2.py:3923`, `tests/test_wave_driver_2.py:5882`, `tests/test_wave_driver_2.py:6410`, `tests/test_wave_driver_routes.py:490`, `tests/test_wave_driver_routes.py:683`, `tests/test_wave_driver_routes.py:763`, `tests/artifact_layout.py`; target: 0

The source cell reaches its target with IMPL-1 in wave 1, so this card must keep it there. This lead reads what the card moves:

`tests/test_round_close.py` — From the repository root run `python3 -c "import ast,re;from pathlib import Path;R=re.compile(r'(?<![\w/])docs/(?:audits|impl-guides)(?![\w-])');F=lambda c:isinstance(c,ast.Call) and 'identity' in (getattr(c.func,'id',None),getattr(c.func,'attr',None));K=lambda t:{id(a) for c in ast.walk(t) if F(c) for x in c.args for a in ast.walk(x)};V=lambda t,k:{'identity':sum(1 for c in ast.walk(t) if F(c)),'rewritable':sum(1 for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str) and R.search(n.value) and id(n) not in k)};print({m:(lambda t:V(t,K(t)))(ast.parse(Path(f'tests/{m}.py').read_text(encoding='utf-8'))) for m in ['test_round_close','test_round_close_2']})"`. For `tests/test_round_close.py` and `tests/test_round_close_2.py` it prints, per module, `identity` (the `identity(...)` calls) and `rewritable` (the string constants holding a legacy root occurrence outside an `identity(...)` argument, the constants the hook moves). At the planning base it prints `{'test_round_close': {'identity': 0, 'rewritable': 193}, 'test_round_close_2': {'identity': 0, 'rewritable': 74}}`; IMPL-1's ten rewrites raise `rewritable` before this card starts. Every key is an exact structural count of the module's AST.

#### What to do

1. Run each module under the selector and in legacy, one module process at a time: `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_round_close`, the same without the selector, and likewise for `tests.test_round_close_2`.
2. Adjudicate every test that is red in layout `new` and green in legacy as exactly one of three things:
   - **A literal naming a folded identity.** This covers an expected ref the tools print folded, a path this repository holds under its own legacy root, and a literal a two-layout test must keep legacy. Mark it `identity(...)`, imported from IMPL-1's seam.
   - **A spelling the hook cannot see.** This covers a path joined from parts or built across a concatenation. Write it as one full path literal, so the hook moves it.
   - **A product defect.** Change no `tools/` or `references/` byte. Record the test id, both outcomes, the mechanism, the falsifying input and the product function.
3. Split a literal that serves both as a fixture path and as an expected identity: the fixture stays a rewritable literal and the expectation goes through `identity(...)`.
4. Keep `RoundCloseProgressTests.test_toolkit_root_aliases_and_same_attempt_report_successor` a two-layout test that runs the same in both lane layouts. Mark the literals its own migration needs legacy, so its legacy-to-`new` move still has a legacy source.
5. Keep every test honest. No test skips, branches on or reads the active layout, and no assertion is weakened, narrowed or deleted. Legacy outcomes and the module's test count stay unchanged.
6. A cause in a file outside this card's Scope (a helper in `tests.test_global_gate_resumption`, `tests.test_round_close_outcome_resume`, `tests.test_report_content_contract_2` or a fixture module) is a residual you record with its file and site. IMPL-9 completes it.

Reuse: IMPL-1's `identity` and selector; `grep -n "def identity" tests/artifact_layout.py` → hit after wave 1.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/test_round_close.py`, `tests/test_round_close_2.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints nothing at the round's result commit.
- [ ] Under the selector `new`, every test of `tests.test_round_close` and `tests.test_round_close_2` passes except the residuals the implementation report lists, each with its test id, both outcomes, its mechanism and the product function or out-of-scope file it names. In legacy both modules pass with their baseline test counts (187 and 131). This is measured with the step-1 commands, one module per process.
- [ ] Lead L2 at this card's result commit is recorded. Each module whose expectations name folded identities shows `identity` of 1 or more, `rewritable` stays above 0 for both modules, and the implementation report names each marked literal group (a helper, a class or a test) with its reason.
- [ ] The fold-off control holds on a disposable clone of the result commit with `…/ldr/plan/fold-off-control.patch` applied: at least one test of each module is red in layout `new` and green in legacy.
- [ ] `git diff --stat` over the card's commit names only `tests/test_round_close.py` and `tests/test_round_close_2.py`; no `tools/`, `references/` or `SKILL.md` byte moves.
- [ ] IMPL-1's census still passes (`tests.test_artifact_layout`), and lead L1 still prints `'unclassified': []`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files.
- [ ] Existing tests pass.
- [ ] No new test is owed: the fold-off control is this change's own falsifying check.
- [ ] Local gate block passes.

#### Edge cases
- A literal naming this repository's own committed artifact, read against `ROOT`, is marked `identity(...)` and never skipped.
- A literal used both as a fixture path and as an expected ref is split, so the fixture still lands under `docs/plumbrule/` in layout `new`.
- `test_toolkit_root_aliases_and_same_attempt_report_successor` passes in both lane layouts and still moves a legacy fixture.
- Not testable inside the card, and why: whether a residual is a product defect is settled only by the coordinator's filing; IMPL-9 holds it.

#### Test scenarios
- **Integration:** under the selector `new`, `tests.test_round_close.RoundCloseProgressTests` passes, after failing all 35 of its listed methods under the naive stand-in.
- **Integration:** with the fold-off patch applied, at least one test of each module is red in layout `new` and green in legacy.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-9

### IMPL-3: the `wave_driver` lane modules under the seam — `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py` and `tests/test_wave_driver_routes.py` run in layout `new` with every folded-identity literal marked `identity()` and every spelling the hook cannot see completed, legacy unchanged, residuals listed

**Source:** `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01`
**Severity/Priority:** medium
**Workstream:** C — `wave_driver` lane modules
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 6275 tests in 561.6s across 151 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ab4460c1b23c6f4d152f17c3617dc1364169df14` on this host by the 16.12.57 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_wave_driver` 150.0 s (181 tests), `tests.test_wave_driver_2` 255.8 s (117 tests), `tests.test_wave_driver_routes` 30.7 s (19 tests), `tests.test_artifact_layout` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Under the naive stand-in these three modules failed 152 of 181, 117 of 117 and 16 of 19 tests in layout `new`, every one a path absent under `docs/plumbrule/` (`E-06`). `tests.test_wave_driver`'s `GitFixture.setUp` makes `docs/impl-guides` through the bare segment at line 390, and `tests.test_wave_driver_2` and `tests.test_wave_driver_routes` import `tests.test_wave_driver` as `base`. IMPL-1 writes that segment and the group's nine others as full literals. What it leaves is this card's: expected refs the tools print folded, and fixtures that come from the helpers these modules import (`tests.test_codex_wave`'s `CYCLE_A` and `EXECUTOR_ACT`, `tests.test_tier_honouring`, `tests.test_workflow_codex`, `tests.test_delegated_pipeline_integrity` and `tests.claude_model_fixture`). `RenderedGuideHeadingsTests.test_the_newest_stamped_guide_carries_distinct_card_headings` globs this repository's own guides; its segment is classified and it passed under the stand-in. Of `OP-01`'s Area, the seam, `tests/__init__.py` and the other lane modules are IMPL-1's or a sibling card's.

#### Reading at guide time

`docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.artifact_layout';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;X=set(getattr(M,'NOT_IN_LANE',{}));N=getattr(M,'NOT_A_LIFECYCLE_SEGMENT',{});K=('lifecycle_paths','_canonical_artifact_path','canonical_ref');R={p.stem for p in [*Path('tools').glob('*.py'),Path('references/finding_guard.py')] if any(k in p.read_text(encoding='utf-8') for k in K)};T={p.stem:ast.parse(p.read_text(encoding='utf-8')) for p in sorted(Path('tests').glob('*.py'))};C=lambda t:[n.value for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str)];I=lambda t:any(isinstance(n,ast.Call) and any(getattr(a,'value',None)=='init' or isinstance(a,(ast.List,ast.Tuple)) and any(getattr(e,'value',None)=='init' for e in a.elts) for a in n.args) or isinstance(n,ast.Tuple) and n.elts and getattr(n.elts[0],'value',None)=='init' for n in ast.walk(t));H=lambda t:{n.module.split('.',1)[1] for n in ast.walk(t) if isinstance(n,ast.ImportFrom) and (n.module or '').startswith('tests.')}.union(a.name for n in ast.walk(t) if isinstance(n,ast.ImportFrom) and n.module=='tests' for a in n.names);D=lambda t:any(isinstance(n,ast.ImportFrom) and (n.module=='tools' and any(a.name in R for a in n.names) or (n.module or '').startswith('tools.') and n.module.split('.')[1] in R) or isinstance(n,ast.Import) and any(a.name.startswith('tools.') and a.name.split('.')[1] in R for a in n.names) for n in ast.walk(t)) or any(v.endswith('finding_guard.py') for v in C(t));L=lambda t:any(k in v for v in C(t) for k in ('docs/audits/','docs/impl-guides/','docs/plumbrule/'));P=[m for m,t in T.items() if m.startswith('test_') and m not in X and D(t) and L(t) and (I(t) or any(I(T[h]) for h in H(t) if h in T))];W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};[print(f'tests/{m}.py:{n.lineno}') for m in P for w in [W(T[m])] for n in sorted((n for n in ast.walk(T[m]) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.rstrip('/') in ('audits','impl-guides')),key=lambda n:n.lineno) if f'tests/{m}.py:'+w.get(id(n),'<module>') not in N];q=Path('tests/artifact_layout.py');A=ast.parse(q.read_text(encoding='utf-8')) if q.exists() else None;(A is not None and any(isinstance(f,ast.FunctionDef) and f.name=='identity' for f in A.body) and 'artifact_layout' in Path('tests/__init__.py').read_text(encoding='utf-8') and not X.intersection(('test_round_close','test_round_close_2','test_wave_driver','test_wave_driver_2','test_wave_driver_routes','test_finding_guard','test_finding_guard_2','test_report_preflight','test_context_packet','test_lifecycle_paths','test_round_evidence'))) or print('tests/artifact_layout.py')"` — from the toolkit root. An AST walk of `tests/*.py`, with table membership and the owner's definitions read as AST values. Proxy: three substring or constant tests stand in for "lifecycle test module": a string constant containing `docs/audits/`, `docs/impl-guides/` or `docs/plumbrule/` stands in for "spells a lifecycle path", a `tools` source naming `lifecycle_paths`, `_canonical_artifact_path` or `canonical_ref` for "lifecycle reader", and an `"init"` call argument for "builds a Git fixture"; negative control: a planted `tests/test_planted_layout.py` importing `tools.round_close`, calling `git init` and spelling only `"docs/audit-trail/x.md"` and `"auditsy"` → the same 84 lines, nothing added (E-14); unreached: {`tests/artifact_layout.py`}. Positive control: the same module spelling `"docs/audits/x.md"` and `"audits"` → adds `tests/test_planted_layout.py:9`. The stand-in seam `…/ldr/readings/standin_artifact_layout.py` (all 56 `path:function` keys classified, `identity` defined, `tests/__init__.py` naming it) → no output. Without `identity`, or with `test_round_close` in `NOT_IN_LANE` → `tests/artifact_layout.py` (E-14)

Value at emission: 84 instances: `tests/test_codex_native_flow.py:108`, `tests/test_codex_wave.py:2182`, `tests/test_codex_wave.py:2263`, `tests/test_codex_wave.py:2669`, `tests/test_codex_wave.py:4468`, `tests/test_context_packet.py:1512`, `tests/test_context_packet.py:1513`, `tests/test_falsifiable_card_contract.py:5651`, `tests/test_finding_guard.py:2260`, `tests/test_finding_guard.py:5998`, `tests/test_finding_guard.py:5999`, `tests/test_foreign_repo_gate.py:166`, `tests/test_foreign_repo_gate.py:167`, `tests/test_foreign_repo_gate.py:444`, `tests/test_foreign_repo_gate.py:462`, `tests/test_foreign_repo_gate.py:747`, `tests/test_foreign_repo_gate.py:887`, `tests/test_foreign_repo_gate.py:925`, `tests/test_foreign_repo_gate.py:926`, `tests/test_foreign_repo_gate.py:1178`, `tests/test_foreign_repo_gate.py:1220`, `tests/test_foreign_repo_gate.py:2181`, `tests/test_foreign_repo_gate.py:2200`, `tests/test_foreign_repo_gate.py:2219`, `tests/test_goal_loop_contract.py:230`, `tests/test_inner_redispatch.py:2093`, `tests/test_inner_redispatch.py:2122`, `tests/test_inner_redispatch.py:2150`, `tests/test_inner_redispatch.py:2220`, `tests/test_inner_redispatch.py:2221`, `tests/test_lifecycle_gate_dispatch.py:1872`, `tests/test_measurement_corrections.py:148`, `tests/test_measurement_corrections.py:148`, `tests/test_report_content_contract_3.py:285`, `tests/test_report_kit.py:46`, `tests/test_report_kit.py:397`, `tests/test_report_preflight.py:1581`, `tests/test_report_preflight.py:1583`, `tests/test_report_preflight.py:1585`, `tests/test_report_preflight.py:1586`, `tests/test_report_preflight.py:1586`, `tests/test_report_preflight.py:1962`, `tests/test_resume_closures.py:1133`, `tests/test_resume_closures.py:1133`, `tests/test_round_close.py:886`, `tests/test_round_close.py:899`, `tests/test_round_close.py:1030`, `tests/test_round_close.py:1162`, `tests/test_round_close.py:1919`, `tests/test_round_close.py:1920`, `tests/test_round_close.py:1936`, `tests/test_round_close.py:5081`, `tests/test_round_close.py:5082`, `tests/test_round_close.py:5083`, `tests/test_round_close.py:5343`, `tests/test_round_close.py:5343`, `tests/test_round_close_outcome_resume.py:693`, `tests/test_round_close_outcome_resume.py:693`, `tests/test_round_evidence.py:940`, `tests/test_round_evidence.py:941`, `tests/test_round_evidence.py:3551`, `tests/test_round_evidence.py:3552`, `tests/test_runtime_execution_contract.py:11264`, `tests/test_runtime_execution_contract.py:13638`, `tests/test_runtime_execution_contract.py:13639`, `tests/test_skill_behaviour.py:2126`, `tests/test_skill_behaviour.py:2163`, `tests/test_skill_behaviour.py:6297`, `tests/test_source_field_census.py:1172`, `tests/test_source_field_census.py:1261`, `tests/test_source_field_census.py:1261`, `tests/test_terminal_effect_gate.py:469`, `tests/test_wave_driver.py:390`, `tests/test_wave_driver.py:4030`, `tests/test_wave_driver_2.py:649`, `tests/test_wave_driver_2.py:988`, `tests/test_wave_driver_2.py:3921`, `tests/test_wave_driver_2.py:3923`, `tests/test_wave_driver_2.py:5882`, `tests/test_wave_driver_2.py:6410`, `tests/test_wave_driver_routes.py:490`, `tests/test_wave_driver_routes.py:683`, `tests/test_wave_driver_routes.py:763`, `tests/artifact_layout.py`; target: 0

The source cell reaches its target with IMPL-1 in wave 1, so this card must keep it there. This lead reads what the card moves:

`tests/test_wave_driver.py` — From the repository root run `python3 -c "import ast,re;from pathlib import Path;R=re.compile(r'(?<![\w/])docs/(?:audits|impl-guides)(?![\w-])');F=lambda c:isinstance(c,ast.Call) and 'identity' in (getattr(c.func,'id',None),getattr(c.func,'attr',None));K=lambda t:{id(a) for c in ast.walk(t) if F(c) for x in c.args for a in ast.walk(x)};V=lambda t,k:{'identity':sum(1 for c in ast.walk(t) if F(c)),'rewritable':sum(1 for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str) and R.search(n.value) and id(n) not in k)};print({m:(lambda t:V(t,K(t)))(ast.parse(Path(f'tests/{m}.py').read_text(encoding='utf-8'))) for m in ['test_wave_driver','test_wave_driver_2','test_wave_driver_routes']})"`. For `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py` and `tests/test_wave_driver_routes.py` it prints, per module, `identity` (the `identity(...)` calls) and `rewritable` (the string constants holding a legacy root occurrence outside an `identity(...)` argument). At the planning base it prints `{'test_wave_driver': {'identity': 0, 'rewritable': 35}, 'test_wave_driver_2': {'identity': 0, 'rewritable': 48}, 'test_wave_driver_routes': {'identity': 0, 'rewritable': 16}}`; IMPL-1's rewrites raise `rewritable` before this card starts. Every key is an exact structural count of the module's AST.

#### What to do

1. Run each module under the selector and in legacy, one module process at a time: `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_wave_driver`, the same without the selector, and likewise for `tests.test_wave_driver_2` and `tests.test_wave_driver_routes`.
2. Adjudicate every test that is red in layout `new` and green in legacy as exactly one of three things:
   - **A literal naming a folded identity.** This covers an expected ref the tools print folded, a path this repository holds under its own legacy root, and a literal a two-layout test must keep legacy. Mark it `identity(...)`.
   - **A spelling the hook cannot see.** Write it as one full path literal.
   - **A product defect.** Change no `tools/` or `references/` byte. Record the test id, both outcomes, the mechanism, the falsifying input and the product function.
3. Split a literal that serves both as a fixture path and as an expected identity.
4. Keep every test honest. No test skips, branches on or reads the active layout, and no assertion is weakened, narrowed or deleted. Legacy outcomes and each module's test count stay unchanged.
5. A cause in a helper module outside this card's Scope is a residual you record with its file and site. IMPL-9 completes it.

Reuse: IMPL-1's `identity` and selector.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints nothing at the round's result commit.
- [ ] Under the selector `new`, every test of the three modules passes except the residuals the implementation report lists, each with its test id, both outcomes, its mechanism and the product function or out-of-scope file it names. In legacy the three modules pass with their baseline test counts (181, 117 and 19). This is measured with the step-1 commands, one module per process.
- [ ] Lead L3 at this card's result commit is recorded. `rewritable` stays above 0 for each module, and the implementation report names each marked literal group with its reason.
- [ ] The fold-off control holds on a disposable clone of the result commit with `…/ldr/plan/fold-off-control.patch` applied: at least one test of the three modules together is red in layout `new` and green in legacy. A module with none is named in the implementation report with the reason none of its expectations depends on the fold.
- [ ] `git diff --stat` over the card's commit names only the card's three files; no `tools/`, `references/` or `SKILL.md` byte moves.
- [ ] IMPL-1's census still passes (`tests.test_artifact_layout`), and lead L1 still prints `'unclassified': []`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files.
- [ ] Existing tests pass.
- [ ] No new test is owed: the fold-off control is this change's own falsifying check.
- [ ] Local gate block passes.

#### Edge cases
- `test_the_newest_stamped_guide_carries_distinct_card_headings` still reads this repository's own newest guide in both lane layouts.
- A fixture constant imported from a helper module is never re-spelt by this card; its residual names the helper's file and site.
- Not testable inside the card, and why: whether a residual is a product defect is settled only by the coordinator's filing; IMPL-9 holds it.

#### Test scenarios
- **Integration:** under the selector `new`, `tests.test_wave_driver_2.CloseRoundTests` passes, after failing all 48 of its listed methods under the naive stand-in.
- **Integration:** with the fold-off patch applied, at least one test of the group is red in layout `new` and green in legacy.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-9

### IMPL-4: the finding-guard lane modules under the seam — `tests/test_finding_guard.py` and `tests/test_finding_guard_2.py` run in layout `new` with every folded-identity literal marked `identity()`, the two-root tests kept two-root, legacy and the staged reader unchanged, residuals listed

**Source:** `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01`
**Severity/Priority:** medium
**Workstream:** D — finding-guard lane modules
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`
**Test baseline:** `Ran 6275 tests in 561.6s across 151 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ab4460c1b23c6f4d152f17c3617dc1364169df14` on this host by the 16.12.57 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_finding_guard` 46.5 s (178 tests), `tests.test_finding_guard_2` 50.6 s (193 tests), `tests.test_gate_reader_scope_contract` 3.4 s (23 tests), `tests.test_artifact_layout` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Under the naive stand-in, `tests.test_finding_guard` had 71 layout-`new` non-ok results (41 methods) and `tests.test_finding_guard_2` 122 (92 methods) (`E-06`). Nearly all are assertions on refs the guard prints as folded identities. The planner traced one: `AbandonedPlanningTests.test_a_card_in_a_guide_nothing_supersedes_and_nothing_verified_keeps_it_open` expects `docs/impl-guides/abandoned-impl-guide-20260201-1000.md#IMPL-01`, and the rewrite turned that expectation into `docs/plumbrule/…`. `ArtifactRootTests` builds both roots by hand (8 methods, 4 `KeyError` subtests), so its legacy literals stay legacy. `_FindingGuardSupport.symlinked_audit_directory` gets its full literal from IMPL-1 and in layout `new` needs its parent directory. `tests.test_finding_guard_2` imports `tests.test_finding_guard`'s helpers, so a mark there serves both. Both modules are the staged gate's `markdown-finding-reader`, so a mark must leave their staged-artifact tests' behaviour on a real staged report unchanged. `identity` folds a legacy spelling to itself, so it does. Of `OP-01`'s Area, the seam, `tests/__init__.py` and the other lane modules are IMPL-1's or a sibling card's.

#### Reading at guide time

`docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.artifact_layout';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;X=set(getattr(M,'NOT_IN_LANE',{}));N=getattr(M,'NOT_A_LIFECYCLE_SEGMENT',{});K=('lifecycle_paths','_canonical_artifact_path','canonical_ref');R={p.stem for p in [*Path('tools').glob('*.py'),Path('references/finding_guard.py')] if any(k in p.read_text(encoding='utf-8') for k in K)};T={p.stem:ast.parse(p.read_text(encoding='utf-8')) for p in sorted(Path('tests').glob('*.py'))};C=lambda t:[n.value for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str)];I=lambda t:any(isinstance(n,ast.Call) and any(getattr(a,'value',None)=='init' or isinstance(a,(ast.List,ast.Tuple)) and any(getattr(e,'value',None)=='init' for e in a.elts) for a in n.args) or isinstance(n,ast.Tuple) and n.elts and getattr(n.elts[0],'value',None)=='init' for n in ast.walk(t));H=lambda t:{n.module.split('.',1)[1] for n in ast.walk(t) if isinstance(n,ast.ImportFrom) and (n.module or '').startswith('tests.')}.union(a.name for n in ast.walk(t) if isinstance(n,ast.ImportFrom) and n.module=='tests' for a in n.names);D=lambda t:any(isinstance(n,ast.ImportFrom) and (n.module=='tools' and any(a.name in R for a in n.names) or (n.module or '').startswith('tools.') and n.module.split('.')[1] in R) or isinstance(n,ast.Import) and any(a.name.startswith('tools.') and a.name.split('.')[1] in R for a in n.names) for n in ast.walk(t)) or any(v.endswith('finding_guard.py') for v in C(t));L=lambda t:any(k in v for v in C(t) for k in ('docs/audits/','docs/impl-guides/','docs/plumbrule/'));P=[m for m,t in T.items() if m.startswith('test_') and m not in X and D(t) and L(t) and (I(t) or any(I(T[h]) for h in H(t) if h in T))];W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};[print(f'tests/{m}.py:{n.lineno}') for m in P for w in [W(T[m])] for n in sorted((n for n in ast.walk(T[m]) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.rstrip('/') in ('audits','impl-guides')),key=lambda n:n.lineno) if f'tests/{m}.py:'+w.get(id(n),'<module>') not in N];q=Path('tests/artifact_layout.py');A=ast.parse(q.read_text(encoding='utf-8')) if q.exists() else None;(A is not None and any(isinstance(f,ast.FunctionDef) and f.name=='identity' for f in A.body) and 'artifact_layout' in Path('tests/__init__.py').read_text(encoding='utf-8') and not X.intersection(('test_round_close','test_round_close_2','test_wave_driver','test_wave_driver_2','test_wave_driver_routes','test_finding_guard','test_finding_guard_2','test_report_preflight','test_context_packet','test_lifecycle_paths','test_round_evidence'))) or print('tests/artifact_layout.py')"` — from the toolkit root. An AST walk of `tests/*.py`, with table membership and the owner's definitions read as AST values. Proxy: three substring or constant tests stand in for "lifecycle test module": a string constant containing `docs/audits/`, `docs/impl-guides/` or `docs/plumbrule/` stands in for "spells a lifecycle path", a `tools` source naming `lifecycle_paths`, `_canonical_artifact_path` or `canonical_ref` for "lifecycle reader", and an `"init"` call argument for "builds a Git fixture"; negative control: a planted `tests/test_planted_layout.py` importing `tools.round_close`, calling `git init` and spelling only `"docs/audit-trail/x.md"` and `"auditsy"` → the same 84 lines, nothing added (E-14); unreached: {`tests/artifact_layout.py`}. Positive control: the same module spelling `"docs/audits/x.md"` and `"audits"` → adds `tests/test_planted_layout.py:9`. The stand-in seam `…/ldr/readings/standin_artifact_layout.py` (all 56 `path:function` keys classified, `identity` defined, `tests/__init__.py` naming it) → no output. Without `identity`, or with `test_round_close` in `NOT_IN_LANE` → `tests/artifact_layout.py` (E-14)

Value at emission: 84 instances: `tests/test_codex_native_flow.py:108`, `tests/test_codex_wave.py:2182`, `tests/test_codex_wave.py:2263`, `tests/test_codex_wave.py:2669`, `tests/test_codex_wave.py:4468`, `tests/test_context_packet.py:1512`, `tests/test_context_packet.py:1513`, `tests/test_falsifiable_card_contract.py:5651`, `tests/test_finding_guard.py:2260`, `tests/test_finding_guard.py:5998`, `tests/test_finding_guard.py:5999`, `tests/test_foreign_repo_gate.py:166`, `tests/test_foreign_repo_gate.py:167`, `tests/test_foreign_repo_gate.py:444`, `tests/test_foreign_repo_gate.py:462`, `tests/test_foreign_repo_gate.py:747`, `tests/test_foreign_repo_gate.py:887`, `tests/test_foreign_repo_gate.py:925`, `tests/test_foreign_repo_gate.py:926`, `tests/test_foreign_repo_gate.py:1178`, `tests/test_foreign_repo_gate.py:1220`, `tests/test_foreign_repo_gate.py:2181`, `tests/test_foreign_repo_gate.py:2200`, `tests/test_foreign_repo_gate.py:2219`, `tests/test_goal_loop_contract.py:230`, `tests/test_inner_redispatch.py:2093`, `tests/test_inner_redispatch.py:2122`, `tests/test_inner_redispatch.py:2150`, `tests/test_inner_redispatch.py:2220`, `tests/test_inner_redispatch.py:2221`, `tests/test_lifecycle_gate_dispatch.py:1872`, `tests/test_measurement_corrections.py:148`, `tests/test_measurement_corrections.py:148`, `tests/test_report_content_contract_3.py:285`, `tests/test_report_kit.py:46`, `tests/test_report_kit.py:397`, `tests/test_report_preflight.py:1581`, `tests/test_report_preflight.py:1583`, `tests/test_report_preflight.py:1585`, `tests/test_report_preflight.py:1586`, `tests/test_report_preflight.py:1586`, `tests/test_report_preflight.py:1962`, `tests/test_resume_closures.py:1133`, `tests/test_resume_closures.py:1133`, `tests/test_round_close.py:886`, `tests/test_round_close.py:899`, `tests/test_round_close.py:1030`, `tests/test_round_close.py:1162`, `tests/test_round_close.py:1919`, `tests/test_round_close.py:1920`, `tests/test_round_close.py:1936`, `tests/test_round_close.py:5081`, `tests/test_round_close.py:5082`, `tests/test_round_close.py:5083`, `tests/test_round_close.py:5343`, `tests/test_round_close.py:5343`, `tests/test_round_close_outcome_resume.py:693`, `tests/test_round_close_outcome_resume.py:693`, `tests/test_round_evidence.py:940`, `tests/test_round_evidence.py:941`, `tests/test_round_evidence.py:3551`, `tests/test_round_evidence.py:3552`, `tests/test_runtime_execution_contract.py:11264`, `tests/test_runtime_execution_contract.py:13638`, `tests/test_runtime_execution_contract.py:13639`, `tests/test_skill_behaviour.py:2126`, `tests/test_skill_behaviour.py:2163`, `tests/test_skill_behaviour.py:6297`, `tests/test_source_field_census.py:1172`, `tests/test_source_field_census.py:1261`, `tests/test_source_field_census.py:1261`, `tests/test_terminal_effect_gate.py:469`, `tests/test_wave_driver.py:390`, `tests/test_wave_driver.py:4030`, `tests/test_wave_driver_2.py:649`, `tests/test_wave_driver_2.py:988`, `tests/test_wave_driver_2.py:3921`, `tests/test_wave_driver_2.py:3923`, `tests/test_wave_driver_2.py:5882`, `tests/test_wave_driver_2.py:6410`, `tests/test_wave_driver_routes.py:490`, `tests/test_wave_driver_routes.py:683`, `tests/test_wave_driver_routes.py:763`, `tests/artifact_layout.py`; target: 0

The source cell reaches its target with IMPL-1 in wave 1, so this card must keep it there. This lead reads what the card moves:

`tests/test_finding_guard.py` — From the repository root run `python3 -c "import ast,re;from pathlib import Path;R=re.compile(r'(?<![\w/])docs/(?:audits|impl-guides)(?![\w-])');F=lambda c:isinstance(c,ast.Call) and 'identity' in (getattr(c.func,'id',None),getattr(c.func,'attr',None));K=lambda t:{id(a) for c in ast.walk(t) if F(c) for x in c.args for a in ast.walk(x)};V=lambda t,k:{'identity':sum(1 for c in ast.walk(t) if F(c)),'rewritable':sum(1 for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str) and R.search(n.value) and id(n) not in k)};print({m:(lambda t:V(t,K(t)))(ast.parse(Path(f'tests/{m}.py').read_text(encoding='utf-8'))) for m in ['test_finding_guard','test_finding_guard_2']})"`. For `tests/test_finding_guard.py` and `tests/test_finding_guard_2.py` it prints, per module, `identity` and `rewritable`, as IMPL-2's lead does. At the planning base it prints `{'test_finding_guard': {'identity': 0, 'rewritable': 518}, 'test_finding_guard_2': {'identity': 0, 'rewritable': 503}}`; IMPL-1's three rewrites raise `rewritable` before this card starts. Every key is an exact structural count of the module's AST.

#### What to do

1. Run each module under the selector and in legacy, one module process at a time: `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_finding_guard`, the same without the selector, and likewise for `tests.test_finding_guard_2`.
2. Adjudicate every test that is red in layout `new` and green in legacy as exactly one of three things:
   - **A literal naming a folded identity.** Mark it `identity(...)`; for a ref repeated across many tests, mark the helper or constant that builds the expectation rather than each call site.
   - **A spelling the hook cannot see, or a missing fixture directory.** Write a full path literal, or create the parent the layout-`new` fixture needs inside the test's own temporary tree.
   - **A product defect.** Change no `tools/` or `references/` byte. Record the test id, both outcomes, the mechanism, the falsifying input and the product function.
3. Keep `ArtifactRootTests` and every other test that builds both roots by hand running the same in both lane layouts: its legacy literals are marked, its `docs/plumbrule/` literals are already under the new root.
4. Keep every test honest. No test skips, branches on or reads the active layout, and no assertion is weakened, narrowed or deleted. Legacy outcomes, each module's test count and the staged-artifact tests' behaviour stay unchanged.
5. A cause in `tests.support` or `tests.test_report_content_contract_2` is a residual you record with its file and site. IMPL-9 completes it.

Reuse: IMPL-1's `identity` and selector.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints nothing at the round's result commit.
- [ ] Under the selector `new`, every test of both modules passes except the residuals the implementation report lists, each with its test id, both outcomes, its mechanism and the product function or out-of-scope file it names. In legacy both modules pass with their baseline test counts (178 and 193). This is measured with the step-1 commands, one module per process.
- [ ] Lead L4 at this card's result commit is recorded. `identity` is 1 or more for both modules, `rewritable` stays above 0 for both, and the implementation report names each marked literal group with its reason.
- [ ] The fold-off control holds on a disposable clone of the result commit with `…/ldr/plan/fold-off-control.patch` applied: at least one test of each module is red in layout `new` and green in legacy.
- [ ] Both modules stay the whole-module `markdown-finding-reader` gate: `tests.test_gate_reader_scope_contract` passes whole at the round's result commit, and the round's own implementation and verification reports pass the dispatcher's finding reader when they are staged.
- [ ] `git diff --stat` over the card's commit names only the card's two files; no `tools/`, `references/` or `SKILL.md` byte moves.
- [ ] IMPL-1's census still passes (`tests.test_artifact_layout`), and lead L1 still prints `'unclassified': []`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files.
- [ ] Existing tests pass.
- [ ] No new test is owed: the fold-off control is this change's own falsifying check.
- [ ] Local gate block passes.

#### Edge cases
- `ArtifactRootTests.test_a_ref_written_under_either_root_names_the_same_finding` passes in both lane layouts, still writing one ref under each root.
- `symlinked_audit_directory` still refuses a symlinked audit directory in layout `new`, now one under `docs/plumbrule/`.
- An expectation marked in a shared helper changes no assertion's subject: the guard's printed ref is the folded identity in both layouts.
- Not testable inside the card, and why: whether a residual is a product defect is settled only by the coordinator's filing; IMPL-9 holds it.

#### Test scenarios
- **Integration:** under the selector `new`, `tests.test_finding_guard_2.AbandonedPlanningTests.test_a_card_in_a_guide_nothing_supersedes_and_nothing_verified_keeps_it_open` passes; under the naive stand-in it failed on the folded ref above.
- **Integration:** with the fold-off patch applied, that same test is red in layout `new` and green in legacy.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-9

### IMPL-5: the reader lane modules under the seam — `tests/test_round_evidence.py`, `tests/test_report_preflight.py`, `tests/test_context_packet.py` and `tests/test_lifecycle_paths.py` run in layout `new` with every folded-identity literal marked, the context-packet candidate confirmed or refuted, `NativeFlowTests.setup_guide`'s guide written under the seam, residuals listed

**Source:** `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01`
**Severity/Priority:** medium
**Workstream:** E — reader lane modules
**Wave:** 2
**Reasoning tier:** standard
**Test baseline:** `Ran 6275 tests in 561.6s across 151 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ab4460c1b23c6f4d152f17c3617dc1364169df14` on this host by the 16.12.57 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_round_evidence` 159.4 s (234 tests), `tests.test_report_preflight` 48.5 s (72 tests), `tests.test_context_packet` 26.0 s (56 tests), `tests.test_lifecycle_paths` 5.0 s (22 tests), `tests.test_codex_native_flow` 51.1 s (27 tests), `tests.test_artifact_layout` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Under the naive stand-in these modules had 39, 13, 12 and 10 layout-`new` non-ok results (`E-06`). They come from three things:
- `tests.test_round_evidence`'s fixtures (26 path-absent, 7 assertions in `ReceiptRoleCensusTests`, 4 `KeyError`);
- `tests.test_report_preflight`'s expected values;
- `tests.test_lifecycle_paths`' owner tests, which build both spellings on purpose.

`tests.test_context_packet` holds the source's candidate product differential. `test_changed_digest_selects_every_recursive_original_for_full_read` gets `full_read_paths` listing one artifact under `docs/audits/source.md` and `docs/plumbrule/audits/source.md`. The planner traced it to `PacketBuilder.document` keying `documents` by the spelling a ref names, while the card's Source refs arrive folded (`## Planning base and evidence`). The other ten of its layout-`new` failures may be identity literals or the same defect; this card tells them apart.

The same module holds the source's negative control: with v156 `CR-02` reverted, 20 more of its tests went red in layout `new` only (`E-07`). This card's marks must keep that true. `tests.test_round_evidence.RoundEvidenceTests.test_native_declaration_rederives_the_retry_pair` drives `tests/test_codex_native_flow.py`'s `NativeFlowTests.setup_guide(grouped=True)`, whose guide path is joined through the bare segment at line 108, so the test stays legacy inside the lane until that segment is a full literal. `tests.test_report_preflight` also uses helpers that `tests.test_round_close` and `tests.test_finding_guard` define, which IMPL-2 and IMPL-4 own in the same wave. Of `OP-01`'s Area, the seam, `tests/__init__.py` and the other lane modules are IMPL-1's or a sibling card's.

#### Reading at guide time

`docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01` — Read how: `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tests.artifact_layout';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;X=set(getattr(M,'NOT_IN_LANE',{}));N=getattr(M,'NOT_A_LIFECYCLE_SEGMENT',{});K=('lifecycle_paths','_canonical_artifact_path','canonical_ref');R={p.stem for p in [*Path('tools').glob('*.py'),Path('references/finding_guard.py')] if any(k in p.read_text(encoding='utf-8') for k in K)};T={p.stem:ast.parse(p.read_text(encoding='utf-8')) for p in sorted(Path('tests').glob('*.py'))};C=lambda t:[n.value for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str)];I=lambda t:any(isinstance(n,ast.Call) and any(getattr(a,'value',None)=='init' or isinstance(a,(ast.List,ast.Tuple)) and any(getattr(e,'value',None)=='init' for e in a.elts) for a in n.args) or isinstance(n,ast.Tuple) and n.elts and getattr(n.elts[0],'value',None)=='init' for n in ast.walk(t));H=lambda t:{n.module.split('.',1)[1] for n in ast.walk(t) if isinstance(n,ast.ImportFrom) and (n.module or '').startswith('tests.')}.union(a.name for n in ast.walk(t) if isinstance(n,ast.ImportFrom) and n.module=='tests' for a in n.names);D=lambda t:any(isinstance(n,ast.ImportFrom) and (n.module=='tools' and any(a.name in R for a in n.names) or (n.module or '').startswith('tools.') and n.module.split('.')[1] in R) or isinstance(n,ast.Import) and any(a.name.startswith('tools.') and a.name.split('.')[1] in R for a in n.names) for n in ast.walk(t)) or any(v.endswith('finding_guard.py') for v in C(t));L=lambda t:any(k in v for v in C(t) for k in ('docs/audits/','docs/impl-guides/','docs/plumbrule/'));P=[m for m,t in T.items() if m.startswith('test_') and m not in X and D(t) and L(t) and (I(t) or any(I(T[h]) for h in H(t) if h in T))];W=lambda t:{id(x):f.name for f in reversed([f for f in ast.walk(t) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]) for x in ast.walk(f)};[print(f'tests/{m}.py:{n.lineno}') for m in P for w in [W(T[m])] for n in sorted((n for n in ast.walk(T[m]) if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.rstrip('/') in ('audits','impl-guides')),key=lambda n:n.lineno) if f'tests/{m}.py:'+w.get(id(n),'<module>') not in N];q=Path('tests/artifact_layout.py');A=ast.parse(q.read_text(encoding='utf-8')) if q.exists() else None;(A is not None and any(isinstance(f,ast.FunctionDef) and f.name=='identity' for f in A.body) and 'artifact_layout' in Path('tests/__init__.py').read_text(encoding='utf-8') and not X.intersection(('test_round_close','test_round_close_2','test_wave_driver','test_wave_driver_2','test_wave_driver_routes','test_finding_guard','test_finding_guard_2','test_report_preflight','test_context_packet','test_lifecycle_paths','test_round_evidence'))) or print('tests/artifact_layout.py')"` — from the toolkit root. An AST walk of `tests/*.py`, with table membership and the owner's definitions read as AST values. Proxy: three substring or constant tests stand in for "lifecycle test module": a string constant containing `docs/audits/`, `docs/impl-guides/` or `docs/plumbrule/` stands in for "spells a lifecycle path", a `tools` source naming `lifecycle_paths`, `_canonical_artifact_path` or `canonical_ref` for "lifecycle reader", and an `"init"` call argument for "builds a Git fixture"; negative control: a planted `tests/test_planted_layout.py` importing `tools.round_close`, calling `git init` and spelling only `"docs/audit-trail/x.md"` and `"auditsy"` → the same 84 lines, nothing added (E-14); unreached: {`tests/artifact_layout.py`}. Positive control: the same module spelling `"docs/audits/x.md"` and `"audits"` → adds `tests/test_planted_layout.py:9`. The stand-in seam `…/ldr/readings/standin_artifact_layout.py` (all 56 `path:function` keys classified, `identity` defined, `tests/__init__.py` naming it) → no output. Without `identity`, or with `test_round_close` in `NOT_IN_LANE` → `tests/artifact_layout.py` (E-14)

Value at emission: 84 instances: `tests/test_codex_native_flow.py:108`, `tests/test_codex_wave.py:2182`, `tests/test_codex_wave.py:2263`, `tests/test_codex_wave.py:2669`, `tests/test_codex_wave.py:4468`, `tests/test_context_packet.py:1512`, `tests/test_context_packet.py:1513`, `tests/test_falsifiable_card_contract.py:5651`, `tests/test_finding_guard.py:2260`, `tests/test_finding_guard.py:5998`, `tests/test_finding_guard.py:5999`, `tests/test_foreign_repo_gate.py:166`, `tests/test_foreign_repo_gate.py:167`, `tests/test_foreign_repo_gate.py:444`, `tests/test_foreign_repo_gate.py:462`, `tests/test_foreign_repo_gate.py:747`, `tests/test_foreign_repo_gate.py:887`, `tests/test_foreign_repo_gate.py:925`, `tests/test_foreign_repo_gate.py:926`, `tests/test_foreign_repo_gate.py:1178`, `tests/test_foreign_repo_gate.py:1220`, `tests/test_foreign_repo_gate.py:2181`, `tests/test_foreign_repo_gate.py:2200`, `tests/test_foreign_repo_gate.py:2219`, `tests/test_goal_loop_contract.py:230`, `tests/test_inner_redispatch.py:2093`, `tests/test_inner_redispatch.py:2122`, `tests/test_inner_redispatch.py:2150`, `tests/test_inner_redispatch.py:2220`, `tests/test_inner_redispatch.py:2221`, `tests/test_lifecycle_gate_dispatch.py:1872`, `tests/test_measurement_corrections.py:148`, `tests/test_measurement_corrections.py:148`, `tests/test_report_content_contract_3.py:285`, `tests/test_report_kit.py:46`, `tests/test_report_kit.py:397`, `tests/test_report_preflight.py:1581`, `tests/test_report_preflight.py:1583`, `tests/test_report_preflight.py:1585`, `tests/test_report_preflight.py:1586`, `tests/test_report_preflight.py:1586`, `tests/test_report_preflight.py:1962`, `tests/test_resume_closures.py:1133`, `tests/test_resume_closures.py:1133`, `tests/test_round_close.py:886`, `tests/test_round_close.py:899`, `tests/test_round_close.py:1030`, `tests/test_round_close.py:1162`, `tests/test_round_close.py:1919`, `tests/test_round_close.py:1920`, `tests/test_round_close.py:1936`, `tests/test_round_close.py:5081`, `tests/test_round_close.py:5082`, `tests/test_round_close.py:5083`, `tests/test_round_close.py:5343`, `tests/test_round_close.py:5343`, `tests/test_round_close_outcome_resume.py:693`, `tests/test_round_close_outcome_resume.py:693`, `tests/test_round_evidence.py:940`, `tests/test_round_evidence.py:941`, `tests/test_round_evidence.py:3551`, `tests/test_round_evidence.py:3552`, `tests/test_runtime_execution_contract.py:11264`, `tests/test_runtime_execution_contract.py:13638`, `tests/test_runtime_execution_contract.py:13639`, `tests/test_skill_behaviour.py:2126`, `tests/test_skill_behaviour.py:2163`, `tests/test_skill_behaviour.py:6297`, `tests/test_source_field_census.py:1172`, `tests/test_source_field_census.py:1261`, `tests/test_source_field_census.py:1261`, `tests/test_terminal_effect_gate.py:469`, `tests/test_wave_driver.py:390`, `tests/test_wave_driver.py:4030`, `tests/test_wave_driver_2.py:649`, `tests/test_wave_driver_2.py:988`, `tests/test_wave_driver_2.py:3921`, `tests/test_wave_driver_2.py:3923`, `tests/test_wave_driver_2.py:5882`, `tests/test_wave_driver_2.py:6410`, `tests/test_wave_driver_routes.py:490`, `tests/test_wave_driver_routes.py:683`, `tests/test_wave_driver_routes.py:763`, `tests/artifact_layout.py`; target: 0

The source cell reaches its target with IMPL-1 in wave 1, so this card must keep it there. This lead reads what the card moves:

`tests/test_context_packet.py` — From the repository root run `python3 -c "import ast,re;from pathlib import Path;R=re.compile(r'(?<![\w/])docs/(?:audits|impl-guides)(?![\w-])');F=lambda c:isinstance(c,ast.Call) and 'identity' in (getattr(c.func,'id',None),getattr(c.func,'attr',None));K=lambda t:{id(a) for c in ast.walk(t) if F(c) for x in c.args for a in ast.walk(x)};V=lambda t,k:{'identity':sum(1 for c in ast.walk(t) if F(c)),'rewritable':sum(1 for n in ast.walk(t) if isinstance(n,ast.Constant) and isinstance(n.value,str) and R.search(n.value) and id(n) not in k)};print({m:(lambda t:V(t,K(t)))(ast.parse(Path(f'tests/{m}.py').read_text(encoding='utf-8'))) for m in ['test_round_evidence','test_report_preflight','test_context_packet','test_lifecycle_paths','test_codex_native_flow']})"`. For `tests/test_round_evidence.py`, `tests/test_report_preflight.py`, `tests/test_context_packet.py`, `tests/test_lifecycle_paths.py` and `tests/test_codex_native_flow.py` it prints, per module, `identity` and `rewritable`, as IMPL-2's lead does. At the planning base it prints `{'test_round_evidence': {'identity': 0, 'rewritable': 133}, 'test_report_preflight': {'identity': 0, 'rewritable': 54}, 'test_context_packet': {'identity': 0, 'rewritable': 161}, 'test_lifecycle_paths': {'identity': 0, 'rewritable': 6}, 'test_codex_native_flow': {'identity': 0, 'rewritable': 3}}`; IMPL-1's five rewrites raise `rewritable` before this card starts. Every key is an exact structural count of the module's AST.

#### What to do

1. Run each lane module under the selector and in legacy, one module process at a time: `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new python3 -m unittest tests.test_round_evidence`, the same without the selector, and likewise for `tests.test_report_preflight`, `tests.test_context_packet` and `tests.test_lifecycle_paths`.
2. Adjudicate every test that is red in layout `new` and green in legacy as exactly one of three things:
   - **A literal naming a folded identity.** Mark it `identity(...)`.
   - **A spelling the hook cannot see.** Write it as one full path literal.
   - **A product defect.** Change no `tools/` or `references/` byte. Record the test id, both outcomes, the mechanism, the falsifying input and the product function.
3. Settle the context-packet candidate. Confirm it as a product defect with its falsifying input and the product function, or refute it by naming the literal that caused it. Each `tests.test_context_packet` test it reddens is a residual, never marked.
4. Rewrite the bare segment in `tests/test_codex_native_flow.py`'s `NativeFlowTests.setup_guide` as one full path literal, so the guide that `test_native_declaration_rederives_the_retry_pair` writes lands under `docs/plumbrule/impl-guides/` in layout `new`. Leave every other byte of that module and its legacy outcome unchanged.
5. Keep `tests.test_lifecycle_paths`' owner tests and `tests.test_context_packet.OnDemandArtifactRootTests`, which build both spellings or both layouts by hand, running the same in both lane layouts.
6. Keep every test honest. No test skips, branches on or reads the active layout, and no assertion is weakened, narrowed or deleted. Legacy outcomes and each module's test count stay unchanged.
7. A red caused by a helper that `tests.test_round_close` or `tests.test_finding_guard` defines is a residual naming that helper: IMPL-2 or IMPL-4 may already mark it in the same wave, and IMPL-9 re-reads it after integration.

Reuse: IMPL-1's `identity` and selector; the source's `…/ldr/readings/negative-control-v156-cr02.patch`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/test_round_evidence.py`, `tests/test_report_preflight.py`, `tests/test_context_packet.py`, `tests/test_lifecycle_paths.py`, `tests/test_codex_native_flow.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints nothing at the round's result commit.
- [ ] Under the selector `new`, every test of the four lane modules passes except the residuals the implementation report lists, each with its test id, both outcomes, its mechanism and the product function or out-of-scope file it names. In legacy the four pass with their baseline test counts (234, 72, 56 and 22), and `tests.test_codex_native_flow` passes with its 27. This is measured with the step-1 commands, one module per process.
- [ ] The context-packet candidate is settled in the implementation report: confirmed, with its falsifying input and the product function, or refuted, naming the literal that caused it.
- [ ] The negative control still discriminates. On a disposable clone of the result commit with `…/ldr/readings/negative-control-v156-cr02.patch` applied, at least one `tests.test_context_packet` test is red in layout `new` and green in legacy, and none is red in legacy and green in layout `new` (`E-07`).
- [ ] The fold-off control holds on a disposable clone of the result commit with `…/ldr/plan/fold-off-control.patch` applied: at least one test of each lane module is red in layout `new` and green in legacy.
- [ ] Under the selector `new`, the guide `test_native_declaration_rederives_the_retry_pair` writes lies under `docs/plumbrule/impl-guides/`, and the test passes in both lane layouts.
- [ ] Lead L5 at this card's result commit is recorded. `rewritable` stays above 0 for each lane module, and the implementation report names each marked literal group with its reason.
- [ ] `git diff --stat` over the card's commit names only the card's five files; no `tools/`, `references/` or `SKILL.md` byte moves.
- [ ] IMPL-1's census still passes (`tests.test_artifact_layout`), and lead L1 still prints `'unclassified': []`.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files.
- [ ] Existing tests pass.
- [ ] No new test is owed: the negative and fold-off controls are this change's own falsifying checks.
- [ ] Local gate block passes.

#### Edge cases
- `OnDemandArtifactRootTests.test_a_card_selector_reads_its_bound_dependency_in_both_layouts` passes in both lane layouts and still builds each layout it names.
- `OwnerConversionTests.test_canonical_ref_folds_both_spellings_and_nothing_else` still feeds the owner both spellings in both lane layouts.
- A `tests.test_context_packet` test reddened by the candidate is reported, never marked, so the lane can hold it.
- Not testable inside the card, and why: whether the candidate is filed is the coordinator's step; IMPL-9 holds it under the filed ref.

#### Test scenarios
- **Integration:** under the selector `new`, `tests.test_lifecycle_paths.OwnerConversionTests` passes, after failing 3 of its methods under the naive stand-in.
- **Integration:** with the v156 `CR-02` patch applied, `tests.test_context_packet.LosslessContextPacketTests.test_active_direct_package_packets_each_card_and_the_combined_set` is red in layout `new` and green in legacy (`E-07`).

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-9

### IMPL-6: the `First found by:` clause rule — `references/finding-class.md` `## Declaration` states it, `finding_classes` refuses a missing, doubled or unknown-word clause in a `CR-`, `LCR-` or `IV-` row, and the reader fixtures, the seven end-to-end fixture rows and the six worked templates carry it

**Source:** `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-03`
**Severity/Priority:** medium
**Workstream:** F — the first-found-by clause
**Wave:** 2
**Reasoning tier:** standard
**Decision needed:** How do the six `SKILL.md` worked templates carry the clause? `tests.test_falsifiable_card_contract.FindingClassTemplateTests.test_each_worked_block_declares_all_rows_and_one_removed_clause_reddens` asserts that `report_preflight.finding_class_errors` finds nothing in the worked block of `extended-code-review/SKILL.md`, `pragmatic-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `tests-review/SKILL.md` and `impl-verify/SKILL.md`. That is 16 rows, and `redo-code-review/SKILL.md` shows its `CR-01` row twice, so 17 row edits. A rule inside `finding_classes`, the source's mechanism (`OP-03`, `E-11`), reddens all six (measured on a stand-in rule). The source counted no `SKILL.md` change (`E-13`), and the coordinator's brief says never to grow a `SKILL.md`. **A (recommended):** byte-neutrally. Each worked row gains its clause (an `IV-` row before `Reach:`) and gives up the same number of bytes of its own example prose, so every one of the six files keeps its byte count and no instruction sentence changes. Measured on `pragmatic-review/SKILL.md`: three clauses plus trimmed example prose keep it at 12,351 B, its template subtest passes, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, `python3 tools/skill_payload_budget.py` exits 0 and `tests.test_artifact_roots` passes. If a file's rows cannot give up the bytes without changing a value a reader pins, the card falls back to B for that file inside this round and records it under `## Deviations from plan`. Cost: example wording in six skill templates changes. **B:** grow each template by its clauses, about +24 B a row, about +408 B over six mandatory-path files: five in the `review` family and `impl-verify/SKILL.md` in `delivery`, which stays under the 48,000 B target at about 47,277 B. The final close's `context` step re-records the figures they move. Cost: it contradicts the brief's rule. **C:** leave `finding_class_errors` unchanged and add the clause check as a sibling reader that the two staged tests also call, with no `SKILL.md` byte change. Cost: it departs from the source's "through `finding_class_errors`", and the six templates keep teaching a row shape the staged gate refuses.
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 6275 tests in 561.6s across 151 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ab4460c1b23c6f4d152f17c3617dc1364169df14` on this host by the 16.12.57 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_falsifiable_card_contract` 7.3 s (231 tests), `tests.test_delivery_flow_e2e` 150.3 s (18 tests), `tests.test_delivery_flow_e2e_4` 108.0 s (3 tests), `tests.test_delivery_flow_e2e_5` 237.0 s (2 tests), `tests.test_consumer_chain_e2e` 285.1 s (26 tests), `tests.test_consumer_chain_e2e_5` 318.1 s (1 tests), `tests.test_replan_admission_e2e` 261.6 s (2 tests), `tests.test_skill_behaviour` 16.3 s (293 tests), `tests.test_gate_reader_scope_contract` 3.4 s (23 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

No artifact records who first found a defect (`E-10`). Whether the matrix, the new lane or review finds layout defects before consumers could so far only be re-derived by hand, as `E-09` did for 35 rows. `G-421-Q6` fixes the words (`consumer`, `matrix`, `review`, `differential`, with an optional ` — {evidence}` after the word), and `G-421-Q7` fixes the place: one clause per `CR-`, `LCR-` or `IV-` row of a new source or verification report, the population of `Class:`, before `Reach:` in an `IV-` row, enforced by `finding_classes` and prospective.

The class rule's own cycle grew the same six templates (`b72603a7`) and needed an unplanned integration repair for two end-to-end fixture rows (`61518a83`). This card plans both from the start: the measured reach is in `## Planning base and evidence`.

Of `OP-03`'s Area, `tools/first_found_by.py` and `tests/test_first_found_by.py` are IMPL-7's. `CLAUDE.md` is "the OP-02 bullet", one bullet naming the seam, the lane and the record (`G-421-Q10`), which IMPL-8 writes in wave 3.

#### Reading at guide time

`docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-03` — Read how: `python3 -c "import re,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tools.first_found_by';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;D=getattr(M,'SEED',{});W=('consumer','matrix','review','differential');B=chr(124);N=lambda p:int(p.stem.rsplit('v',1)[1]);[print(r) for p in sorted(Path('docs/audits').glob('pragmatic-review-report-v*.md'),key=N) if N(p)>=130 for l in p.read_text(encoding='utf-8').splitlines() if l.startswith((B+' CR-',B+' LCR-',B+' IV-')) for r in [p.as_posix()+'#'+l.split(B)[1].strip()] for F in [re.findall(r'First found by: ([a-z]+)',l)] if r not in D and not (len(F)==1 and F[0] in W)]"` — from the toolkit root. Proxy: a finding row is a line starting with a table bar, a space and `CR-`, `LCR-` or `IV-`, and the clause is the regular expression `First found by: ([a-z]+)` over that line; negative control: a planted `docs/audits/pragmatic-review-report-v999.md` row with `First found by: review` → not listed. Rows with `First found by: consumers`, with two clauses, or with none → listed (E-14). Positive control: a stand-in `tools/first_found_by.py` whose `SEED` holds `docs/audits/pragmatic-review-report-v130.md#CR-01` → that line drops (E-14)

Value at emission: 35 instances: `docs/audits/pragmatic-review-report-v130.md#CR-01`, `docs/audits/pragmatic-review-report-v131.md#CR-01`, `docs/audits/pragmatic-review-report-v131.md#CR-02`, `docs/audits/pragmatic-review-report-v132.md#CR-01`, `docs/audits/pragmatic-review-report-v132.md#CR-02`, `docs/audits/pragmatic-review-report-v133.md#CR-01`, `docs/audits/pragmatic-review-report-v134.md#CR-01`, `docs/audits/pragmatic-review-report-v135.md#CR-01`, `docs/audits/pragmatic-review-report-v136.md#CR-01`, `docs/audits/pragmatic-review-report-v137.md#CR-01`, `docs/audits/pragmatic-review-report-v138.md#CR-01`, `docs/audits/pragmatic-review-report-v139.md#CR-01`, `docs/audits/pragmatic-review-report-v141.md#CR-01`, `docs/audits/pragmatic-review-report-v142.md#CR-01`, `docs/audits/pragmatic-review-report-v143.md#CR-01`, `docs/audits/pragmatic-review-report-v144.md#CR-01`, `docs/audits/pragmatic-review-report-v145.md#CR-01`, `docs/audits/pragmatic-review-report-v146.md#CR-01`, `docs/audits/pragmatic-review-report-v146.md#CR-02`, `docs/audits/pragmatic-review-report-v147.md#CR-01`, `docs/audits/pragmatic-review-report-v148.md#CR-01`, `docs/audits/pragmatic-review-report-v149.md#CR-01`, `docs/audits/pragmatic-review-report-v150.md#CR-01`, `docs/audits/pragmatic-review-report-v150.md#CR-02`, `docs/audits/pragmatic-review-report-v150.md#CR-03`, `docs/audits/pragmatic-review-report-v151.md#CR-01`, `docs/audits/pragmatic-review-report-v151.md#CR-02`, `docs/audits/pragmatic-review-report-v151.md#CR-03`, `docs/audits/pragmatic-review-report-v152.md#CR-01`, `docs/audits/pragmatic-review-report-v153.md#CR-01`, `docs/audits/pragmatic-review-report-v154.md#CR-01`, `docs/audits/pragmatic-review-report-v155.md#CR-01`, `docs/audits/pragmatic-review-report-v156.md#CR-01`, `docs/audits/pragmatic-review-report-v156.md#CR-02`, `docs/audits/pragmatic-review-report-v157.md#CR-01`; target: 0

The source cell reads the seed and the clause together, so IMPL-7's `SEED` alone takes it to its target; re-run at the planning base it prints the same 35 lines. This lead reads the rule, which the cell does not:

`tools/report_preflight.py` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tools import report_preflight as r;T='## Findings\n\n| ID | Area | Severity | Location | Problem | Recommendation |\n|---|---|---|---|---|---|\n| CR-01 | 1 | med. | a.py | Stale. {}Class: singular — one named file | fix |\n';C={'missing':'','valid':'First found by: review. ','doubled':'First found by: review. First found by: matrix. ','unknown':'First found by: consumers. '};print({'refused':sorted(k for k,v in C.items() if r.finding_class_errors(T.format(v)))})"`. It feeds `tools/report_preflight.py`'s `finding_class_errors` one singular-class `CR-01` row four times, with no clause (`missing`), one valid clause (`valid`), two clauses (`doubled`) and an unknown word (`unknown`). It prints `refused`, the sorted cases whose row it refuses. At the planning base it prints `{'refused': []}`. On the stand-in `8e93e7b8` it prints `{'refused': ['doubled', 'missing', 'unknown']}`. The key is an exact reading of the reader's return values.

#### What to do

1. Amend `references/finding-class.md` `## Declaration` with the clause rule, in about 500 B:
   - every `CR-`, `LCR-` or `IV-` row of a new source or verification report carries exactly one reader-visible `First found by: {word}` clause;
   - the words are `consumer`, `matrix`, `review` and `differential`, with an optional ` — {evidence}` after the word, and `review` covers a reviewer, a verifier, the toolkit's own cycle and a release gate;
   - a row naming two origins takes the one its report states first;
   - in an `IV-` row the clause sits in the Problem cell before `Reach:`;
   - HTML comments and strikethrough declare nothing, and the rule is prospective, as the class rule is.
2. Extend `tools/report_preflight.py`'s `_finding_class_declarations`, which `finding_classes` and so `finding_class_errors` read, to refuse a missing, doubled or unknown-word clause in a `CR-`, `LCR-` or `IV-` row, and an `IV-` clause after `Reach:`. Give one error per row, naming the row's ID. Read visible text only, as the class clause is read. Keep `class_card_errors` and `class_sweep_errors` unchanged: they read declarations, not errors. Add no import that `tools/context_packet.py`'s sandboxed `read-source` reaches.
3. Update `tests/test_falsifiable_card_contract.py`:
   - the class fixtures (`FindingClassReaderTests`, the `WORKED` fixture of `TemplateTableShapeTests`, and `StagedFindingClassTests`' instance-only and class-wide sources) carry a valid clause wherever a test asserts no error, so each still pins only the defect it names;
   - add reader cases for a missing clause, a doubled clause, an unknown word (`consumers`), a valid clause with an evidence suffix, an `IV-` clause after `Reach:`, a clause inside an HTML comment (invisible, so refused as missing) and an `OP-` row (exempt).
4. Give each of the seven end-to-end fixture rows one clause, before `Reach:` in an `IV-` row: `First found by: review — verifier` for an `IV-` row and `First found by: review — reviewer` for the `CR-` source rows. The rows are in `tests/test_delivery_flow_e2e.py` (`_fixture_package` and `DeliveryFlowFixture._mid_round_observation`), `tests/test_delivery_flow_e2e_4.py`, `tests/test_delivery_flow_e2e_5.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_5.py` and `tests/test_replan_admission_e2e.py`. Change no other byte of those six modules.
5. Rewrite the six worked templates' rows (`extended-code-review/SKILL.md`, `pragmatic-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `tests-review/SKILL.md`, `impl-verify/SKILL.md`) per the answer to this card's decision. Under C, leave them as they are.
6. Edit no committed report: the rule is prospective.

Reuse:
- the class clause's reader: `_finding_class_declarations`, `_finding_rows` and `_visible` in `tools/report_preflight.py`; `grep -n "def _finding_class_declarations" tools/report_preflight.py` → hit.
- `CLASS_ROW_PREFIXES` for the row population, never a new prefix alternation.
- the stand-in clause check on `pstand3` (`8e93e7b8`) and its fixture list (`plan/runs/op03-standin-rule.txt`).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `references/finding-class.md`, `tools/report_preflight.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_4.py`, `tests/test_delivery_flow_e2e_5.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_5.py`, `tests/test_replan_admission_e2e.py`, `extended-code-review/SKILL.md`, `pragmatic-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `tests-review/SKILL.md`, `impl-verify/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Lead L6 prints `{'refused': ['doubled', 'missing', 'unknown']}` at this card's result commit. The planning base prints the value under `#### Reading at guide time`.
- [ ] The new reader cases pass. On a disposable clone of the result commit, reverting the clause check alone makes the missing, doubled and unknown-word cases fail, and the `OP-` row case still passes.
- [ ] These pass at the round's result commit: `tests.test_falsifiable_card_contract`'s `FindingClassReaderTests`, `FindingClassTemplateTests`, `TemplateTableShapeTests`, `FindingClassDocumentationTests` and `StagedFindingClassTests`, the 19 checks the stand-in rule reddened included.
- [ ] The decision is met. Under A, each of the six `SKILL.md` files keeps its planning-base size (14,843, 12,351, 20,152, 14,866, 14,907 and 47,205 B), and `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. Under B, each growth is recorded, and the final close's `context` step re-records it. Under C, no `SKILL.md` byte changes. Under any answer, `python3 tools/skill_payload_budget.py` exits 0.
- [ ] The end-to-end tests that publish the seven rows pass, each module in its own process, by class or test name: `tests.test_delivery_flow_e2e`, `tests.test_delivery_flow_e2e_4`, `tests.test_delivery_flow_e2e_5`, `tests.test_consumer_chain_e2e`, `tests.test_consumer_chain_e2e_5` and `tests.test_replan_admission_e2e`. One the sandbox refuses is a pending check.
- [ ] The readers of the templates pass at the round's result commit: `tests.test_artifact_roots`: `ArtifactRootWriterContractTests`; `tests.test_skill_behaviour`: `ContextCostTests` (under A or C).
- [ ] `tests/test_falsifiable_card_contract.py` stays a whole-module `markdown-falsifiability-reader`: `tests.test_gate_reader_scope_contract` passes whole at the round's result commit.
- [ ] The `CLAUDE.md` context one-liner prints `[]` for `references/finding-class.md`, and `FindingClassDocumentationTests.test_conditional_reference_and_reader_locations_are_pinned` passes.
- [ ] No committed report changes: `git diff --stat` over the card's commit names no path under `docs/`.
- [ ] `python3 -m mypy` exits 0, and `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- `First found by: review — reviewer` is valid: the evidence suffix follows the word.
- `First found by: consumers` is refused as an unknown word.
- Two clauses in one row are refused, even with the same word.
- An `IV-` row whose clause sits after `Reach:` is refused.
- A clause inside an HTML comment declares nothing, so its row is refused as missing.
- An `OP-` row owes no clause.
- Not testable inside this card, and why: whether every later reviewer writes the right word is a review's own judgment; the gate checks shape, not truth.

#### Test scenarios
- **Unit:** the same `IV-01` row with `First found by: review. Reach: none; …` passes, while `Reach: none; First found by: review` is refused as misplaced.
- **Unit:** a source whose `CR-01` row carries `First found by: matrix` and whose `CR-02` row carries none yields exactly one error, naming `CR-02`.
- **Integration:** `StagedFindingClassTests.test_staged_instance_only_source_reddens_and_class_wide_passes` passes with its class-wide source carrying a clause.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-8

### IMPL-7: the counter `tools/first_found_by.py` — a code-owned `SEED` of every `CR-`, `LCR-` and `IV-` row of the pragmatic reviews v130 to v157, each with its word, sub-origin and verbatim quote, a per-release CLI, and `tests/test_first_found_by.py`

**Source:** `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-03`
**Severity/Priority:** medium
**Workstream:** G — the first-found-by counter
**Wave:** 2
**Reasoning tier:** standard
**Decision needed:** How does `review-cycle/SKILL.md`'s step table claim the new `tools/first_found_by.py`? `tests.test_continuous_mode_contract.StepOwnershipTests.test_every_shipped_tool_is_claimed_by_a_step` requires the claim (measured: a stub module reddens it, naming `first_found_by.py`). The source counted no `SKILL.md` change, and the coordinator's brief says never to grow one. This is `G-419`'s question, for a second module. **A (recommended, `G-419`'s answer):** claim it byte-neutrally. The claim plus a compensating rewording inside `review-cycle/SKILL.md` keep it at 47,764 B. The rewording strips no `<resolved-toolkit>/` prefix from a tracked executable and changes no text a reader pins. If no wording keeps every reader below green, the card falls back to B inside this round and records it under `## Deviations from plan`. Cost: a writer-chosen rewording of unrelated `SKILL.md` prose; no recorded figure moves. **B:** grow the file by the claim alone. Measured on the stand-in, appending a semicolon and the module's path in a code span to the row `read open set and parked branches` adds 27 B (47,764 → 47,791 B, under the 48,000 B target). `StepOwnershipTests` and `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests` pass (22 tests), `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and the `CLAUDE.md` context one-liner prints `(39444, 'delivery')` (from `(39471, 'delivery')`). Cost: it contradicts the brief's rule and spends 27 B of the file's 236 B headroom. **C:** exempt the module in the test. Refused, as `G-419` refused it: it weakens a test.
**Test baseline:** `Ran 6275 tests in 561.6s across 151 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ab4460c1b23c6f4d152f17c3617dc1364169df14` on this host by the 16.12.57 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_continuous_mode_contract` 0.9 s (56 tests), `tests.test_lifecycle_gate_dispatch` 68.0 s (125 tests), `tests.test_lifecycle_path_census` 1.7 s (8 tests), `tests.test_source_field_census` 20.3 s (24 tests), `tests.test_finding_prefix_census` 3.0 s (1 tests), `tests.test_finding_guard` 46.5 s (178 tests), `tests.test_protected_runtime_record` 19.3 s (79 tests), `tests.test_version_consistency` 0.4 s (32 tests), `tests.test_concurrent_test_run` 2.9 s (54 tests), `tests.test_first_found_by` unmeasured. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`E-09`'s 35 hand adjudications live in the source author's evidence-only script `…/ldr/readings/first_found_by_seed.py`. Each carries a fragment quoted verbatim from its report, and the totals are consumer 21, review 11, matrix 3, differential 0. The review sub-origins are reviewer 5, own cycle 3, release gate 2 and verifier 1. Committed reports are immutable, so history can only enter through a code-owned table. `G-421-Q8` and `C-05` put it in `tools/first_found_by.py` as `SEED`: keyed by exact `report#ID`, quoting its report verbatim, verified by its own test, and writing no state, on the precedent of `CHAIN_MATRIX` and `NOT_LIFECYCLE`. No existing tool reads finding origins (`E-10`), and `tests/test_consumer_chain_e2e.py`'s `unshaped_consumer_reports` classifies consumer reports for chain-matrix provenance only. So a new module is needed.

A new `tools/` module meets these readers: `StepOwnershipTests` (the claim, this card's decision), the item-1 census `tests.test_lifecycle_path_census` (a lifecycle read must go through the typed sinks), the taint censuses of `tests.test_source_field_census`, `tests.test_finding_prefix_census`, and the `__package__` path-block convention of `CLAUDE.md` for a CLI that imports `tools.`. Of `OP-03`'s Area, `references/finding-class.md`, `tools/report_preflight.py` and `tests/test_falsifiable_card_contract.py` are IMPL-6's, and `CLAUDE.md`'s bullet is IMPL-8's.

#### Reading at guide time

`docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-03` — Read how: `python3 -c "import re,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');S='tools.first_found_by';M=__import__(S,fromlist=['x']) if u.find_spec(S) else None;D=getattr(M,'SEED',{});W=('consumer','matrix','review','differential');B=chr(124);N=lambda p:int(p.stem.rsplit('v',1)[1]);[print(r) for p in sorted(Path('docs/audits').glob('pragmatic-review-report-v*.md'),key=N) if N(p)>=130 for l in p.read_text(encoding='utf-8').splitlines() if l.startswith((B+' CR-',B+' LCR-',B+' IV-')) for r in [p.as_posix()+'#'+l.split(B)[1].strip()] for F in [re.findall(r'First found by: ([a-z]+)',l)] if r not in D and not (len(F)==1 and F[0] in W)]"` — from the toolkit root. Proxy: a finding row is a line starting with a table bar, a space and `CR-`, `LCR-` or `IV-`, and the clause is the regular expression `First found by: ([a-z]+)` over that line; negative control: a planted `docs/audits/pragmatic-review-report-v999.md` row with `First found by: review` → not listed. Rows with `First found by: consumers`, with two clauses, or with none → listed (E-14). Positive control: a stand-in `tools/first_found_by.py` whose `SEED` holds `docs/audits/pragmatic-review-report-v130.md#CR-01` → that line drops (E-14)

Value at emission: 35 instances: `docs/audits/pragmatic-review-report-v130.md#CR-01`, `docs/audits/pragmatic-review-report-v131.md#CR-01`, `docs/audits/pragmatic-review-report-v131.md#CR-02`, `docs/audits/pragmatic-review-report-v132.md#CR-01`, `docs/audits/pragmatic-review-report-v132.md#CR-02`, `docs/audits/pragmatic-review-report-v133.md#CR-01`, `docs/audits/pragmatic-review-report-v134.md#CR-01`, `docs/audits/pragmatic-review-report-v135.md#CR-01`, `docs/audits/pragmatic-review-report-v136.md#CR-01`, `docs/audits/pragmatic-review-report-v137.md#CR-01`, `docs/audits/pragmatic-review-report-v138.md#CR-01`, `docs/audits/pragmatic-review-report-v139.md#CR-01`, `docs/audits/pragmatic-review-report-v141.md#CR-01`, `docs/audits/pragmatic-review-report-v142.md#CR-01`, `docs/audits/pragmatic-review-report-v143.md#CR-01`, `docs/audits/pragmatic-review-report-v144.md#CR-01`, `docs/audits/pragmatic-review-report-v145.md#CR-01`, `docs/audits/pragmatic-review-report-v146.md#CR-01`, `docs/audits/pragmatic-review-report-v146.md#CR-02`, `docs/audits/pragmatic-review-report-v147.md#CR-01`, `docs/audits/pragmatic-review-report-v148.md#CR-01`, `docs/audits/pragmatic-review-report-v149.md#CR-01`, `docs/audits/pragmatic-review-report-v150.md#CR-01`, `docs/audits/pragmatic-review-report-v150.md#CR-02`, `docs/audits/pragmatic-review-report-v150.md#CR-03`, `docs/audits/pragmatic-review-report-v151.md#CR-01`, `docs/audits/pragmatic-review-report-v151.md#CR-02`, `docs/audits/pragmatic-review-report-v151.md#CR-03`, `docs/audits/pragmatic-review-report-v152.md#CR-01`, `docs/audits/pragmatic-review-report-v153.md#CR-01`, `docs/audits/pragmatic-review-report-v154.md#CR-01`, `docs/audits/pragmatic-review-report-v155.md#CR-01`, `docs/audits/pragmatic-review-report-v156.md#CR-01`, `docs/audits/pragmatic-review-report-v156.md#CR-02`, `docs/audits/pragmatic-review-report-v157.md#CR-01`; target: 0

The two lines above are the source cell and its value, verbatim; re-run at the planning base it prints the same 35 lines. This card's `SEED` takes it to nothing. This lead reads the seed's own values:

`tools/first_found_by.py` — From the repository root run `python3 -c "import sys,importlib.util as u;from collections import Counter;sys.path.insert(0,'.');S='tools.first_found_by';m=__import__(S,fromlist=['x']) if u.find_spec(S) else None;D=dict(getattr(m,'SEED',{})) if m else {};print({'seed':len(D),'reports':len({k.split('#')[0] for k in D}),'totals':dict(sorted(Counter(v[0] for v in D.values()).items())),'sub_origins':dict(sorted(Counter(v[1] for v in D.values()).items()))})"`. It prints four keys:
- `seed`: the number of `SEED` keys;
- `reports`: the distinct reports they name;
- `totals`: the count of each word;
- `sub_origins`: the count of each sub-origin.

At the planning base it prints `{'seed': 0, 'reports': 0, 'totals': {}, 'sub_origins': {}}`. Every key is an exact reading of the module's own table.

#### What to do

1. Create `tools/first_found_by.py`:
   - **The words.** `WORDS` holds the four words, the same set IMPL-6's rule accepts.
   - **`SEED`.** A `dict[str, tuple[str, str, str]]` from an exact `docs/audits/pragmatic-review-report-vN.md#ID` to `(word, sub-origin, quote)`, for every `CR-`, `LCR-` and `IV-` row of v130 to v157 (35 rows; v140 has none). Port it from `first_found_by_seed.py`'s adjudications with their quotes and sub-origins unchanged.
   - **The clause reader.** It reads one row's `First found by:` clause under the same shape rule as IMPL-6: exactly one, with a known word.
   - **`census(root)`.** Each pragmatic-review report from v130 on, every class row's origin, from its own clause or, before the boundary, from `SEED`.
   - **The release map.** A report maps to the oldest `CHANGELOG.md` section that cites it.
   - **The CLI.** `python3 tools/first_found_by.py [--root R]` prints one line per release with each word's count, then a total line.
   - **The path block.** The module-level `__package__` block `CLAUDE.md` names for a `tools` CLI that imports `tools.`.
   - **Lifecycle reads.** Every report read resolves through `tools.lifecycle_paths` (`physical_path`, `read_artifact`), so `tests.test_lifecycle_path_census` finds no new sink. The class-row population comes from `report_preflight.CLASS_ROW_PREFIXES`, so `tests.test_finding_prefix_census` sees no new alternation.
2. Create `tests/test_first_found_by.py`:
   - every `SEED` quote occurs verbatim in its report, opened by exact path;
   - every `SEED` key names an existing row, and every class row of v130 to v157 has a key;
   - the counts over `SEED` are consumer 21, review 11, matrix 3, differential 0;
   - the CLI runs as a real subprocess with the repository root filtered out of `PYTHONPATH`, over a synthetic tree with planted reports and a planted `CHANGELOG.md`, and prints the expected per-release lines;
   - a planted row with a valid clause and no seed key is counted, while one with a doubled clause is refused by name;
   - the module builds no Git fixture, so it stays outside IMPL-1's census population, and it globs no lifecycle root.
3. Claim `tools/first_found_by.py` in `review-cycle/SKILL.md`'s step table per the answer to this card's decision.

Reuse:
- the adjudications and their quotes: `…/ldr/readings/first_found_by_seed.py`, and its output `…/ldr/readings/first_found_by_seed.out`.
- `tools.lifecycle_paths`; `report_preflight.CLASS_ROW_PREFIXES`; `grep -n "^CLASS_ROW_PREFIXES" tools/report_preflight.py` → hit.
- the CLI-as-subprocess test shape `CLAUDE.md` names for `context_packet.py protected-payload`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `review-cycle/SKILL.md`
- New files: `tools/first_found_by.py`, `tests/test_first_found_by.py`
- Dependencies: none

#### Definition of Done
- [ ] `OP-03`'s reading prints nothing at the round's result commit, where the planning base prints its 35 lines.
- [ ] Lead L7 prints `{'seed': 35, 'reports': 28, 'totals': {'consumer': 21, 'matrix': 3, 'review': 11}, 'sub_origins': {'consumer': 21, 'matrix': 3, 'own-cycle': 3, 'release-gate': 2, 'reviewer': 5, 'verifier': 1}}` at this card's result commit. The planning base prints the value under `#### Reading at guide time`.
- [ ] Over this repository, the CLI's per-release counts for the seeded rows are those of `E-09`: 16.12.38 consumer 1 review 2; .39 consumer 2; .40 consumer 2; .41 consumer 1; .42 consumer 1; .43 review 1; .44 consumer 1; .45 review 1; .46 consumer 1; .47 consumer 1 review 1; .49 consumer 2 review 2; .50 review 1; .51 consumer 1; .52 review 1; .53 consumer 4 matrix 3; .54 consumer 1; .55 consumer 1; .56 consumer 2 review 1; .57 review 1.
- [ ] `tests/test_first_found_by.py` passes, its CLI test runs `tools/first_found_by.py` as a real subprocess with the repository root filtered out of `PYTHONPATH`, and on a disposable clone, changing one `SEED` quote by one character makes the quote test fail by that key.
- [ ] The decision is met. Under A, `review-cycle/SKILL.md` is 47,764 B. Under B, it is 47,791 B or the measured size of the chosen wording, and under the 48,000 B target. Under either, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`.
- [ ] The readers of a new `tools` module pass at the round's result commit: `tests.test_continuous_mode_contract`: `StepOwnershipTests`; `tests.test_lifecycle_gate_dispatch`: `InstalledToolkitRecipeSweepTests`, `LifecycleGateDispatchTests`; `tests.test_lifecycle_path_census`: `LifecycleSinkCensusTests`; `tests.test_source_field_census`: `SourceFieldCensusTests`, `PhysicalOpenCensusTests`; `tests.test_finding_prefix_census`: `FindingPrefixCensusTests`; `tests.test_finding_guard`: `AttemptedCardSubsetHistoryTests`; `tests.test_protected_runtime_record`: `ProtectedRuntimeRecordTests`; `tests.test_version_consistency`: `VersionConsistencyTests`.
- [ ] The readers of a new test module pass at the round's result commit, as IMPL-1 names them, and lead L1 prints `'unplaced': []`, because `tests/test_first_found_by.py` builds no Git fixture.
- [ ] `python3 -m mypy` exits 0 with the new module checked strictly, `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files, and `coverage report --include='tools/*'` holds its floor of 83.
- [ ] No committed report changes: `git diff --stat` over the card's commit names no path under `docs/`.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- v140 has no class row, so it adds no key and no line.
- A report cited by two `CHANGELOG.md` sections maps to the older one.
- A report no section cites maps to `uncited`, which the CLI prints as its own line.
- A row with both a valid clause and a `SEED` key counts once, by its clause.
- A `SEED` key naming a row that does not exist is refused by the test, by key.
- Not testable inside this card, and why: whether the lane later finds a consumer-bound defect first is evidence for later releases, read through this CLI (the source's note under `## Expected effects`).

#### Test scenarios
- **Unit:** a synthetic tree with `pragmatic-review-report-v130.md` (a `CR-01` row with `First found by: matrix`) and a `CHANGELOG.md` whose `16.12.38` section cites it prints one line for `16.12.38` with `matrix 1`.
- **Unit:** a `SEED` entry whose quote is absent from its report fails the quote test, naming the key.
- **Integration:** the CLI over this repository prints `E-09`'s per-release counts above.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-8

### IMPL-8: the lane in `tools/concurrent_test_run.py` — `--layout-differential`, a second layout-`new` child per lane member inside `full` with no coverage shard, the isolated re-run, the `DIFFERENTIAL`, `HELD`, `STALE`, `FLAKE` and `LANE` records and the exit status; `KNOWN_DIFFERENTIAL`; one `references/gate-depth.md` sentence; the `CLAUDE.md` bullet; the runner self-tests

**Source:** `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-02`
**Severity/Priority:** medium
**Workstream:** H — the lane
**Wave:** 3
**Reasoning tier:** standard
**Test baseline:** `Ran 6275 tests in 561.6s across 151 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ab4460c1b23c6f4d152f17c3617dc1364169df14` on this host by the 16.12.57 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_concurrent_test_run` 2.9 s (54 tests), `tests.test_gate_depth` 1.0 s (19 tests), `tests.test_host_gate_lock` 37.4 s (22 tests), `tests.test_lifecycle_gate_dispatch` 68.0 s (125 tests), `tests.test_report_content_contract` 33.5 s (175 tests), `tests.test_round_evidence` 159.4 s (234 tests), `tests.test_tests_review_contract` 0.7 s (83 tests), `tests.test_version_consistency` 0.4 s (32 tests), `tests.test_project_context_contract` 0.6 s (23 tests), `tests.test_wave_driver_2` 255.8 s (117 tests), `tests.test_foreign_repo_gate` 39.6 s (65 tests), `tests.test_gate_scope` 0.5 s (64 tests), `tests.test_skill_behaviour` 16.3 s (293 tests), `tests.test_falsifiable_card_contract` 7.3 s (231 tests), `tests.test_lightweight_contract` 15.8 s (130 tests), `tests.test_binding_behaviour_claim_contract` 2.3 s (12 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

No run of the suite compares layouts, so a layout-`new` defect surfaces only where a consumer, the six-shape chain matrix or a reviewer hits it: 21, 3 and 11 of the last 35 findings (`E-09`). `G-421-Q4` places the lane inside `full`: each lane member runs a second child in layout `new` with no coverage shard, so the four floors read the legacy run unchanged. `--layout-differential` runs only the lane, in both layouts; `fast` and `wave` are unchanged.

`G-421-Q5` defines the differential. A test whose outcomes differ is re-run once alone in each layout. If it differs again, it is a `DIFFERENTIAL` record and the run fails. If not, it is named a flake under `references/gate-depth.md`'s rule. A held entry prints `HELD`, and one that no longer differs fails as stale.

The runner is in mypy's strict `files` root and must not import the `tests` package statically. `_gate_scope_module` already resolves `tests.gate_scope` dynamically for that reason, so the lane reads `LANE` and `KNOWN_DIFFERENTIAL` the same way.

The runner's existing readers stay green:
- the existing summary line `Ran N tests in …s across M modules (K failed)` and the `Failing records:` block keep their meaning, the legacy children only;
- `recorded_seconds` keeps ordering by the legacy runs;
- nothing reads the timing log back (`TimingLogTests`).

This card writes the `CLAUDE.md` bullet `G-421-Q10` names, which also names `OP-03`'s record, after IMPL-6 and IMPL-7 land in wave 2. Of `OP-02`'s Area, the lane modules' identity literals are IMPL-9's and, for the bulk, IMPL-2 to IMPL-5's.

#### Reading at guide time

`docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-02` — Read how: `python3 -c "import ast,subprocess,sys;from pathlib import Path;R='tools/concurrent_test_run.py';F=any(isinstance(n,ast.Constant) and n.value=='--layout-differential' for n in ast.walk(ast.parse(Path(R).read_text(encoding='utf-8'))));O=subprocess.run([sys.executable,R,'--layout-differential'],capture_output=True,text=True).stdout.splitlines() if F else [];[print(l) for l in O if l.startswith('DIFFERENTIAL ')];F or print(R)"` — from the toolkit root. The option's presence is read as an exact AST constant; the run is the named lane. Proxy: a line-start match on `DIFFERENTIAL ` stands in for "a differential record"; negative control: a stand-in runner that prints `PASS DIFFERENTIAL tests.test_context_packet.LosslessContextPacketTests.test_y` → not printed (E-14). Positive control: the same stand-in printing `DIFFERENTIAL tests.test_context_packet.LosslessContextPacketTests.test_x legacy=ok new=FAIL` → that line; with its option renamed → `tools/concurrent_test_run.py` (E-14). Forward reading: the naive stand-in lane gives 681 non-ok in layout `new` and 0 in legacy over the 11 modules (E-06). With v156 CR-02 reverted it gives 20 more layout-`new`-only reds in `test_context_packet` and none in legacy only (E-07)

Value at emission: 1 instance: `tools/concurrent_test_run.py`; target: 0

The two lines above are the source cell and its value, verbatim; re-run at the planning base it prints the same line. This card's option makes the cell run the lane, and IMPL-9 takes its records to nothing. This lead reads what this card adds:

`tools/concurrent_test_run.py` — From the repository root run `python3 -c "import ast,sys,importlib.util as u;from pathlib import Path;sys.path.insert(0,'.');T=ast.parse(Path('tools/concurrent_test_run.py').read_text(encoding='utf-8'));S='tests.artifact_layout';m=__import__(S,fromlist=['x']) if u.find_spec(S) else None;print({'option':any(isinstance(n,ast.Constant) and n.value=='--layout-differential' for n in ast.walk(T)),'known':type(getattr(m,'KNOWN_DIFFERENTIAL',None)).__name__ if m else 'absent'})"`. It prints two keys:
- `option`: whether the runner's AST holds the constant `--layout-differential`;
- `known`: the type name of `tests.artifact_layout.KNOWN_DIFFERENTIAL`, or `absent` while the seam is absent.

At the planning base it prints `{'option': False, 'known': 'absent'}`. Both keys are exact structural readings.

#### What to do

1. Add `--layout-differential` to `tools/concurrent_test_run.py`. It runs every `LANE` module twice: once in legacy and once with `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` in that child's environment. Both run under plain `unittest`, with no coverage and no shard. It prints the records below and exits 1 on any `DIFFERENTIAL` or `STALE`, 0 otherwise. A root with no seam has an empty lane, and the option then says so and exits 0.
2. Inside a `full` run without `--module`, add one layout-`new` child per `LANE` member to the same pool, with no coverage shard. `missing_shards` and `coverage combine` read the legacy shards only. The existing `Ran …` line and `Failing records:` block keep counting the legacy children only. The lane's records and one summary line print after them. `--module` runs and the `fast` and `wave` depths start no lane child. The host-gate hold and the module bound (`MODULE_TIMEOUT_SECONDS`) are unchanged.
3. Compare each module's two children by their `FAIL:` and `ERROR:` records (`failing_records`). A test absent from one layout's records is `ok` there. Re-run each differing test once, alone, in each layout, by its method id: a subtest re-runs its parent method. Print each record on its own line:
   - `DIFFERENTIAL {test id} legacy={outcome} new={outcome}` when the re-run differs again;
   - `FLAKE {test id} legacy={outcome} new={outcome}` when it does not (the exit status is unaffected);
   - `HELD {test id} {ref}` for a differing test `KNOWN_DIFFERENTIAL` names;
   - `STALE {test id} {ref}` for a `KNOWN_DIFFERENTIAL` entry that no longer differs;
   - `LANE modules={n} differential={d} held={h} stale={s} flaky={f}`, once, after them.
4. Read `LANE` and `KNOWN_DIFFERENTIAL` from the root's `tests.artifact_layout` dynamically, the way `_gate_scope_module` resolves `tests.gate_scope`, never through a static import of `tests`.
5. Add `KNOWN_DIFFERENTIAL: dict[str, str]` (test id to exact finding ref) to `tests/artifact_layout.py`, empty in this card; IMPL-9 fills it.
6. A layout-`new` child's timing record carries its layout, or none is written, so `recorded_seconds` keeps reading the legacy runs. Nothing reads the log back.
7. Add one sentence to `references/gate-depth.md` `## Membership`, of at most about 300 B: `full` also runs the layout-differential lane, the lane modules' second child under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` with no coverage shard, and a differing outcome fails the run.
8. Add one bullet to `CLAUDE.md`'s `## Conventions`, of at most about 500 B, naming:
   - the seam: `tests/artifact_layout.py`, the selector and `identity()`;
   - the lane: `--layout-differential`, inside `full`, `DIFFERENTIAL` and `HELD`;
   - the record: the `First found by:` clause, `references/finding-class.md`, and `tools/first_found_by.py`.

   Add a short note under `## Quality gates`, outside the fenced command block, that `python3 tools/concurrent_test_run.py` at `full` runs the lane. Change no line of the fenced block itself, no figure line and no `- Version:` line.
9. Extend `tests/test_concurrent_test_run.py` with lane self-tests on `FakeSubprocess` and `ConcurrentRunnerHarness`:
   - planted outcomes legacy `ok` and new `FAIL` whose re-run differs again print `DIFFERENTIAL … legacy=ok new=FAIL` and exit 1;
   - a difference the re-run does not repeat prints `FLAKE` and exits 0;
   - a held differing test prints `HELD` and exits 0, and a held test that no longer differs prints `STALE` and exits 1;
   - the layout-`new` child writes no shard and the floors' dataset is unchanged;
   - the `Ran` line counts the legacy children only;
   - `--module` and `--depth wave` start no lane child;
   - the selector is set in exactly the lane child's environment.

Reuse:
- `failing_records`, `_run_child`, `run_modules`, `child_environment`, `shard_file` and `_gate_scope_module` in `tools/concurrent_test_run.py`; `grep -n "def failing_records\|def _gate_scope_module" tools/concurrent_test_run.py` → hit.
- the test harness `FakeSubprocess` and `ConcurrentRunnerHarness` in `tests/test_concurrent_test_run.py`.
- the source author's evidence-only stand-in runner `…/ldr/readings/lane_standin.py` for the per-test outcome shape.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`, `references/gate-depth.md`, `CLAUDE.md`, `tests/artifact_layout.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] Lead L8 prints `{'option': True, 'known': 'dict'}` at this card's result commit. The planning base prints the value under `#### Reading at guide time`.
- [ ] `OP-02`'s reading no longer prints `tools/concurrent_test_run.py` at this card's result commit: it now runs the lane. Its `DIFFERENTIAL` lines at this card's result commit are recorded for IMPL-9, not a target here.
- [ ] Every lane self-test passes. On a disposable clone of the result commit, dropping the isolated re-run makes the `FLAKE` test fail, and dropping the stale check makes the `STALE` test fail.
- [ ] The existing runner readers pass at the round's result commit:
  - `tests.test_concurrent_test_run` whole;
  - `tests.test_gate_depth`: `GateDepthReaderTests`, `RunnerDepthContractTests`, `CumulativeDepthTests`, `AdmittedGateDepthTests`;
  - `tests.test_host_gate_lock`: `HostGateCase`, `ScopeTests`;
  - `tests.test_lifecycle_gate_dispatch`: `LifecycleGateDispatchTests`;
  - `tests.test_report_content_contract`: `WholeTreeReadingPreconditionTests`;
  - `tests.test_round_evidence`: `ReceiptRoleCensusTests`;
  - `tests.test_tests_review_contract`: `TestsReviewDurationLensTests`;
  - `tests.test_version_consistency`: `VersionConsistencyTests`;
  - `tests.test_wave_driver_2`: `CloseRoundTests`, `LaunchVerifyTests`;
  - `tests.test_foreign_repo_gate`: `ConsumerIntegrationGateTests`;
  - `tests.test_gate_scope`: `DiscoveryTests`.
- [ ] `references/gate-depth.md` grows by one sentence. The `CLAUDE.md` context one-liner prints `(N, 'delivery')` for it with `N` at least 25,900 (measured on the stand-in: `(26057, 'delivery')` for +245 B). Its readers pass at the round's result commit: `tests.test_gate_depth`: `CumulativeDepthTests`; `tests.test_falsifiable_card_contract`: `PinnedLiteralKeyTests`; `tests.test_lifecycle_gate_dispatch` and `tests.test_skill_behaviour` whole in the run of record.
- [ ] The two recorded context figures the sentence moves (`mandated_delivery_round.mandatory_path_bytes` and `distinct_bytes`) are re-recorded by the integration owner, never by this card: `tests.test_skill_behaviour.ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` fails between this card's commit and that re-record (measured), and passes after it.
- [ ] `CLAUDE.md` carries the one bullet and the note. The `CLAUDE.md` context one-liner prints `[]` for it, the fenced block, figure lines and `- Version:` line are unchanged, and its readers pass at the round's result commit:
  - `tests.test_version_consistency`: `VersionConsistencyTests`;
  - `tests.test_project_context_contract`: every class;
  - `tests.test_binding_behaviour_claim_contract`: `BindingBehaviourClaimTests`;
  - `tests.test_falsifiable_card_contract`: `FindingClassDocumentationTests`;
  - `tests.test_finding_guard`: `GateScopeDeclarationTests`, `StagedArtifactRoleGatePlanTests`;
  - `tests.test_lightweight_contract`: `LightweightContractTests`, `ReportStagingBulletTests`, `RepeatableArtifactTests`;
  - `tests.test_runtime_execution_contract`: `TaskClassRoutingPolicyTests`;
  - `tests.test_skill_behaviour`: `ContextBudgetGotchaTests`, `ByteLiteralCaseTests`, `NamingCellGotchaTests`;
  - `tests.test_tests_review_contract`: `InstallationTests`;
  - `tests.test_context_budget_rerecord`: `ContextBudgetRerecordTests`;
  - `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`.
- [ ] The bullet names no `test_…` code span that is not a defined test, and any text-presence assertion on `CLAUDE.md` declares `PROSE_CONTRACT_SUBJECT`.
- [ ] `python3 -m mypy` exits 0 (no static `tests` import), and `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the card's files.
- [ ] `coverage report --include='tools/*'` holds its floor of 83 in the run of record.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A lane module that errors at import in layout `new` only prints one `DIFFERENTIAL` for its load-failure record, never a silent pass.
- A subtest record re-runs its parent method alone, once per layout.
- A `HELD` test whose layout-`new` failure changes shape still prints `HELD`: it still differs.
- With no seam in the root, `--layout-differential` reports an empty lane and exits 0, and `full` starts no lane child.
- A shallower depth or a `--module` run is byte-identical to today's in its children and summary.
- Not testable inside this card, and why: whether the lane's wall time stays near `E-08`'s +50 to 60 s inside `full` depends on host load; IMPL-9 records it, and it is never a threshold.

#### Test scenarios
- **Unit:** two fake children of one lane module, legacy with no record and new with `FAIL: test_x (tests.test_m.C.test_x)`, plus a re-run that repeats them, print `DIFFERENTIAL tests.test_m.C.test_x legacy=ok new=FAIL` and exit 1.
- **Unit:** the same, with `KNOWN_DIFFERENTIAL` holding `tests.test_m.C.test_x`, print `HELD tests.test_m.C.test_x {ref}` and exit 0.
- **Integration:** `python3 tools/concurrent_test_run.py --module tests.test_gate_depth` starts no lane child and prints today's summary shape.

#### Dependencies
- Blocked by: IMPL-1, IMPL-6, IMPL-7
- Blocks: IMPL-9

### IMPL-9: the lane's first-run adjudication — every remaining differential resolved as a seam completion, an `identity()` literal or a filed product defect held in `KNOWN_DIFFERENTIAL`; v156 `CR-02`'s negative control and the fold-off control; the lane's measured time

**Source:** `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-02`
**Severity/Priority:** medium
**Workstream:** H — the lane
**Wave:** 3
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_runtime_execution_contract.py`
**Test baseline:** `Ran 6275 tests in 561.6s across 151 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ab4460c1b23c6f4d152f17c3617dc1364169df14` on this host by the 16.12.57 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_round_close` 148.4 s (187 tests), `tests.test_round_close_2` 252.9 s (131 tests), `tests.test_wave_driver` 150.0 s (181 tests), `tests.test_wave_driver_2` 255.8 s (117 tests), `tests.test_wave_driver_routes` 30.7 s (19 tests), `tests.test_finding_guard` 46.5 s (178 tests), `tests.test_finding_guard_2` 50.6 s (193 tests), `tests.test_report_preflight` 48.5 s (72 tests), `tests.test_context_packet` 26.0 s (56 tests), `tests.test_lifecycle_paths` 5.0 s (22 tests), `tests.test_round_evidence` 159.4 s (234 tests), `tests.test_report_content_contract` 33.5 s (175 tests), `tests.test_runtime_execution_contract` 9.1 s (317 tests), `tests.test_gate_reader_scope_contract` 3.4 s (23 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

The naive stand-in gave 681 layout-`new` non-ok results over the 11 modules and none in legacy (`E-06`). After IMPL-1's bare segments and IMPL-2 to IMPL-5's marks and completions, what reaches this card is their reported residuals and whatever the integrated tree shows that no single wave-2 worktree could see: a helper mark one card made that another card's module depends on, or a cause in a helper module outside every wave-2 Scope.

`G-421-Q5` gives each a verdict: a seam completion, an `identity()` literal, or, for a product defect, a pragmatic-review finding with `First found by: differential` held in `KNOWN_DIFFERENTIAL` under its exact ref. This package changes no `tools/` product module. The coordinator files each product defect between waves 2 and 3 and hands its exact ref to this card (`## Open at planning`).

With v156 `CR-02`'s selector resolution reverted, the stand-in lane turned 20 more `tests.test_context_packet` tests red in layout `new` only (`E-07`); the real lane must still discriminate. This card owns the 11 lane modules and the 17 non-lane `tests` modules they import, so it can complete any residual seam spelling. Of `OP-02`'s Area, the runner, `references/gate-depth.md`, `CLAUDE.md` and `tests/test_concurrent_test_run.py` are IMPL-8's.

#### Reading at guide time

`docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-02` — Read how: `python3 -c "import ast,subprocess,sys;from pathlib import Path;R='tools/concurrent_test_run.py';F=any(isinstance(n,ast.Constant) and n.value=='--layout-differential' for n in ast.walk(ast.parse(Path(R).read_text(encoding='utf-8'))));O=subprocess.run([sys.executable,R,'--layout-differential'],capture_output=True,text=True).stdout.splitlines() if F else [];[print(l) for l in O if l.startswith('DIFFERENTIAL ')];F or print(R)"` — from the toolkit root. The option's presence is read as an exact AST constant; the run is the named lane. Proxy: a line-start match on `DIFFERENTIAL ` stands in for "a differential record"; negative control: a stand-in runner that prints `PASS DIFFERENTIAL tests.test_context_packet.LosslessContextPacketTests.test_y` → not printed (E-14). Positive control: the same stand-in printing `DIFFERENTIAL tests.test_context_packet.LosslessContextPacketTests.test_x legacy=ok new=FAIL` → that line; with its option renamed → `tools/concurrent_test_run.py` (E-14). Forward reading: the naive stand-in lane gives 681 non-ok in layout `new` and 0 in legacy over the 11 modules (E-06). With v156 CR-02 reverted it gives 20 more layout-`new`-only reds in `test_context_packet` and none in legacy only (E-07)

Value at emission: 1 instance: `tools/concurrent_test_run.py`; target: 0

The two lines above are the source cell and its value, verbatim; re-run at the planning base it prints the same line. This card takes the lane's records to nothing. The cell prints nothing when the runner refuses or crashes, so this lead reads the run's exit status and summary:

`tests/artifact_layout.py` — From the repository root run `python3 -c "import subprocess,sys;p=subprocess.run([sys.executable,'tools/concurrent_test_run.py','--layout-differential'],capture_output=True,text=True);print({'exit':p.returncode,'lane':[l for l in p.stdout.splitlines() if l.startswith('LANE ')]})"`. It prints two keys:
- `exit`: the exit status of `python3 tools/concurrent_test_run.py --layout-differential`;
- `lane`: the `LANE` summary lines that run printed.

At the planning base it prints `{'exit': 2, 'lane': []}`, because the option does not exist. Both keys are exact readings of the run's own output.

#### What to do

1. Run `python3 tools/concurrent_test_run.py --layout-differential` on the integrated tree, and adjudicate every `DIFFERENTIAL` record, every residual IMPL-2 to IMPL-5 report and every `FLAKE` as exactly one of three things:
   - **A seam completion.** Write a spelling the hook cannot see as one full path literal in the lane module or the helper module that spells it.
   - **An `identity()` literal.** Mark a literal naming a folded identity.
   - **A product defect.** Change no `tools/` or `references/` byte. Add a `KNOWN_DIFFERENTIAL` entry to `tests/artifact_layout.py` for each test it reddens, under the exact ref the coordinator supplied through `prepare --decisions` (a filed pragmatic-review `CR-` row carrying `First found by: differential`). A product differential with no supplied ref stops this card `blocked`, naming the test id, both outcomes and the mechanism, never a guessed ref.
2. A `FLAKE` that does not repeat on a quiet re-run is named in the implementation report under `references/gate-depth.md`'s flake rule; one that repeats is a differential.
3. Keep every test honest. No test skips, branches on or reads the active layout, and no assertion is weakened, narrowed or deleted. A helper module's change leaves its own module's legacy outcomes and test count unchanged.
4. Run the source's negative control (`G-421-Q9`) in a managed probe worktree, per `references/managed-probe-worktrees.md`: apply `…/ldr/readings/negative-control-v156-cr02.patch` and run `--layout-differential` there.
5. Run the fold-off control on a disposable clone: apply `…/ldr/plan/fold-off-control.patch` and run `--layout-differential`.
6. Measure the lane's wall time alone (one `--layout-differential` run) and its share of a `full` run on the integrated tree, and record both with the host's load. Neither is a threshold (`A-03`).

Reuse: IMPL-1's `identity` and selector; IMPL-8's lane and records; the residual lists of IMPL-2 to IMPL-5's implementation returns.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/artifact_layout.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_report_preflight.py`, `tests/test_context_packet.py`, `tests/test_lifecycle_paths.py`, `tests/test_round_evidence.py`, `tests/claude_model_fixture.py`, `tests/report_authorship_fixture.py`, `tests/support.py`, `tests/test_codex_native_flow.py`, `tests/test_codex_wave.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_global_gate_resumption.py`, `tests/test_implementation_authorship.py`, `tests/test_launch_preconditions.py`, `tests/test_measurement_corrections.py`, `tests/test_protected_runtime_record.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_runtime_execution_contract.py`, `tests/test_tier_honouring.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-02`'s reading prints nothing at the round's result commit, where the planning base prints its one line.
- [ ] Lead L9 prints `'exit': 0` and one `'lane'` line, `LANE modules=11 differential=0 held={h} stale=0 flaky={f}`, at the round's result commit. `{h}` equals the number of `KNOWN_DIFFERENTIAL` entries, and `{f}` is 0 or each flake is named in the implementation report. The planning base prints the value under `#### Reading at guide time`.
- [ ] Every `KNOWN_DIFFERENTIAL` value names an existing `CR-` row whose own text carries exactly one `First found by: differential` clause. Read it with `python3 -c "import re,sys;sys.path.insert(0,'.');from pathlib import Path;from tests.artifact_layout import KNOWN_DIFFERENTIAL as K;B=chr(124);print(sorted(r for r in set(K.values()) if not any(l.startswith(B+' '+r.split('#')[1]+' '+B) and len(re.findall(r'First found by: differential',l))==1 for l in Path(r.split('#')[0]).read_text(encoding='utf-8').splitlines())))"`, which prints `[]` at the round's result commit.
- [ ] The negative control discriminates. In the managed probe worktree with v156 `CR-02`'s selector resolution reverted, `--layout-differential` prints at least one `DIFFERENTIAL tests.test_context_packet.… legacy=ok new=…` record and none with legacy red and new `ok`.
- [ ] The fold-off control discriminates. On the disposable clone with the fold disabled, `--layout-differential` prints at least one `DIFFERENTIAL … legacy=ok new=…` record for each lane module. A module with none is named in the implementation report with the reason none of its expectations depends on the fold.
- [ ] The whole tree passes in legacy, and the run of record's `full` gate, lane included, exits 0 at the round's result commit.
- [ ] The lane's measured wall time alone and its share inside `full` are recorded in the implementation report, beside the host's load, as `A-03` asks.
- [ ] Every helper-module change is a full path literal or an `identity()` mark, and each helper module still passes with its baseline test count in the run of record.
- [ ] `git diff --stat` over this card's commit names no path under `tools/` or `references/`, and no `SKILL.md`.
- [ ] IMPL-1's census still passes, and lead L1 prints `'unplaced': []` and `'unclassified': []`.
- [ ] The gate readers this card scopes stay whole-module `markdown-*` readers: `tests.test_gate_reader_scope_contract` passes whole at the round's result commit.
- [ ] `python3 -m ruff format --check` and `python3 -m ruff check` exit 0 over the files this card changes.
- [ ] Existing tests pass.
- [ ] No new test is owed: the negative and fold-off controls are this change's own falsifying checks.
- [ ] Local gate block passes.

#### Edge cases
- A product differential whose test stops differing once its defect is fixed later prints `STALE`, which fails the gate until its entry leaves `KNOWN_DIFFERENTIAL`.
- A residual one wave-2 card reported against another card's helper, already resolved at integration, needs no change: it simply no longer differs.
- The negative control's reverted patch reaches only the probe worktree, never the tree under test.
- Not testable inside the card, and why: whether a filed product defect is later repaired is the P1 route's work, outside this package (`G-421-Q5`).

#### Test scenarios
- **Integration:** `python3 tools/concurrent_test_run.py --layout-differential` at the result commit exits 0 and prints one `LANE` line with `differential=0`.
- **Integration:** with v156 `CR-02`'s selector resolution reverted, the same run prints at least one `DIFFERENTIAL tests.test_context_packet.…` record with `legacy=ok`.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-8
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1's one agent runs natively on Claude at `high`, because `X-10` keeps `high` with Claude. Waves 2 and 3 are delegated: their agents run through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. They are `standard`, and their integrator and fix stages run at that tier. IMPL-6's and IMPL-7's decisions are answered before wave 2 is prepared. The product-differential refs reach Agent 8 before wave 3 is prepared. No commit lands between a wave's cut and its close.

IMPL-6 and IMPL-7 depend on no wave-1 card. They take wave 2 because a wave that mixed them, as delegated cards, with Agent 1's native `high` card is the wave-scale plan defect `references/runtime-execution.md` Step 2 names. Their files are disjoint from every other wave-2 agent's.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: the layout seam** — IMPL-1 — files: `tests/artifact_layout.py`, `tests/test_artifact_layout.py`, `tests/__init__.py`, `tests/test_round_close.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/test_finding_guard.py`, `tests/test_report_preflight.py`, `tests/test_context_packet.py`, `tests/test_round_evidence.py` — complexity: L — reasoning: high

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: dependency — IMPL-2 to IMPL-5 require IMPL-1's selector, hook and `identity()`, and no wave-2 card can share Agent 1, because `X-10` delegates `standard` and keeps `high` with Claude
- Relation forced by: file ownership — wave 1 rewrites `tests/test_round_close.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/test_finding_guard.py`, `tests/test_report_preflight.py` and `tests/test_round_evidence.py`, which wave 2 owns
- **Agent 2 — Workstream B: round_close lane modules** — IMPL-2 — files: `tests/test_round_close.py`, `tests/test_round_close_2.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: wave_driver lane modules** — IMPL-3 — files: `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: finding-guard lane modules** — IMPL-4 — files: `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py` — complexity: L — reasoning: standard
- **Agent 5 — Workstream E: reader lane modules** — IMPL-5 — files: `tests/test_round_evidence.py`, `tests/test_report_preflight.py`, `tests/test_context_packet.py`, `tests/test_lifecycle_paths.py`, `tests/test_codex_native_flow.py` — complexity: M — reasoning: standard
- **Agent 6 — Workstream F: the first-found-by clause** — IMPL-6 — files: `references/finding-class.md`, `tools/report_preflight.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_4.py`, `tests/test_delivery_flow_e2e_5.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_5.py`, `tests/test_replan_admission_e2e.py`, `extended-code-review/SKILL.md`, `pragmatic-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `tests-review/SKILL.md`, `impl-verify/SKILL.md` — complexity: M — reasoning: standard
- **Agent 7 — Workstream G: the first-found-by counter** — IMPL-7 — files: `tools/first_found_by.py`, `tests/test_first_found_by.py`, `review-cycle/SKILL.md` — complexity: M — reasoning: standard

### Guide execution wave 3 (sequential; after wave 2)
- Relation forced by: records a measurement over another card's bytes — IMPL-9's lane run, its negative control and its fold-off control measure every lane-module byte IMPL-2 to IMPL-5 rewrite
- Relation forced by: dependency — IMPL-8's `CLAUDE.md` bullet names IMPL-6's clause and IMPL-7's counter, and IMPL-9 holds the product differentials wave 2 reports, under the refs the coordinator files between the waves
- Relation forced by: file ownership — wave 2 rewrites the lane modules and `tests/test_codex_native_flow.py`, which IMPL-9 owns
- Relation forced by: dependency — IMPL-9 runs IMPL-8's `--layout-differential` and fills IMPL-8's `KNOWN_DIFFERENTIAL`, so both share Agent 8, IMPL-8 first
- **Agent 8 — Workstream H: the lane** — IMPL-8, IMPL-9 — files: `tools/concurrent_test_run.py`, `tests/test_concurrent_test_run.py`, `references/gate-depth.md`, `CLAUDE.md`, `tests/artifact_layout.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_report_preflight.py`, `tests/test_context_packet.py`, `tests/test_lifecycle_paths.py`, `tests/test_round_evidence.py`, `tests/claude_model_fixture.py`, `tests/report_authorship_fixture.py`, `tests/support.py`, `tests/test_codex_native_flow.py`, `tests/test_codex_wave.py`, `tests/test_delegated_pipeline_integrity.py`, `tests/test_global_gate_resumption.py`, `tests/test_implementation_authorship.py`, `tests/test_launch_preconditions.py`, `tests/test_measurement_corrections.py`, `tests/test_protected_runtime_record.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_runtime_execution_contract.py`, `tests/test_tier_honouring.py`, `tests/test_workflow_codex.py` — complexity: L — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | L | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 6 | 6 | L | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 2 | L | standard | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus the tests that read its files. Run a test class or method by name, and never the whole suite. Concretely:
- **After IMPL-1, in Agent 1:**
  - `OP-01`'s cell and lead L1, each in its own invocation;
  - `tests.test_artifact_layout` whole;
  - the readers of its Definition of Done by class name;
  - each lane module under the selector once, one module per process, for step 5's record;
  - `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy`.
- **After IMPL-2 to IMPL-5, each in its own agent:**
  - `OP-01`'s cell and its own lead;
  - its own lane modules whole, under the selector and in legacy, one module process at a time, and nothing else whole;
  - the fold-off control on a disposable clone (IMPL-5 also runs the v156 `CR-02` control);
  - `tests.test_artifact_layout` whole;
  - ruff over its files.
- **After IMPL-6, in Agent 6:**
  - `OP-03`'s cell and lead L6;
  - the five named classes of `tests.test_falsifiable_card_contract`;
  - the end-to-end tests that publish the seven rows, by class or test name, one module per process;
  - `python3 tools/context_budget_rerecord.py check --root .` and `python3 tools/skill_payload_budget.py`;
  - `tests.test_artifact_roots`;
  - ruff and mypy.
- **After IMPL-7, in Agent 7:**
  - `OP-03`'s cell and lead L7;
  - `tests.test_first_found_by` whole;
  - the CLI over this repository;
  - the new-module readers of its Definition of Done by class name;
  - the context check;
  - ruff and mypy.
- **After IMPL-8, in Agent 8:**
  - lead L8;
  - `tests.test_concurrent_test_run` and `tests.test_gate_depth` whole;
  - the runner readers of its Definition of Done by class name;
  - the `CLAUDE.md` and `references/gate-depth.md` context one-liners;
  - ruff and mypy.
- **After IMPL-9, in Agent 8:**
  - `OP-02`'s cell and lead L9, each a lane run;
  - the `KNOWN_DIFFERENTIAL` ref reading;
  - the negative control in a managed probe worktree;
  - the fold-off control on a disposable clone;
  - the measured lane time;
  - ruff over the files it changed.
- **Not in a worker:**
  - the whole suite;
  - `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_version_consistency`, `tests.test_project_context_contract` and `tests.test_lifecycle_gate_dispatch`, each whole;
  - `tests.test_delivery_flow_e2e*`, `tests.test_report_content_contract*` and `tests.test_review_cycle_phase_contract*`, each whole;
  - `tests.test_wave_driver*`, `tests.test_round_evidence*` and `tests.test_round_close*` whole, except the lane modules the agent's own card owns, run as its steps say;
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
- **Wave 1.** The run `c30-ldr-w1` is prepared with `--cards IMPL-1` and closed by `close-round 1 c30-ldr-w1`, under the integration owner `close-round` records.
- **Before wave 2.** The coordinator records IMPL-6's and IMPL-7's decisions and passes them through `prepare --decisions` (`## Open at planning`).
- **Wave 2.** The delegated run `c30-ldr-w2` is prepared with `--cards IMPL-2,IMPL-3,IMPL-4,IMPL-5,IMPL-6,IMPL-7` and closed by `close-round 2 c30-ldr-w2`.
  - If an integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
  - If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- **Between waves 2 and 3.** The coordinator collects IMPL-2 to IMPL-5's residual lists, files each confirmed product differential through the P1 route, commits that filing, and passes each exact ref to Agent 8 through `prepare --decisions`. An orchestrator commit between the waves is adopted at the final close.
- **Wave 3.** The delegated run `c30-ldr-w3` is prepared with `--cards IMPL-8,IMPL-9` and closed by `close-round 3 c30-ldr-w3 --final`.
- **Context.** The final close's `context` step re-records the two figures IMPL-8's sentence moves and commits them, and prints `context budget: apply OK; N files changed` with `N` at least 1. If its own provenance then moves, the integration owner runs the second pass the `CLAUDE.md` gotcha names. Anything else stops the close for the coordinator.
- **Whole-tree gate.** The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, lane included. It runs under the host gate lock on a quiet host (`## Open at planning`), with `/usr/local/opt/node@22/bin` first on `PATH`.
- **Final readings.** `close-round --final` runs the cards' readings in its clean clone:
  - IMPL-1: `OP-01`'s command and lead L1;
  - IMPL-2 to IMPL-5: `OP-01`'s command and leads L2 to L5;
  - IMPL-6: `OP-03`'s command and lead L6;
  - IMPL-7: `OP-03`'s command and lead L7;
  - IMPL-8: `OP-02`'s command, a lane run, and lead L8;
  - IMPL-9: `OP-02`'s command and lead L9, each a lane run.
- **Report kit.** Run this round's `round_close.py report-kit` from this repository at the round's final integration commit. Pass `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-ldr` and the run directories `records.noindex/c30-ldr-w1`, `records.noindex/c30-ldr-w2` and `records.noindex/c30-ldr-w3`. The report records every card's control lines, each wave-2 card's residual list, the filed refs and the lane's measured time.
- **Before the verifier.** With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`, with the `--integration-path`/`--integration-repair` pairs the final close's handover carries. The verifier re-runs the negative and fold-off controls in its own scratch clone, and may re-run the planner's `plan/` readings, read-only. Its `IV-` rows carry the `First found by:` clause.
- **Release step.** Under `G-162` and `G-175` the coordinator releases once, after every card is verified. `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the release, after `CLAUDE.md`'s readers run.
- **Closing outcome,** at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md` re-runs `OP-01` to `OP-03`'s readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-6.

## Handoff
- Source: `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md`
- Scope: `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-01`, `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-02`, `docs/audits/operator-findings-20261201-0831-layout-differential-lane.md#OP-03`
- State: `planned`
- Evidence: `uncommitted`; planned at `6540e2ecdb7fea31267b88e387f9f28c88a51c3b`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261201-0831-layout-differential-lane-impl-guide-20261201-0837.md`
