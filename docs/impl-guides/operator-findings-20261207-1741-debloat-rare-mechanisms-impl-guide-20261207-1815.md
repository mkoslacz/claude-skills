# Implementation guide — debloat: remove the not-read recovery route, append-only observation correction and active scoped outcome, keep the committed history readable, and reset the orchestration-code ceiling to what remains (OP-01..OP-05)

**Toolkit version:** 16.12.76
**Source:** `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md`
**Generated:** 2026-12-07 18:15 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261207-1750.md`
**Acceptance sweep:** none

## Subject history and triage

- **Lineage.** The source's lineage is the operator's request of 2026-12-07, drafted as `docs/specs/debloat-rare-mechanisms-20261207-1510.md` and promoted to the source report. No earlier cycle named the removal of any of the three mechanisms, so every finding counts **attempted = 0** and no convergence gate fires. The mechanisms' own build and repair cycles (observation correction's v117 `CR-02` and v165 `CR-02`, scoped outcome's v158 `I4`, the 2026-10-05 recovery-eligibility cycle) changed the mechanisms instead of removing them; they are another subject and count zero here.
- **Paperwork gate.** No prior cycle on this subject, so the run is zero.
- **Triage.** All five findings clear the `low` floor and each becomes a card. No rejection, `landed` row or recurrence `Source` ref is proposed.

## Planning base and evidence

- **Base.** `95affcb335c2f8d7f4368f59a34c80d0fa3d25e2` on `claude/debloat-rare-mechanisms-20261207`, `version.txt` `16.12.76`. It is the source's emission commit `d4156581` plus the specification's recorded decisions and the source report; no tool, test, reference or skill differs from release `1ff38a24`.
- **Environment.** Every reading ran from the repository root under `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset.
- **Source cells.** Each card copies its finding's `Read how` and `Value at emission` cells byte for byte. SHA-256 of each command followed by one newline: OP-01 `850919467a25caa378026c5a14d613f68888a1d1afa66e43f99ead49b526d82e`, OP-02 `34bab2320c37d7c1d15669982fcc3db34bcaa4d2efa475ff4ee1a30b7fbd7d9b`, OP-03 `85fe5453862dc483aa5ee6286e2c5c8141ec8e4770b88681d950dda33f7cd9f2`, OP-04 `5f142b0c6809252048219c486e4a9e48e9d6a15b29fde6112968c0d31f68fb41`, OP-05 `fc9d3fcdb3cdf1d7c53692d140c6ef6505ea68bc92cebaf88b6ee41dbb7bc451`.

### What the base reads

1. **The five source readings** each exit 0 at the base and print their value at emission unchanged: `True True` plus twelve importers, `True` plus three importers and `True`, the seven scoped pairs, `0 4419076`, and `4420000 4419076 1.0002`.
2. **The cards' own leftover readings** (their Definition of Done) print `74` (IMPL-1), `40` (IMPL-2), `31` scoped identifiers and `94` prose lines (IMPL-3). Each is a proxy over named identifiers and phrases; its negative controls are in the card.
3. **The not-read path already closes without recovery.** A probe of `EffectBranchFixture` (`tests/test_round_close_effect_branch.py`) at the base: after the seven closing outcomes, whose sixth records `not read` and emits `EFF-01`, `resume` prints phase `effect plan`, `next_action` `plan the remaining emitted effects; success is not established` and `cycle_complete` false. After `complete_effect_branch()` (EFF guide, attempt, verification, fresh `achieved` outcome) it prints phase `outcome`, an empty `effect_pending`, `stop_reason` null and `cycle_complete` true. Assumption A-01 holds at the base; IMPL-1's new test keeps it true without the module.
4. **Removal size.** The definitions the cards delete measure 157,190 B at the base: the two modules' 95,840 B, 25,434 B of phase-contract definitions, 31,954 B of `tools/round_close.py` definitions and 3,962 B of guard definitions. `4,420,000 / 1.05 = 4,209,524`, so OP-05's × 1.05 rule lowers the ceiling only if the removals exceed 209,552 B (IMPL-4's decision).
5. **Context packet.** `python3 tools/context_packet.py build --root . --commit 95affcb3…` with the five refs exits 0 and `verify` exits 0; decision `packet`, `full_read_paths` the source report. The planner read the source, the specification and every file the cards name in full.
6. **Whole-tree baseline.** The 16.12.76 release gate's run of `python3 tools/concurrent_test_run.py` at `4e3a94ad0afa1a720dcc563237f4ce81df91f4dd` holds 193 module records in `~/.local/state/plumbrule/gate-timings.jsonl` (`depth` `full`, `jobs` 18, every `returncode` 0): **6,954 tests across 193 modules, 0 failed**. The four commits after it change `CHANGELOG.md`, `CLAUDE.md`, `version.txt` and `docs/current-state-history.md` and add the specification and the source report; they are gate inputs, so the round's own integrated whole-tree run is its measurement.
7. **Context figures.** `impl-guide/SKILL.md` 47,997 B, `review-cycle/SKILL.md` 47,783 B and `outcome-review/SKILL.md` 41,292 B, against the 48,000 B target. Recorded family maxima: review 193,975 B (`redo-code-review`), delivery 240,873 B (`impl-verify`), experience 147,888 B, memory 105,788 B. `python3 tools/context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`.

## Triage notes

Decisions this guide relies on, never restated as new decisions:
- **B-05** (P1 accepted): reset the orchestration-code ceiling after the removals, in the same delivery. **B-06** (P3 accepted): one focused behavioural no-deadlock test of about 30 lines in an existing outcome test module.
- **B-07**: all three removals land in this cycle on this branch; no merge to `main`, `./install.sh`, version bump, `CHANGELOG.md` entry or push in this cycle. The operator's confirmation of the consumer's `SUCCESS` gates merge and install.
- **B-08**: no passive legacy parser. The recovery and correction readers go outright, `finding_guard.py` keeps reading committed `Mode: scoped` reports as ordinary outcome reports, and `round_close.py resume` refuses a legacy correction block or a committed scoped outcome by name.
- **B-09**: measurement repair (`measurement_repair`, `supplement`, `references/measurement-corrections.md`), verification-report `## Effect readings` reuse, `global_gate_resumption`, `parked_cards` / `decision_closures` and `evidence_only` stay untouched.
- **E-11**: `impl-guide/SKILL.md` has 3 B of target headroom and no re-derivation, so every `SKILL.md` edit in this guide removes bytes only.

Choices this guide makes:
1. **One card per finding, ordered OP-01 → OP-02 → OP-03.** All three rewrite `tools/round_close.py`, so they cannot share a wave. OP-01 goes first because `RecoveryFixture` extends `EffectBranchFixture`, which IMPL-2 reworks; OP-02 goes before OP-03 because `tools/observation_correction.py` is a fourth caller of `_replay_committed_scoped`.
2. **Card numbers follow execution.** IMPL-4 is OP-05 and IMPL-5 is OP-04. IMPL-4 derives the ceiling from bytes IMPL-1 to IMPL-3 change; IMPL-5 records the guard and the bytes over everything IMPL-1 to IMPL-4 change (Step 4 relation 1, each in a later wave).
3. **Tiers.** IMPL-3 is `high`: it rewrites the phase contract's outcome API across modules (`accept_verification`, `begin_next_outcome`, `finish_outcome`, `enter_outcome` and `declare_success` lose their scoped parameters and joins, which `tools/round_close.py`, `tools/inner_redispatch.py` and `tools/round_evidence.py` drive). IMPL-1, IMPL-2 and IMPL-5 are `standard`. IMPL-4 is `economy`: one constant, one file, an exact reading.
4. **Orphans.** Each removal card deletes what it leaves without a caller; IMPL-3, the last removal, also deletes what only the combination of the three leaves orphaned. IMPL-5 is record-only.
5. **Test count.** The integrity guardrail "test count must not drop" is read for this package as: the count drops only by tests of the removed mechanisms. The ten deleted test modules and their counts at the baseline are `tests.test_outcome_measurement_recovery` 12, `tests.test_outcome_measurement_recovery_2` 4, `tests.test_outcome_measurement_recovery_refusals` 25, `tests.test_recovery_read_memo` 5, `tests.test_round_close_outcome_recovery` 5, `tests.test_round_close_outcome_recovery_2` 3, `tests.test_round_close_outcome_recovery_3` 1 (IMPL-1), `tests.test_observation_correction` 23 (IMPL-2), `tests.test_consumer_chain_e2e_6` 1 and `tests.test_consumer_chain_e2e_10` 1 (IMPL-3): 80 tests, plus the fixture module `tests/outcome_recovery_fixture.py`. Every other test a card deletes is listed in its implementation report with the removed symbol it exercised. A test whose subject also includes surviving behaviour is retargeted onto the surviving path, never deleted.
6. **No consumer and no `docs/` history is touched.** No card or test reads or writes `/Users/botmateusz/workspaces/claude/shortcuts_cheatsheet` (`G-435`). No committed artifact under `docs/` changes.

## Open at planning

- **IMPL-4's operator answer** (its `**Decision needed:**`). The × 1.05 rule raises the ceiling unless the removals exceed 209,552 B, and the measured definitions come to 157,190 B. Mateusz answered (c), × 1.02 rounded up to the next 1,000 B (`-(-M*102//100000)*1000`), recorded as `docs/audits/operator-decisions-20261207-1842-debloat-ceiling-margin.md#G-451`. The answer reaches the writer through `wave_driver.py prepare --decisions`; IMPL-1 to IMPL-3 do not depend on it.
- **The context re-record, at the final integration.** IMPL-1 to IMPL-3 trim mandatory-path prose (`outcome-review/SKILL.md`, `review-cycle/SKILL.md`, `impl-guide/SKILL.md`, `references/review-lifecycle.md`, `references/runtime-execution.md`, `references/goal-loop.md`, `references/prototype-delivery-phase-machine.md`, `references/continuous-mode.md`), so recorded family maxima fall. No writer runs the re-record, and a `tests.test_skill_behaviour` or `tests.test_version_consistency` failure naming only recorded context figures is expected in a writer's own run. At the final integration the integration writer commits the inputs, runs `python3 tools/context_budget_rerecord.py apply --advance-provenance`, commits its outputs (`tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, `CLAUDE.md`), repeats the command, and runs `python3 tools/context_budget_rerecord.py check` before the full gate (`start-impl/SKILL.md` `### Step 4`). A family whose maximum changes hands needs `--allow-handover`.
- **Coverage floors.** A floor read below its threshold at the final integration is a gate failure for the round's repair; no floor is lowered.
- **`shellcheck` is not installed on this host** and no `.sh` file is in scope (E-14). In this guide and its Goal doc, "the published quality block" is `CLAUDE.md`'s block without its `shellcheck` line, which the final close records as not run; OP-04 lists the same gates.
- **Blocker mode** (`G-426`). Before each wave, the final close or the verifier, check whether a hotfix is in flight; while one is, start none of them.
- **No release step.** `version.txt`, `CHANGELOG.md`, the `CLAUDE.md` `- Version:` line, merge to `main`, `./install.sh` and push stay with the operator (B-07).

**Outside this guide's scope, named so their absence is not read as completion:**
- `docs/audits/operator-findings-20261005-2313-recovery-partial-source-eligibility.md#OP-01` and `#OP-02` stay open (verification open, `partial` then `blocked`). Their subject is the recovery route IMPL-1 removes; closing them needs an operator decision row, which this guide does not propose.
- Measurement repair (P2), the dropped proactive context re-record, and the Package B items of the specification.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-01` | IMPL-1 removes the module, reference, guard reader, phase transition, `round_close` replay, `launch_preconditions`/`protected_codex` hooks and prose; `wave_driver` keeps its check through `tools/lifecycle_paths.py`; `EffectBranchResumeTests` drives the ordinary EFF path | `OP-01`'s reading; IMPL-1's leftover reading; the no-deadlock test | Orchestrator integration owner |
| `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-02` | IMPL-2 removes the module, `correct-observation`, `observe --demote` and the resume projection; `_historical_outcome_snapshots` keeps its reads inside `tools/round_close.py`; resume refuses a legacy block | `OP-02`'s reading; the unchanged pre-write tests; the legacy-block test | Orchestrator integration owner |
| `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-03` | IMPL-3 removes scoped admission, finish, closing reuse, replay and `--scoped` from the phase contract, `round_close`, `inner_redispatch`, `round_evidence` and prose; resume refuses a committed scoped outcome | `OP-03`'s reading; IMPL-3's two leftover readings; the scoped-refusal test | Orchestrator integration owner |
| `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-04` | IMPL-5 records the guard and the bytes; the round's integrated gate block is the verdict | `OP-04`'s reading; `CLAUDE.md`'s published block | Orchestrator integration owner, at the final integration |
| `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-05` | IMPL-4 sets `ORCHESTRATION_CODE_CAP_BYTES`, read by `python3 tools/skill_payload_budget.py` | `OP-05`'s reading; the derivation reading | Orchestrator integration owner |

## Cards

### IMPL-1: remove the not-read recovery route — the module, its reference, the guard's recovery reader, `finish_not_read_recovery`, every hook, its prose and its dedicated tests go; `wave_driver`'s physical-path check moves to `tools/lifecycle_paths.py`; one behavioural test proves a `not read` EFF closes through the ordinary EFF replan

**Source:** `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — not-read recovery
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,954 tests across 193 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `4e3a94ad0afa1a720dcc563237f4ce81df91f4dd` on this host by the 16.12.76 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_finding_guard 35.3 s, tests.test_review_cycle_phase_contract 5.5 s, tests.test_round_close_effect_branch 120.5 s, tests.test_lifecycle_paths 3.3 s, tests.test_codex_rollout_compression 0.5 s, tests.test_source_field_census 15.8 s, tests.test_protected_runtime_record 9.1 s, tests.test_admission_parity_census 2.3 s, tests.test_lifecycle_path_census 1.5 s, tests.test_refusal_route_census 4.4 s, tests.test_concurrent_test_run 2.4 s, tests.test_artifact_layout 14.0 s, tests.test_launch_preconditions 18.6 s, tests.test_wave_driver_2 216.2 s

#### Context

The protected `not-read-recovery` route is 73,575 B of `tools/outcome_measurement_recovery.py` plus an 8,449 B reference and eight test modules, for a path no committed artifact here or in the consumer has used (E-03, E-05). Ordinary outcome rows already admit `not read`, so its EFF enters the ordinary effect queue like A, B and C (E-06), and the base probe shows that queue closing through an ordinary EFF replan (`### What the base reads` item 3). The only prohibition on a no-product-change attempt for such an EFF lives in the reference this card deletes (E-07). `tools/wave_driver.py` imports one helper from the module, `_physical`, for its launch-verify paths; that check survives in its owner.

#### Reading at guide time

`docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-01` — Read how: `python3 -c "import ast,pathlib as P,subprocess as S;m='outcome_measurement_recovery';fs=S.run(['git','ls-files','*.py'],capture_output=True,text=True).stdout.split();h=lambda n:(isinstance(n,ast.Import) and any(a.name.split('.')[-1]==m for a in n.names)) or (isinstance(n,ast.ImportFrom) and ((n.module or '').split('.')[-1]==m or any(a.name==m for a in n.names)));print(P.Path('tools/'+m+'.py').exists(),P.Path('references/outcome-measurement-recovery.md').exists(),sorted(f for f in fs if any(h(n) for n in ast.walk(ast.parse(P.Path(f).read_text())))))"` — from the toolkit root

Value at emission: `True True ['references/finding_guard.py', 'tests/outcome_recovery_fixture.py', 'tests/test_codex_rollout_compression.py', 'tests/test_lifecycle_paths.py', 'tests/test_outcome_measurement_recovery.py', 'tests/test_outcome_measurement_recovery_2.py', 'tests/test_outcome_measurement_recovery_refusals.py', 'tests/test_recovery_read_memo.py', 'tools/launch_preconditions.py', 'tools/protected_codex.py', 'tools/round_close.py', 'tools/wave_driver.py']` at `d4156581`; target: `False False []`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. Re-run at the planning base it prints the value at emission. It is an exact AST and file-existence reading; no substring decides it.

#### What to do

1. Delete `tools/outcome_measurement_recovery.py`.
2. Delete `references/outcome-measurement-recovery.md`.
3. In `references/finding_guard.py`, delete `_parse_recovery_mode` and its two calls, `_validate_recovery_artifacts` and its call, the `not_read_recovery`, `recovery_effect_refs` and `accepted_recovery_closures` fields with the analysis property and its uses in the decided sets, `## Recovery evidence` in `LIFECYCLE_HEADINGS` and in `_legacy_guide_shape`, the `## Recovery evidence ref` role row and the staged-role `not-read recovery` shape. An artifact carrying either recovery marker is then read as an ordinary artifact; none is committed here or in the consumer (E-05).
4. In `references/review-cycle-phase-contract.py`, delete `NotReadRecoveryEvidence`, `_not_read_recoveries` and `finish_not_read_recovery`. A `not read` EFF keeps travelling `EFFECT_PLAN` → `accept_effect_guide` like any EFF.
5. In `tools/round_close.py`, delete `_replay_not_read_recovery`, `_ClosingOutcomeReplay`'s committed-recovery scan and `not-read-recovery` branch, its `recoveries` list and the `outcome_recoveries` summary key.
6. Move `_physical`'s check into `tools/lifecycle_paths.py`, as a function beside `committed_modes`: one regular Git blob at exactly one physical identity at a commit, cached as now. Point both imports in `tools/wave_driver.py` at it. Its refusals keep their wording after the `outcome recovery` prefix, which names a removed route and goes: `source must be a regular Git blob`, and `source has missing or ambiguous physical identity: <path>`, which `tests.test_wave_driver_2.LaunchVerifyTests.test_launch_verify_refuses_an_uncommitted_verification_before_any_step` reads unchanged. Retarget the two `test_outcome_recovery_physical*` tests of `tests/test_lifecycle_paths.py` onto it under names without `outcome_recovery`, and update `PHYSICAL_RESOLVERS` in `tests/test_source_field_census.py` to name it.
7. In `tools/launch_preconditions.py`, delete the `outcome_measurement_recovery` branch of `assert_verifier_readiness`. In `tools/protected_codex.py`, delete the broker's `RecoveryPolicy`, the `plumbrule_recovery_authorize` request branch and the `AUTHORIZE_SCHEMA` dynamic tool.
8. Prose, removal only (E-11): in `outcome-review/SKILL.md`, the `## Boundary` sentence giving the recovery closure authority and the `### Step 4 — classify` paragraph routing an unavailable reading to the reference; in `review-cycle/SKILL.md`, the on-demand recovery row of the step table; in `references/review-lifecycle.md`, the closure clause naming the recovery and the sentence pointing at the reference; in `references/prototype-delivery-phase-machine.md`, the `finish_not_read_recovery` paragraph; in `references/continuous-mode.md`, the unavailable-effects paragraph; in `references/execution-cost-controls.md`, the `nor` clause naming `not-read-recovery`, so the parenthetical reads that `scoped` does not qualify (IMPL-3 removes the rest); in `CLAUDE.md`, the sentences on the narrow recovery route. Leave `references/measurement-corrections.md` and every `## Effect readings` passage as they are (B-09).
9. Delete the dedicated test modules: `tests/test_outcome_measurement_recovery.py`, `tests/test_outcome_measurement_recovery_2.py`, `tests/test_outcome_measurement_recovery_refusals.py`, `tests/test_recovery_read_memo.py`, `tests/outcome_recovery_fixture.py`, `tests/test_round_close_outcome_recovery.py`, `tests/test_round_close_outcome_recovery_2.py` and `tests/test_round_close_outcome_recovery_3.py`.
10. In surviving test modules, delete only what exercises the removed route:
    - `tests/test_finding_guard.py`: `NotReadRecoveryClosureTests` and the recovery role shape of the `role_shapes` fixture. Keep its one surviving assertion, retargeted without the recovery patch: an ordinary `Mode: closing` report whose achieved row names an open EFF adds no error and leaves that EFF open.
    - `tests/test_review_cycle_phase_contract.py`: `not_read_batch` and its five `test_not_read_recovery_*` tests; what they assert about an ordinary EFF batch (no success while queued, admission by an ordinary EFF guide) stays asserted somewhere, retargeted if no other test does.
    - `tests/test_codex_rollout_compression.py`: the four `outcome_measurement_recovery._read` assertions and `test_recovery_reader_refuses_symlink_sibling`.
    - The census entries naming the removed module or its functions: `tests/test_source_field_census.py`, `tests/test_protected_runtime_record.py` (the two `produce_record` sites and the comment), `tests/test_admission_parity_census.py`, `tests/test_lifecycle_path_census.py`, `tests/test_refusal_route_census.py` (`BASE_UNSWEPT`), `tests/test_concurrent_test_run.py` (`SPLIT_SHARDS`) and `tests/artifact_layout.py` (`NOT_IN_LANE`).
    - `tests/test_round_close_effect_branch.py`: `EffectBranchFixture`'s `unselected` and `foreign_excluded_rows` hooks, whose only user was the deleted `PartialSourceFixture`.
11. Add `test_a_not_read_effect_closes_through_the_ordinary_eff_replan` to `EffectBranchResumeTests` in `tests/test_round_close_effect_branch.py`, about 30 lines, over `EffectBranchFixture`: assert `importlib.util.find_spec("tools.outcome_measurement_recovery")` is `None`; `cli(guide=fixture.guide)` prints phase `effect plan`, `next_action` `plan the remaining emitted effects; success is not established`, the sixth root's `EFF-01` in `effect_pending` and `cycle_complete` false; after `complete_effect_branch()`, `cli()` prints `cycle_complete` true, an empty `effect_pending` and `stop_reason` null.
12. Delete any function, constant or fixture hook this card leaves without a caller (`git grep -n -w <name>`).

Reuse: `grep -n "def committed_modes" tools/lifecycle_paths.py` → hit, line 149, the mode reader the relocated check calls; `grep -n "def complete_effect_branch" tests/test_round_close_effect_branch.py` → hit, line 652, the EFF branch the new test drives.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/outcome_measurement_recovery.py`, `references/outcome-measurement-recovery.md`, `references/finding_guard.py`, `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tools/wave_driver.py`, `tools/lifecycle_paths.py`, `tools/launch_preconditions.py`, `tools/protected_codex.py`, `outcome-review/SKILL.md`, `review-cycle/SKILL.md`, `references/review-lifecycle.md`, `references/prototype-delivery-phase-machine.md`, `references/continuous-mode.md`, `references/execution-cost-controls.md`, `CLAUDE.md`, `tests/test_outcome_measurement_recovery.py`, `tests/test_outcome_measurement_recovery_2.py`, `tests/test_outcome_measurement_recovery_refusals.py`, `tests/test_recovery_read_memo.py`, `tests/outcome_recovery_fixture.py`, `tests/test_round_close_outcome_recovery.py`, `tests/test_round_close_outcome_recovery_2.py`, `tests/test_round_close_outcome_recovery_3.py`, `tests/test_round_close_effect_branch.py`, `tests/test_finding_guard.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_codex_rollout_compression.py`, `tests/test_lifecycle_paths.py`, `tests/test_source_field_census.py`, `tests/test_protected_runtime_record.py`, `tests/test_admission_parity_census.py`, `tests/test_lifecycle_path_census.py`, `tests/test_refusal_route_census.py`, `tests/test_concurrent_test_run.py`, `tests/artifact_layout.py`
- New files: none
- Dependencies: none
- Pinned text: `outcome recovery: source must be a regular Git blob`, `outcome recovery: source has missing or ambiguous physical identity`, `outcome recovery/source: exit`
- `OP-01`'s `Area` names every path above except `tools/lifecycle_paths.py` (the relocated check's owner) and the census, prose and fixture files the removal reaches; its entry for the test directory is the deleted modules and edited tests listed.
- Whole-tree readers this change reaches, run by name: tests.test_lightweight_contract (references cited and existing), tests.test_skill_behaviour (recorded context figures, expected red until the final re-record), tests.test_wave_driver_2.LaunchVerifyTests, tests.test_terminal_effect_branch.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;m='outcome_measurement_recovery';fs=S.run(['git','ls-files','*.py'],capture_output=True,text=True).stdout.split();h=lambda n:(isinstance(n,ast.Import) and any(a.name.split('.')[-1]==m for a in n.names)) or (isinstance(n,ast.ImportFrom) and ((n.module or '').split('.')[-1]==m or any(a.name==m for a in n.names)));print(P.Path('tools/'+m+'.py').exists(),P.Path('references/outcome-measurement-recovery.md').exists(),sorted(f for f in fs if any(h(n) for n in ast.walk(ast.parse(P.Path(f).read_text())))))"` prints exactly `False False []` at the round's result commit; the planning base prints the value at emission.
- [ ] **No route left in code or prose.** reading: `git grep -n -E -e 'outcome_measurement_recovery|outcome-measurement-recovery|not-read-recovery|NotReadRecovery|not_read_recover|plumbrule_recovery_authorize|Recovery evidence|not read. recovery' -- tools references '*/SKILL.md' CLAUDE.md | wc -l | tr -d ' '` prints `0` at the round's result commit; the planning base prints `74`. Proxy: these identifiers and phrases stand in for "a line naming the recovery route"; negative control: `CLAUDE.md`'s consumed one-measurement terminal gate and `references/prototype-delivery-phase-machine.md`'s `consumed-measurement-authorization-v1` passage, which this card keeps, are not counted.
- [ ] **Dedicated tests gone.** reading: `git ls-files tests/test_outcome_measurement_recovery.py tests/test_outcome_measurement_recovery_2.py tests/test_outcome_measurement_recovery_refusals.py tests/test_recovery_read_memo.py tests/outcome_recovery_fixture.py tests/test_round_close_outcome_recovery.py tests/test_round_close_outcome_recovery_2.py tests/test_round_close_outcome_recovery_3.py | wc -l | tr -d ' '` prints `0` at the round's result commit; the planning base prints `8`.
- [ ] **No deadlock after `not read`.** reading: `python3 -m unittest tests.test_round_close_effect_branch.EffectBranchResumeTests.test_a_not_read_effect_closes_through_the_ordinary_eff_replan 2>&1 | tail -1` prints `OK` at the round's result commit, the test asserting what What to do step 11 states.
- [ ] **The relocated check refuses as before.** reading: `python3 -m unittest tests.test_lifecycle_paths 2>&1 | tail -1; python3 -m unittest tests.test_wave_driver_2.LaunchVerifyTests.test_launch_verify_refuses_an_uncommitted_verification_before_any_step 2>&1 | tail -1` prints `OK` twice at the round's result commit, as at the planning base.
- [ ] **Surviving modules green.** judgment: tests.test_finding_guard, tests.test_review_cycle_phase_contract, tests.test_codex_rollout_compression, tests.test_source_field_census, tests.test_protected_runtime_record, tests.test_admission_parity_census, tests.test_lifecycle_path_census, tests.test_refusal_route_census, tests.test_concurrent_test_run, tests.test_artifact_layout, tests.test_launch_preconditions pass in the round's integrated whole-tree run, at its result commit; each is also the writer's targeted run, one module per process.
- [ ] **The surviving guard assertion.** judgment: `tests/test_finding_guard.py` still asserts that an ordinary `Mode: closing` achieved row leaves its EFF open, without patching a recovery validator.
- [ ] **Skill bytes.** judgment: `outcome-review/SKILL.md` and `review-cycle/SKILL.md` are each smaller than at the planning base, and no `SKILL.md` gains a byte.
- [ ] **Existing tests.** judgment: every test of surviving behaviour passes; the round's integrated whole-tree run, at its result commit, is the reading of record, and the implementation report names each deleted test with its removed symbol.
- [ ] **New tests.** judgment: the no-deadlock test and the retargeted relocation tests cover the change.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- After the closing outcomes, `resume`'s `next_action` names effect planning and no recovery command; after the fresh `achieved` EFF outcome, `cycle_complete` reads true. A fresh EFF outcome that records `not read` again keeps `EFF-01` queued and `cycle_complete` false: the loop takes another ordinary EFF replan or stops at its bound, never a dead end.
- `wave_driver.py launch-verify` with an uncommitted `--verification` refuses before any step with `source has missing or ambiguous physical identity: <path>`, exit 2.
- A committed artifact carrying `**Mode:** not-read-recovery` and `## Recovery evidence` gains no closure and raises no guard error; none exists here or in the consumer (E-05).
- `references/measurement-corrections.md`, `impl-verify/SKILL.md` and `tools/global_gate_resumption.py` are byte-unchanged at this card's commit.

#### Test scenarios
- **Unit:** the relocated check returns the physical path for an exact regular blob and refuses a symlinked blob with `source must be a regular Git blob`; replacing its regular-mode test with `True` turns the retargeted symlink test red.
- **Integration:** the new effect-branch test passes; recording the fresh EFF outcome as `not read` (`add_effect_outcome(classification="not read")`) makes its `cycle_complete` assertion fail.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-5

### IMPL-2: remove append-only observation correction — the module, `correct-observation`, `observe --demote`, the resume projection, its dispatch hooks, prose and tests go; `resume` refuses a legacy correction block by name; observe's pre-write target-retention validation and its tests stay unchanged

**Source:** `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — observation correction
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,954 tests across 193 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `4e3a94ad0afa1a720dcc563237f4ce81df91f4dd` on this host by the 16.12.76 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_round_close_effect_branch 120.5 s, tests.test_terminal_effect_branch 129.3 s, tests.test_observation_targets 9.9 s, tests.test_round_close_2 173.6 s, tests.test_refusal_route_census 4.4 s, tests.test_admission_parity_census 2.3 s, tests.test_lifecycle_path_census 1.5 s, tests.test_inner_redispatch 39.8 s, tests.test_artifact_layout 14.0 s

#### Context

`tools/observation_correction.py` (22,265 B) is reached from four `tools/round_close.py` sites: `observe`'s `--demote` hook, resume's historical snapshot reads, resume's projection and the `correct-observation` subcommand (E-08). No ledger here holds a correction block (E-09). `_historical_outcome_snapshots`, which survives, reads ledger rows and snapshots through the module's `_rows`, `_snapshot` and `_blob`; those reads stay, inside `tools/round_close.py`. `EffectBranchFixture` builds its history with an omitted-target observation, a metadata-only duplicate and a correction block, so it is rebuilt on a history the surviving code reads directly.

#### Reading at guide time

`docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-02` — Read how: `python3 -c "import ast,pathlib as P,subprocess as S;m='observation_correction';fs=S.run(['git','ls-files','*.py'],capture_output=True,text=True).stdout.split();h=lambda n:(isinstance(n,ast.Import) and any(a.name.split('.')[-1]==m for a in n.names)) or (isinstance(n,ast.ImportFrom) and ((n.module or '').split('.')[-1]==m or any(a.name==m for a in n.names)));print(P.Path('tools/'+m+'.py').exists(),sorted(f for f in fs if any(h(n) for n in ast.walk(ast.parse(P.Path(f).read_text())))),any(isinstance(n,ast.Constant) and n.value=='correct-observation' for n in ast.walk(ast.parse(P.Path('tools/round_close.py').read_text()))))"` — from the toolkit root

Value at emission: `True ['tests/test_observation_correction.py', 'tests/test_round_close_effect_branch.py', 'tools/round_close.py'] True` at `d4156581`; target: `False [] False`

The two lines above are the source cell and its value, verbatim. Re-run at the planning base it prints the value at emission; an exact AST reading.

#### What to do

1. Delete `tools/observation_correction.py`.
2. In `tools/round_close.py`, delete the `correct-observation` subparser and dispatch, `NEXT_CORRECT_OBSERVATION`, `observe`'s `demote`/`demote_reason` parameters with their `--demote`/`--demote-reason` arguments and correction derive/append, `_validate_observation_targets`' `correction` parameter, `resume_machine`'s `_prospective_correction` and the `observation_correction.project` call. Keep `_historical_outcome_snapshots`' checks (first-write row identity, byte-identical snapshot, snapshot shape and digest binding) by reading through `_blob_at` and `_register_rows`, with any helper it still needs moved into this file.
3. The committed-row branch of `target_subset_route` and the two refusal texts that name `correct-observation` lose that route: a committed row whose target subset the replay refuses ends with the plain `Next:` tail `tools/refusal_route.py` composes when no command exists, and observe's pre-write replay still refuses such a row before it is written.
4. A ledger carrying a `## Observation metadata correction` block is refused by resume with a reason naming that heading and the ledger, before any replay. Spell the heading inline in the refusal; no identifier of the removed module (`observation_correction`, `correct-observation`, `CORRECTION_HEADING`, `--demote`) survives in `tools/`.
5. In `tools/inner_redispatch.py`, delete `CORRECTION_HEADING` and its admission in `_cost_tail`: only `## Planned dispatch abandonments` may follow the cost table, so a trailing correction section refuses like any other section.
6. Prose, removal only: in `review-cycle/SKILL.md`, the correction subcommand, module and word "corrections" of the observations row of the step table; in `references/prototype-delivery-phase-machine.md`, the `### Observation metadata correction` section and the clause on authenticated observation corrections; in `references/execution-cost-controls.md`, the correction appendix in the cost-section-last sentence; in `references/package-intake.md`, the paragraph routing omitted target metadata to the correction procedure; in `references/continuous-mode.md`, the clause applying authenticated metadata corrections; in `CLAUDE.md`, the `correct-observation` sentences of the observation-admission entry.
7. Delete `tests/test_observation_correction.py`.
8. Rebuild `EffectBranchFixture` in `tests/test_round_close_effect_branch.py` without the correction: its first post-package observation records the complete target subset, and the metadata-only duplicate, `correct_observations` and the `original`/`redundant` commits go. Tests whose subject was the correction go with it; every other test keeps its assertion, re-derived over the uncorrected history (`raw_ledger_iteration` equals `ledger_iteration` once no row is suppressed). `tests/test_terminal_effect_branch.py` follows the same fixture.
9. Add `test_resume_refuses_a_legacy_observation_correction_block_by_name` to `ObservationTargetAdmissionTests` in `tests/test_observation_targets.py`: a committed ledger carrying the heading is refused by name and the ledger bytes stay unchanged. Every other test of that module keeps its bytes except `test_exact_retry_does_not_bless_a_committed_row_with_missing_targets`, whose expected refusal loses the correction route. Update `tests/test_round_close_2.py`'s committed-row refusal expectation the same way.
10. In `tests/test_inner_redispatch.py`, retarget `test_a_trailing_observation_correction_keeps_its_bytes_beside_a_new_row` onto the `## Planned dispatch abandonments` appendix, and assert that a trailing `## Observation metadata correction` section is refused with `cost section must end the execution record`.
11. Drop the removed keys: `tests/refusal_routes_round_close.py` (the `observation-correction: correct-observation --restore` key, and the `correct-observation` clause of the `replay_observations` reason), `tests/test_admission_parity_census.py` (the `correct-observation` point), `tests/test_lifecycle_path_census.py` (`tools/observation_correction.py:_blob`), `tests/artifact_layout.py` (`test_observation_correction`).
12. Delete any function, constant or fixture hook this card leaves without a caller.

Reuse: `grep -n "def _blob_at\|def _register_rows" tools/round_close.py` → hits, the readers step 2 keeps; `grep -n "ABANDONMENT_HEADING" tools/inner_redispatch.py` → hit, the appendix that stays admitted.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/observation_correction.py`, `tools/round_close.py`, `tools/inner_redispatch.py`, `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/execution-cost-controls.md`, `references/package-intake.md`, `references/continuous-mode.md`, `CLAUDE.md`, `tests/test_observation_correction.py`, `tests/test_round_close_effect_branch.py`, `tests/test_terminal_effect_branch.py`, `tests/test_observation_targets.py`, `tests/test_round_close_2.py`, `tests/refusal_routes_round_close.py`, `tests/test_admission_parity_census.py`, `tests/test_lifecycle_path_census.py`, `tests/test_inner_redispatch.py`, `tests/artifact_layout.py`
- New files: none
- Dependencies: none
- Pinned text: `corrected by correct-observation`, `observation-correction: correct-observation --restore`
- `OP-02`'s `Area` paths are all above; "any census naming it" is the four census files listed.
- Whole-tree readers this change reaches, run by name: tests.test_refusal_route_census, tests.test_skill_behaviour (recorded context figures, expected red until the final re-record).

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;m='observation_correction';fs=S.run(['git','ls-files','*.py'],capture_output=True,text=True).stdout.split();h=lambda n:(isinstance(n,ast.Import) and any(a.name.split('.')[-1]==m for a in n.names)) or (isinstance(n,ast.ImportFrom) and ((n.module or '').split('.')[-1]==m or any(a.name==m for a in n.names)));print(P.Path('tools/'+m+'.py').exists(),sorted(f for f in fs if any(h(n) for n in ast.walk(ast.parse(P.Path(f).read_text())))),any(isinstance(n,ast.Constant) and n.value=='correct-observation' for n in ast.walk(ast.parse(P.Path('tools/round_close.py').read_text()))))"` prints exactly `False [] False` at the round's result commit; the planning base prints the value at emission.
- [ ] **No correction left in code or prose.** reading: `{ git grep -n -E -e 'observation_correction|correct-observation|NEXT_CORRECT_OBSERVATION|CORRECTION_HEADING|--demote' -- tools references '*/SKILL.md' CLAUDE.md; git grep -n -i -E -e 'observation metadata correction|authenticated (observation|metadata) correction|evidence-bound correction procedure' -- references '*/SKILL.md' CLAUDE.md; } | wc -l | tr -d ' '` prints `0` at the round's result commit; the planning base prints `40`. Proxy: these identifiers and phrases stand in for "a line naming the correction mechanism"; negative control: `references/package-intake.md`'s package metadata correction and `round_close.py`'s `correct-head`, `correct-source` and `correct-supplement`, which stay, are not counted.
- [ ] **Pre-write validation tests unchanged.** reading: `python3 -c "import ast,subprocess as S,pathlib as P;f='tests/test_observation_targets.py';X='test_exact_retry_does_not_bless_a_committed_row_with_missing_targets';g=lambda s:{n.name:ast.get_source_segment(s,n) for n in ast.walk(ast.parse(s)) if isinstance(n,ast.FunctionDef) and n.name.startswith('test_') and n.name!=X};b=g(S.run(['git','show','95affcb335c2f8d7f4368f59a34c80d0fa3d25e2:'+f],capture_output=True,text=True).stdout);h=g(P.Path(f).read_text());print(len(b),all(h.get(k)==v for k,v in b.items()))"` prints `15 True` at the round's result commit, as at the planning base: the fifteen tests other than the committed-row one, among them `test_omitted_or_incomplete_subset_refuses_before_any_write` and `test_malformed_and_duplicate_target_arguments_refuse_before_any_write`, keep their bytes.
- [ ] **They pass, with the legacy-block refusal.** reading: `python3 -m unittest tests.test_observation_targets 2>&1 | tail -1` prints `OK` at the round's result commit, its run including `test_resume_refuses_a_legacy_observation_correction_block_by_name`.
- [ ] **Module and its tests gone.** reading: `git ls-files tools/observation_correction.py tests/test_observation_correction.py | wc -l | tr -d ' '` prints `0` at the round's result commit; the planning base prints `2`.
- [ ] **Surviving modules green.** judgment: tests.test_round_close_effect_branch, tests.test_terminal_effect_branch, tests.test_round_close_2, tests.test_inner_redispatch, tests.test_refusal_route_census, tests.test_admission_parity_census, tests.test_lifecycle_path_census, tests.test_artifact_layout pass in the round's integrated whole-tree run, at its result commit; each is also the writer's targeted run, one module per process.
- [ ] **Skill bytes.** judgment: `review-cycle/SKILL.md` is smaller than at IMPL-1's result, and no `SKILL.md` gains a byte.
- [ ] **Existing tests.** judgment: every test of surviving behaviour passes; the round's integrated whole-tree run is the reading of record, and the implementation report names each deleted test with its removed symbol.
- [ ] **New tests.** judgment: the legacy-block test and the retargeted appendix test cover the change.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- An omitted or incomplete target subset is refused by `observe` before any byte of the ledger or snapshot is written, exactly as at the planning base.
- A committed row omitting a still-open target is refused by resume with `ledger target subset must retain every still-open target ref` and a `Next:` tail that names no removed subcommand.
- A ledger whose cost table is followed by `## Observation metadata correction` is refused by `tools/inner_redispatch.py` with `cost section must end the execution record`; one followed only by `## Planned dispatch abandonments` is admitted.
- `round_close.py observe --demote …` exits with argparse's unrecognized-argument error, and `round_close.py correct-observation` with an invalid-choice error.

#### Test scenarios
- **Unit:** the legacy-block test fails if resume replays the ledger instead of refusing, or if the refusal omits the heading.
- **Integration:** the rebuilt effect branch reaches `cycle_complete` true with no correction block in its ledger; reinserting the metadata-only duplicate observation turns its stall or iteration assertion red.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-3, IMPL-4, IMPL-5

### IMPL-3: remove active scoped outcome — scoped admission, finish, closing reuse of scoped achievements, the not-checked unchanged-scope admission, replay, `--scoped` and the prose routing to them go; `resume` refuses a committed scoped outcome by name; the ordinary closing outcome handles every root and effect branch in one pass, and `## Effect readings` reuse stays

**Source:** `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-03`
**Severity/Priority:** medium
**Workstream:** C — scoped outcome
**Wave:** 3
**Reasoning tier:** high
**Gate reader:** `tests/test_goal_loop_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,954 tests across 193 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `4e3a94ad0afa1a720dcc563237f4ce81df91f4dd` on this host by the 16.12.76 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_review_cycle_phase_contract 5.5 s, tests.test_round_close_outcome_resume 71.0 s, tests.test_resume_closures 72.1 s, tests.test_launch_outcome_routes 24.0 s, tests.test_round_close_2 173.6 s, tests.test_inner_redispatch 39.8 s, tests.test_delivery_flow_e2e 242.0 s, tests.test_consumer_chain_e2e 196.3 s, tests.test_goal_loop_contract 1.0 s, tests.test_measurement_corrections 9.2 s, tests.test_global_gate_resumption 40.3 s

#### Context

Active scoped outcome is a second outcome admission with its own dispatch, concurrency, closing-reuse and replay rules (E-10). In the phase contract it is `ScopedOutcomeAdmission`, `ScopedOutcomeEvidence`, `ScopedScopeChange`, `ScopedAchievement`, `ClosingOutcomeScope`, `UnchangedScopeEvidence` (the `not checked` half of scoped eligibility), the machine's scoped admissions, results, unchanged scope and closing scope, `begin_scoped_outcome`, `finish_scoped_outcome` and the joins in `enter_outcome` and `declare_success`. In `tools/round_close.py` it is `_replay_scoped_outcome`, `_committed_scoped_outcomes`, `scoped_scope_changes`, `_populate_auto_scoped_accounting`, `_unchanged_scope_evidence`, `_changed_declared_scope`, the `## Reused scoped achievements` reader and the `replay_committed_scoped`/`scoped_only` plumbing. Verification-report `## Effect readings` reuse at closing is a different mechanism, read by the report reader, and stays (B-09). This repository holds two committed `Mode: scoped` reports, which the guard reads as ordinary outcome reports (E-10).

#### Reading at guide time

`docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-03` — Read how: `python3 -c "import ast,pathlib as P,subprocess as S;N={'begin_scoped_outcome','finish_scoped_outcome','_replay_scoped_outcome','_committed_scoped_outcomes','scoped_scope_changes','_populate_auto_scoped_accounting'};fs=S.run(['git','ls-files','tools/*.py','references/*.py'],capture_output=True,text=True).stdout.split();print(sorted((f,n.name if hasattr(n,'name') else n.value) for f in fs for n in ast.walk(ast.parse(P.Path(f).read_text())) if (isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name in N) or (isinstance(n,ast.Constant) and n.value=='--scoped')))"` — from the toolkit root

Value at emission: `[('references/review-cycle-phase-contract.py', 'begin_scoped_outcome'), ('references/review-cycle-phase-contract.py', 'finish_scoped_outcome'), ('tools/inner_redispatch.py', '--scoped'), ('tools/round_close.py', '_committed_scoped_outcomes'), ('tools/round_close.py', '_populate_auto_scoped_accounting'), ('tools/round_close.py', '_replay_scoped_outcome'), ('tools/round_close.py', 'scoped_scope_changes')]` at `d4156581`; target: `[]`

The two lines above are the source cell and its value, verbatim. Re-run at the planning base it prints the value at emission; an exact AST reading. It names six definitions; the card's own machinery reading below covers the rest of the set.

#### What to do

1. In `references/review-cycle-phase-contract.py`, delete the scoped types named in Context with their normalisers, the machine's `_scoped_admissions`, `_scoped_results`, `_unchanged_scope` and `_current_closing_scope`, `begin_scoped_outcome`, `finish_scoped_outcome`, `pending_scoped_outcomes`, `scoped_outcomes`, `current_closing_scope`, `unchanged_scope_cards` and `_closing_scope`, the `unchanged_scope` parameter of `accept_verification`, the `scope_changes` parameter of `begin_next_outcome`, the closing-scope `measured_refs` check of `finish_outcome`, and the scoped joins of `enter_outcome` and `declare_success`. Closing then measures every root's findings fresh, or carries a verification's `## Effect readings` row as the report reader admits it.
2. In `tools/round_close.py`, delete the definitions named in Context, the `## Reused scoped achievements` reader of the closing replay, `replay_committed_scoped`, `_replay_committed_scoped`, `auto_scoped`, `scoped_emitted`, `scoped_only`, `last_verified` and the closing-scope branches of the outcome replay. An outcome report whose `Mode` is `scoped` (named by `--outcome` or reached by the replay) is refused by resume with a reason naming that report and its scoped mode, ahead of the head and order checks, so the refusal never degrades into a generic order refusal.
3. In `tools/inner_redispatch.py`, delete the `--scoped` outcome form and the `_replay_committed_scoped=True` argument, and reword the outcome-form refusal to name only the closing form. In `tools/round_evidence.py`, delete the `_replay_committed_scoped=True` argument.
4. Prose, removal only (E-11): in `outcome-review/SKILL.md`, `## Scoped admission` and the scoped half of `## Procedure` Step 1 items 4 and 5, the scoped bullet of the not-measured list, the scoped values of the report template's `Mode`, `Verification report` and `Closing report` fields with its `Scoped findings` and `Scoped card evidence` fields, `## Reused scoped achievements (closing only)`, the scoped clauses of the settled-reading paragraph and of "One source report per run". Keep the `## Effect readings` reuse paragraph's rule and drop only its "the same way". In `review-cycle/SKILL.md`, the scoped step and sentence of the `full` chain, `### Scoped outcome beside repair`, the step-table row `4a`, the scoped half of `outcome_sessions` and the scoped carry of the phase snapshot. In `impl-guide/SKILL.md`, the "optional scoped outcome" clause of `## NEXT STEP`. In `references/goal-loop.md`, the scoped sentences of the goal-doc template's loop steps 1, 4 and 5, and the condition template's two scoped clauses — from `Scoped outcome wyłącznie opt-in` through `bez effect branch.`, and from `Dołącz scoped runs;` through `resztę przenieś z dowodem.` — keeping `Closing outcome dopiero po clean cumulative verify` and `Zapisz pass/fail {BC-1..BC-n}; nie osłabiaj testów.`, which `tests/test_goal_loop_contract.py` reads. In `references/review-cycle-scheduling.md`, scoped candidates, `begin_scoped_outcome`, the scoped-achievement clause, the pinned scoped exemption and its paragraph. In `references/prototype-delivery-phase-machine.md`, the additive scoped sentence, `## Scoped outcome admission`, the scoped sentence of `## Outcome queue` and "no pending scoped measurement". In `references/prototype-implementation-package.md`, the scoped clauses; in `references/review-lifecycle.md`, the scoped EFF sentence; in `references/runtime-execution.md`, "repair elsewhere preserves scoped admission" and "including scoped repair overlap"; in `references/continuous-mode.md`, the scoped entry and reuse sentences; in `references/execution-cost-controls.md`, the rest of the parenthetical; in `CLAUDE.md`, the scoped sentences of the combined-delivery paragraph, keeping its `## Effect readings` reuse rule.
5. Delete `tests/test_consumer_chain_e2e_6.py` and `tests/test_consumer_chain_e2e_10.py`, the two `scoped-outcome` cells of `CHAIN_MATRIX`, and the shape in `ChainCensusTests`' expected pairs in `tests/test_consumer_chain_e2e.py`; drop the two modules from `SPLIT_SHARDS` in `tests/test_concurrent_test_run.py`, the scoped writer branch of `DeliveryFlowFixture` in `tests/test_delivery_flow_e2e.py`, and `_replay_scoped_outcome` and `scoped_scope_changes` from `BASE_UNSWEPT` in `tests/test_refusal_route_census.py`.
6. In surviving test modules, delete only what exercises the removed admission: `ScopedCarriedAdmissionReadingTests`, `ScopedOutcomeTests`, `scoped_carried_admission_reading` and `test_direct_iv_replan_keeps_a_scoped_effect_queued_and_open` in `tests/test_review_cycle_phase_contract.py`; `ScopedOutcomeLayoutTests`, `ScopedOutcomeReplayTests` and `OutcomeResumeFixture`'s scoped option in `tests/test_round_close_outcome_resume.py`; `UnchangedScopeContractTests`, `UnchangedScopePredicateTests` and `ScopedNotCheckedResumeTests` in `tests/test_resume_closures.py`; `ScopedOutcomeDeclaredScopeTests` in `tests/test_round_close_2.py`; `test_scoped_outcome_command_is_not_a_hunt_and_validates_its_refs` in `tests/test_inner_redispatch.py`; and the scoped assertion of `test_impl_guide_goal_summary_keeps_outcome_after_cumulative_clean` in `tests/test_goal_loop_contract.py`, whose cumulative-clean ordering assertions stay. Retarget onto a closing outcome every other test that only used a scoped report as its fixture: the four scoped-fixture tests of `tests/test_launch_outcome_routes.py` and any test of `tests/test_round_close_outcome_resume.py` or `tests/test_resume_closures.py` whose subject survives. Keep the `scoped` case of `tests/test_inner_redispatch.py`'s EFF-feedback refusal table: a committed scoped report is still no lawful EFF feedback.
7. Add `test_resume_refuses_a_committed_scoped_outcome_by_name` to `OutcomeResumeTests` in `tests/test_round_close_outcome_resume.py`: a committed report whose `Mode` is `scoped`, passed to `resume` by `--outcome`, is refused with a message naming the report and `scoped`.
8. Delete any function, constant or fixture hook the three removals leave without a caller, in this card's files or the files of IMPL-1 and IMPL-2 this card owns, and name each in the implementation report.

Reuse: `grep -n "def select_repair_cards" references/review-cycle-phase-contract.py` → hit, the re-measurement rule repair keeps; `grep -n "class ClosingReadingReuseBindingTests" tests/test_report_content_contract.py` → hit, the `## Effect readings` reuse reader, unchanged.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tools/inner_redispatch.py`, `tools/round_evidence.py`, `review-cycle/SKILL.md`, `outcome-review/SKILL.md`, `impl-guide/SKILL.md`, `references/goal-loop.md`, `references/review-cycle-scheduling.md`, `references/prototype-delivery-phase-machine.md`, `references/prototype-implementation-package.md`, `references/review-lifecycle.md`, `references/runtime-execution.md`, `references/continuous-mode.md`, `references/execution-cost-controls.md`, `CLAUDE.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_resume_closures.py`, `tests/test_launch_outcome_routes.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_round_close_2.py`, `tests/test_inner_redispatch.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_6.py`, `tests/test_consumer_chain_e2e_10.py`, `tests/test_concurrent_test_run.py`, `tests/test_refusal_route_census.py`, `tests/test_goal_loop_contract.py`, `tests/test_round_close_effect_branch.py`, `tests/test_terminal_effect_branch.py`
- New files: none
- Dependencies: none
- Pinned text: `protected outcome invocation is neither the closing form nor the scoped form`
- `OP-03`'s `Area` paths are all above. The two effect-branch modules are owned only so the outcome API change can be absorbed there; they change only if the removal changes what they read.
- Whole-tree readers this change reaches, run by name: tests.test_report_content_contract (the `## Effect readings` reuse reader), tests.test_review_cycle_change_brief_contract (the scheduling reference), tests.test_runtime_execution_contract, tests.test_skill_behaviour (recorded context figures, expected red until the final re-record).

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;N={'begin_scoped_outcome','finish_scoped_outcome','_replay_scoped_outcome','_committed_scoped_outcomes','scoped_scope_changes','_populate_auto_scoped_accounting'};fs=S.run(['git','ls-files','tools/*.py','references/*.py'],capture_output=True,text=True).stdout.split();print(sorted((f,n.name if hasattr(n,'name') else n.value) for f in fs for n in ast.walk(ast.parse(P.Path(f).read_text())) if (isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name in N) or (isinstance(n,ast.Constant) and n.value=='--scoped')))"` prints exactly `[]` at the round's result commit; the planning base prints the value at emission.
- [ ] **No scoped machinery identifier left.** reading: `python3 -c "import ast,subprocess as S,pathlib as P;N={'ScopedOutcomeAdmission','ScopedOutcomeEvidence','ScopedScopeChange','ScopedAchievement','ClosingOutcomeScope','UnchangedScopeEvidence','begin_scoped_outcome','finish_scoped_outcome','pending_scoped_outcomes','scoped_outcomes','current_closing_scope','unchanged_scope_cards','unchanged_scope','scope_changes','replay_committed_scoped','_replay_committed_scoped','_unchanged_scope_evidence','_changed_declared_scope','_closing_scope'};fs=S.run(['git','ls-files','tools/*.py','references/*.py'],capture_output=True,text=True).stdout.split();R=sorted({(f,x) for f in fs for n in ast.walk(ast.parse(P.Path(f).read_text())) for x in [getattr(n,'name',None) or getattr(n,'id',None) or getattr(n,'attr',None) or getattr(n,'arg',None)] if x in N});print(len(R),R)"` prints exactly `0 []` at the round's result commit; the planning base prints `31` and the pairs. An exact AST reading over definitions, names, attributes, arguments and keywords.
- [ ] **No scoped prose left.** reading: `git grep -n -i -E -e '(^|[^-[:alnum:]_])scoped (outcome|admission|entry|report|run|finding|achiev|measure|mode|EFF|card evidence|form|evidence|history|results|candidate|repair|non-achievement|and closing|./outcome-review|.achieved.)' -e '--scoped|pinned-scoped|additive scoped|pending scoped|scoped admissions|unchanged.scope|begin_scoped|finish_scoped|scope_changes' -e '.scoped. (and|nor|does)|says .scoped.|for scoped;|none — scoped|[|] scoped[}]' -e '(the|exact|intact.) scoped$' -- '*/SKILL.md' 'references/*.md' CLAUDE.md | wc -l | tr -d ' '` prints `0` at the round's result commit; the planning base prints `94`. Proxy: these phrases stand in for "a line routing to scoped outcome"; negative control: `references/continuous-mode.md`'s "one guide-scoped card", `impl-guide/SKILL.md`'s "emit every scoped" and `toolkit-repair/SKILL.md`'s "scoped `/pragmatic-review`", which stay, are not counted.
- [ ] **Chain cells gone.** reading: `git ls-files tests/test_consumer_chain_e2e_6.py tests/test_consumer_chain_e2e_10.py | wc -l | tr -d ' '` prints `0` at the round's result commit; the planning base prints `2`.
- [ ] **A committed scoped outcome is refused by name.** reading: `python3 -m unittest tests.test_round_close_outcome_resume.OutcomeResumeTests.test_resume_refuses_a_committed_scoped_outcome_by_name 2>&1 | tail -1` prints `OK` at the round's result commit.
- [ ] **`## Effect readings` reuse kept.** reading: `grep -c -F 'reused: <verification report> at <commit>' outcome-review/SKILL.md; python3 -m unittest tests.test_report_content_contract.ClosingReadingReuseBindingTests 2>&1 | tail -1` prints `1` and a line beginning `OK` at the round's result commit, as at the planning base (`1`, `OK (skipped=1)`).
- [ ] **Retained mechanisms untouched.** reading: `git diff --name-only 95affcb335c2f8d7f4368f59a34c80d0fa3d25e2 HEAD -- references/measurement-corrections.md impl-verify/SKILL.md tools/global_gate_resumption.py | wc -l | tr -d ' '` prints `0` at the round's result commit, as at the planning base.
- [ ] **Surviving modules green.** judgment: tests.test_review_cycle_phase_contract, tests.test_round_close_outcome_resume, tests.test_resume_closures, tests.test_launch_outcome_routes, tests.test_inner_redispatch, tests.test_goal_loop_contract, tests.test_measurement_corrections, tests.test_global_gate_resumption, tests.test_consumer_chain_e2e.ChainCensusTests, tests.test_refusal_route_census, tests.test_concurrent_test_run pass in the round's integrated whole-tree run, at its result commit; each is also the writer's targeted run, one module per process.
- [ ] **One-pass closing.** judgment: an ordinary cumulative-clean closing `/outcome-review` accounts for every root and drains every effect branch with no scoped replay or ordering refusal reachable; `tests.test_round_close_outcome_resume`, `tests.test_round_close_effect_branch` and `tests.test_delivery_flow_e2e` pass in the round's whole-tree run.
- [ ] **Skill bytes.** judgment: `outcome-review/SKILL.md`, `review-cycle/SKILL.md` and `impl-guide/SKILL.md` are each smaller than at IMPL-2's result, and no `SKILL.md` gains a byte.
- [ ] **Orphans.** judgment: the implementation report names every definition step 8 deleted, and no definition the three removals left without a caller survives in `tools/*.py` or `references/*.py`.
- [ ] **Existing tests.** judgment: every test of surviving behaviour passes; the round's integrated whole-tree run is the reading of record, and the implementation report names each deleted test with its removed symbol.
- [ ] **New tests.** judgment: the scoped-refusal test and the retargeted closing-fixture tests cover the change.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- `/outcome-review {source} {current verification} --scoped …` is refused by `tools/inner_redispatch.py` as an outcome invocation that is not the closing form.
- `python3 references/finding_guard.py check --root . --base HEAD` still exits 0 with this repository's two committed `Mode: scoped` reports unchanged: the guard reads them as ordinary outcome reports.
- A closing report carrying a verification's `reused: <report> at <commit>` row is still admitted, and one reused after a covering scope change is still refused by the report reader.
- A repair attempt's card selection still re-measures a card whose declared scope changed (`select_repair_cards`), unchanged by the closing-reuse removal.

#### Test scenarios
- **Unit:** the scoped-refusal test fails if resume replays the scoped report or refuses it with the generic order message.
- **Integration:** an EFF branch closes with one fresh closing outcome per root and per branch, and `resume` reports `cycle_complete` true; reintroducing a `begin_scoped_outcome` admission call raises `AttributeError`.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-4, IMPL-5

### IMPL-4: reset the orchestration-code ceiling to the post-removal measurement under the rule the operator's answer selects — `ORCHESTRATION_CODE_CAP_BYTES` in `tools/skill_payload_budget.py`, derived after IMPL-1 to IMPL-3 have landed

**Source:** `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-05`
**Severity/Priority:** low
**Workstream:** D — the orchestration ceiling
**Wave:** 4
**Reasoning tier:** economy
**Decision needed:** OP-05 asks to lower `ORCHESTRATION_CODE_CAP_BYTES` from 4,420,000 B to the post-removal measurement × 1.05, rounded up to the next 1,000 B, but × 1.05 lowers it only if IMPL-1 to IMPL-3 remove more than 209,552 B of `tools/*.py` and `references/*.py`, and the definitions they delete measure 157,190 B at the planning base, so the rule is expected to give about 4,440,000–4,476,000 B, a raise that leaves every reclaimed byte available for regrowth. Which rule does IMPL-4 apply: (a) the formula as written, even when it raises the ceiling, which meets OP-05's recorded target (ratio 1.05–1.06); (b) the formula only when it lowers the ceiling, otherwise keep 4,420,000 B, which misses that target unless a decision row amends it; or (c) a smaller margin that always lowers it, naming the factor or byte margin, which likewise amends that target?
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,954 tests across 193 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `4e3a94ad0afa1a720dcc563237f4ce81df91f4dd` on this host by the 16.12.76 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_skill_payload_budget 0.3 s

#### Context

The ceiling sits 924 B above measured code (E-11); once the removals land, the reclaimed bytes would be available for regrowth unless it is reset in the same delivery (B-05). `tests/test_skill_payload_budget.py` pins no literal: it reads live bytes at or under the ceiling and a breach at the ceiling minus one, so it changes no byte here.

#### Reading at guide time

`docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-05` — Read how: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tools import skill_payload_budget as b;x=b.measure_orchestration_code(P.Path('.').resolve());print(b.ORCHESTRATION_CODE_CAP_BYTES,x,round(b.ORCHESTRATION_CODE_CAP_BYTES/x,4))"` — from the toolkit root

Value at emission: `4420000 4419076 1.0002` at `d4156581`; target: a ceiling equal to the measured bytes times 1.05 rounded up to the next 1,000 B, ratio between 1.05 and 1.06

The two lines above are the source cell and its value, verbatim; it reads `ORCHESTRATION_CODE_CAP_BYTES` and `measure_orchestration_code` of `tools/skill_payload_budget.py`. Re-run at the planning base it prints the value at emission.

#### What to do

1. Measure orchestration bytes at this card's base, after IMPL-1 to IMPL-3 are integrated, with `measure_orchestration_code` over a clean checkout.
2. Change `ORCHESTRATION_CODE_CAP_BYTES` in `tools/skill_payload_budget.py` to the value of the rule the operator's answer selects, computed in integers (rule (a): `-(-M*105//100000)*1000`). Its comment states the rule and cites `OP-05`, not a byte figure, so the measurement does not move with the comment.
3. Re-measure after the edit; if the value moved, re-derive once more. Change nothing else.

Reuse: `grep -n "def measure_orchestration_code" tools/skill_payload_budget.py` → hit, line 211.

#### Scope
- Files: `tools/skill_payload_budget.py`
- New files: none
- Dependencies: none
- `OP-05`'s `Area` names this file and "the test that pins it"; that test pins no literal, so it changes no byte.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tools import skill_payload_budget as b;x=b.measure_orchestration_code(P.Path('.').resolve());print(b.ORCHESTRATION_CODE_CAP_BYTES,x,round(b.ORCHESTRATION_CODE_CAP_BYTES/x,4))"` prints the ceiling, the measured bytes and their ratio at the round's result commit; under answer (a) the ratio lies between 1.05 and 1.06. The planning base prints `4420000 4419076 1.0002`.
- [ ] **The rule holds exactly.** reading: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tools import skill_payload_budget as b;x=b.measure_orchestration_code(P.Path('.').resolve());print(b.ORCHESTRATION_CODE_CAP_BYTES,x,-(-x*105//100000)*1000)"` prints three integers at the round's result commit; the first equals the third under answer (a), the smaller of 4420000 and the third under answer (b), and the answered rule's value under answer (c). The planning base prints `4420000 4419076 4641000`.
- [ ] **The budget gate passes.** reading: `python3 tools/skill_payload_budget.py >/dev/null 2>&1; echo $?; python3 -m unittest tests.test_skill_payload_budget 2>&1 | tail -1` prints `0` and `OK` at the round's result commit, as at the planning base.
- [ ] **Existing tests.** judgment: the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **New tests.** judgment: none owed; the existing test reads the constant live.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A final-integration change to `tools/*.py` or `references/*.py` bytes after this card re-derives the ceiling before the final commit; the integration owner owns it under its declared integration paths.
- With the ceiling at the rule's value, one byte more than the ceiling makes `python3 tools/skill_payload_budget.py` exit 1 with `orchestration cap breach:`.

#### Test scenarios
- **Unit:** not testable beyond the existing test, and why: `test_orchestration_code_cap_measures_and_enforces_zero_net_growth` already fails when live bytes exceed the constant and when the constant drops below them.
- **Integration:** the second reading's equality is the integration check; a constant off by 1,000 B breaks it.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3
- Blocks: IMPL-5

### IMPL-5: record-only reading of OP-04 — the guard exits 0 over the unchanged committed corpus with no passive legacy parser, and orchestration code is at most 4,323,236 B, after IMPL-1 to IMPL-4

**Source:** `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-04`
**Severity/Priority:** medium
**Workstream:** E — the corpus and the gate
**Wave:** 5
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,954 tests across 193 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `4e3a94ad0afa1a720dcc563237f4ce81df91f4dd` on this host by the 16.12.76 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement.

#### Context

**Record-only.** OP-04 asks for no change of its own: after OP-01 to OP-03 the guard still exits 0 over the unchanged historical corpus, with no passive legacy parser and no live recovery, correction or scoped entrypoint (B-08), every published gate passes, and orchestration code falls by at least the two modules' 95,840 B. The guard's own edits are IMPL-1's; this card measures their combined result after IMPL-4, the last card that changes bytes.

#### Reading at guide time

`docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-04` — Read how: `python3 -c "import sys,subprocess as S,pathlib as P;sys.path.insert(0,'.');from tools.skill_payload_budget import measure_orchestration_code as m;r=S.run([sys.executable,'references/finding_guard.py','check','--root','.','--base','HEAD'],capture_output=True);print(r.returncode,m(P.Path('.').resolve()))"` — from the toolkit root

Value at emission: `0 4419076` at `d4156581`; target: `0` and at most `4323236` (4,419,076 B minus the two removed modules' 95,840 B)

The two lines above are the source cell and its value, verbatim. Re-run at the planning base it prints the value at emission.

#### What to do

1. Change no file. This card owns no path.
2. Run the source command and every `reading:` of the Definition of Done below from the repository root at the agent's base, record their printed lines with the base commit, and report the card as `IMPL-5: OK — measure-only`. A reading off target leaves the card `blocked`, naming the reading and its value.

#### Scope
- Files: none
- New files: none
- Dependencies: none
- `OP-04`'s `Area` path, `references/finding_guard.py`, is IMPL-1's to change.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import sys,subprocess as S,pathlib as P;sys.path.insert(0,'.');from tools.skill_payload_budget import measure_orchestration_code as m;r=S.run([sys.executable,'references/finding_guard.py','check','--root','.','--base','HEAD'],capture_output=True);print(r.returncode,m(P.Path('.').resolve()))"` prints `0` and a byte count of at most `4323236` at the round's result commit; the planning base prints `0 4419076`.
- [ ] **No committed artifact rewritten.** reading: `git diff --diff-filter=MD --name-only 95affcb335c2f8d7f4368f59a34c80d0fa3d25e2 HEAD -- docs/audits docs/impl-guides | wc -l | tr -d ' '` prints `0` at the round's result commit, as at the planning base.
- [ ] **No live correction entrypoint.** reading: `python3 tools/round_close.py --help 2>&1 | grep -c -E 'correct-observation' ; python3 tools/round_close.py observe --help 2>&1 | grep -c -E -e '--demote'` prints `0` twice at the round's result commit; the planning base prints `3` and `4` (the subcommand in the usage, choice list and help, and the two options in the usage and help). The recovery and scoped entrypoints are measured by `OP-01`'s and `OP-03`'s readings.
- [ ] **No byte.** judgment: the card's Commit cell reads `none — record-only`.
- [ ] **Existing tests.** judgment: the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **New tests.** judgment: none owed; the card changes no byte.
- [ ] **Local gate block.** judgment: the gates OP-04 names — the whole-tree tests, the five coverage floors, the guard, `python3 tools/skill_payload_budget.py`, `python3 tools/context_budget_rerecord.py check`, `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` — exit 0 at the round's result commit, run once by the integration owner.

#### Edge cases
- The guard reads this repository's two committed `Mode: scoped` reports as ordinary outcome reports, so `check` exits 0 without a scoped reader.
- A rewritten or deleted committed artifact under `docs/audits` or `docs/impl-guides` makes the second reading print a positive count.

#### Test scenarios
- **Unit:** not testable, and why: the card changes no byte; the readings are the measurement.
- **Integration:** at the result commit the source command prints `0` and a byte count at most `4323236`.

#### Dependencies
- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, and a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Every wave holds one agent, so no wave mixes tiers.

### Guide execution wave 1 (sequential)
- **Agent 1 — Workstream A: not-read recovery** — IMPL-1 — files: `tools/outcome_measurement_recovery.py`, `references/outcome-measurement-recovery.md`, `references/finding_guard.py`, `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tools/wave_driver.py`, `tools/lifecycle_paths.py`, `tools/launch_preconditions.py`, `tools/protected_codex.py`, `outcome-review/SKILL.md`, `review-cycle/SKILL.md`, `references/review-lifecycle.md`, `references/prototype-delivery-phase-machine.md`, `references/continuous-mode.md`, `references/execution-cost-controls.md`, `CLAUDE.md`, `tests/test_outcome_measurement_recovery.py`, `tests/test_outcome_measurement_recovery_2.py`, `tests/test_outcome_measurement_recovery_refusals.py`, `tests/test_recovery_read_memo.py`, `tests/outcome_recovery_fixture.py`, `tests/test_round_close_outcome_recovery.py`, `tests/test_round_close_outcome_recovery_2.py`, `tests/test_round_close_outcome_recovery_3.py`, `tests/test_round_close_effect_branch.py`, `tests/test_finding_guard.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_codex_rollout_compression.py`, `tests/test_lifecycle_paths.py`, `tests/test_source_field_census.py`, `tests/test_protected_runtime_record.py`, `tests/test_admission_parity_census.py`, `tests/test_lifecycle_path_census.py`, `tests/test_refusal_route_census.py`, `tests/test_concurrent_test_run.py`, `tests/artifact_layout.py` — complexity: L — reasoning: standard

### Guide execution wave 2 (sequential; after wave 1)
- Relation forced by: file ownership — IMPL-1 rewrites `tools/round_close.py`, `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/execution-cost-controls.md`, `references/continuous-mode.md`, `CLAUDE.md`, `tests/test_round_close_effect_branch.py`, `tests/test_admission_parity_census.py`, `tests/test_lifecycle_path_census.py` and `tests/artifact_layout.py`, which wave 2 rewrites; dependency — IMPL-2 rebuilds `EffectBranchFixture`, which IMPL-1's deleted `RecoveryFixture` extends
- **Agent 2 — Workstream B: observation correction** — IMPL-2 — files: `tools/observation_correction.py`, `tools/round_close.py`, `tools/inner_redispatch.py`, `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/execution-cost-controls.md`, `references/package-intake.md`, `references/continuous-mode.md`, `CLAUDE.md`, `tests/test_observation_correction.py`, `tests/test_round_close_effect_branch.py`, `tests/test_terminal_effect_branch.py`, `tests/test_observation_targets.py`, `tests/test_round_close_2.py`, `tests/refusal_routes_round_close.py`, `tests/test_admission_parity_census.py`, `tests/test_lifecycle_path_census.py`, `tests/test_inner_redispatch.py`, `tests/artifact_layout.py` — complexity: M — reasoning: standard

### Guide execution wave 3 (sequential; after wave 2)
- Relation forced by: file ownership — IMPL-1 and IMPL-2 rewrite `tools/round_close.py`, `references/review-cycle-phase-contract.py` (IMPL-1), `tools/inner_redispatch.py` (IMPL-2), the shared prose and `tests/test_review_cycle_phase_contract.py`, `tests/test_round_close_2.py`, `tests/test_inner_redispatch.py`, `tests/test_refusal_route_census.py`, `tests/test_concurrent_test_run.py`, `tests/test_round_close_effect_branch.py` and `tests/test_terminal_effect_branch.py`, which wave 3 rewrites; dependency — IMPL-2 deletes `tools/observation_correction.py`, a caller of `_replay_committed_scoped`
- **Agent 3 — Workstream C: scoped outcome** — IMPL-3 — files: `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `tools/inner_redispatch.py`, `tools/round_evidence.py`, `review-cycle/SKILL.md`, `outcome-review/SKILL.md`, `impl-guide/SKILL.md`, `references/goal-loop.md`, `references/review-cycle-scheduling.md`, `references/prototype-delivery-phase-machine.md`, `references/prototype-implementation-package.md`, `references/review-lifecycle.md`, `references/runtime-execution.md`, `references/continuous-mode.md`, `references/execution-cost-controls.md`, `CLAUDE.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_round_close_outcome_resume.py`, `tests/test_resume_closures.py`, `tests/test_launch_outcome_routes.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_round_close_2.py`, `tests/test_inner_redispatch.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_consumer_chain_e2e_6.py`, `tests/test_consumer_chain_e2e_10.py`, `tests/test_concurrent_test_run.py`, `tests/test_refusal_route_census.py`, `tests/test_goal_loop_contract.py`, `tests/test_round_close_effect_branch.py`, `tests/test_terminal_effect_branch.py` — complexity: XL — reasoning: high

### Guide execution wave 4 (sequential; after wave 3)
- Relation forced by: records a measurement over another card's bytes — IMPL-4 derives the ceiling from the `tools/*.py` and `references/*.py` bytes IMPL-1 to IMPL-3 change
- **Agent 4 — Workstream D: the orchestration ceiling** — IMPL-4 — files: `tools/skill_payload_budget.py` — complexity: S — reasoning: economy

### Guide execution wave 5 (sequential; after wave 4)
- Relation forced by: records a measurement over another card's bytes — IMPL-5 records the guard and the orchestration bytes over what IMPL-1 to IMPL-4 change
- **Agent 5 — Workstream E: the corpus and the gate** — IMPL-5 — files: none — complexity: S — reasoning: standard

Each wave holds one agent, so no pair shares a wave and no relation is left to derive between agents of one wave. Waves 1 to 3 each move recorded context figures (relation 3); the integration writer re-records them once, at the final integration (`## Open at planning`). Wave 4 waits for IMPL-4's operator answer; waves 1 to 3 do not.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-debloat` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 1 | M | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-debloat` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | XL | high | default | wave 2 | `/Users/botmateusz/workspaces/claude/claude-skills-debloat` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 4 | 1 | 1 | S | economy | default | wave 3 | `/Users/botmateusz/workspaces/claude/claude-skills-debloat` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 5 | 1 | 1 | S | standard | default | wave 4 | `/Users/botmateusz/workspaces/claude/claude-skills-debloat` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lane cells are this repository's declaration (`references/gate-depth.md`, `tools/gate_depth.py`): no gate point defaults to a shallower depth, and no recall comparison has admitted a `fast` or `wave` selection, so both read `full`.

**Worker targeted commands.** A worker runs its card's own readings, each in its own invocation and each test module in its own process, plus the modules its Scope names by name and `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` over its files.

**Not in a worker:** the whole suite; `python3 tools/context_budget_rerecord.py apply` in any form; `./install.sh`; any change to `version.txt` or `CHANGELOG.md`; any other repository, the consumer included; a real `agy`, `claude` or `codex`; any read or write under `~/.gemini`; any push or remote call.

**Environment.** Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them.

**Runs and integration.** The coordinator names the records root, run IDs and executor flags at `prepare`; this guide fixes none. IMPL-4's answer reaches its writer through `wave_driver.py prepare --decisions`. The final close's full gate is the round's integrated whole-tree run, once, at the final integration commit, after the context re-record, under the host gate lock on a quiet host with `/usr/local/opt/node@22/bin` first on `PATH`; `close-round --final` runs every card's readings in its clean clone. The protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. At the closing verification-chain head, the owner of the source report re-runs the five readings, and Business-verify reads the Goal doc's BC-1 to BC-11.

## Handoff
- Source: `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md`
- Scope: `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-01`, `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-02`, `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-03`, `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-04`, `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-05`
- State: `planned`
- Evidence: `uncommitted`; planned at `95affcb335c2f8d7f4368f59a34c80d0fa3d25e2`, where every planning reading ran
- Next: `/start-impl docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md`
