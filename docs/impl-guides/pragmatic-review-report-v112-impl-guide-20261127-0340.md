# Implementation guide — 16.12.29: the Codex guardian starts with Codex hooks disabled (v112 CR-02), and a delegated Codex writer's checks run on the interpreter prepare recorded (v113 CR-01)

**Toolkit version:** 16.12.28
**Source:** `docs/audits/pragmatic-review-report-v112.md`, `docs/audits/pragmatic-review-report-v113.md`
**Generated:** 2026-11-27 04:40 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261127-0340.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans one small 16.12.29 package from two roots, in this order:
- `docs/audits/pragmatic-review-report-v112.md`: `CR-02` (⚠️ med.) → IMPL-1. The Codex guardian's spawn argv gains `--disable hooks` before its prompt, and the contract's §4 `spawn` row names the same two tokens.
- `docs/audits/pragmatic-review-report-v113.md`: `CR-01` (⚠️ med.) → IMPL-2. `render_brief` starts the writer's check runner on `sys.executable`, and `run_check` puts that interpreter's directory first on each check's `PATH`.

v112 `CR-01` (💡 low) is not carded. It is below the floor, and `docs/audits/operator-decisions-20261127-0105-v112-hook-trust.md` closed it `landed` under `G-322` on `357a34589c966a9e90c408282709daf147cd4bec`. v112's closing outcome re-reads that row, whose `Read how` prints `OK` at the planning base.

The floor is `medium`. Pragmatic reviews emit the native vocabulary, `❌ crit.`, `⚠️ med.` and `💡 low`, which `references/severity-mapping.md`'s first row maps. Both carded rows are `⚠️ med.` and clear it. Each source's own Handoff names `/impl-guide` on it. The skill takes the two roots as one guide's `**Source:**` pair, as the 16.12.15 guide did for v88 and v89, so no `merge-reviews` projection is written.

The package stamp `0340` is this planning run's identity. The run's first reading, the planning base's open set, was written at 03:39 CET on 2026-11-27. The coordinator writes the parent cycle plan under the same stamp, `docs/impl-guides/review-cycle-delivery-20261127-0340.md`, after this guide. This planner wrote this guide and its Goal doc off-tree, then ran the staged gate, plan admission and the package preflight in a shared clone.

`python3 references/finding_guard.py open --root .` at the planning base lists 65 open refs of 1,832 findings. `CR-02` and `CR-01` are among them, both `unplanned`. Each open ref's own finding row was matched against the subjects' keywords (`plan/open_keyword_match.py`):
- for `CR-02`: `hook`, `guardian`, `SessionStart`, `dialog`, `--disable`, `features.` and `spawn`;
- for `CR-01`: `writer_checks`, `interpreter`, `login shell`, `zsh`, `path_helper`, `python3`, `PATH`, `markdown_it`, `ModuleNotFound`, `render_brief` and `Test scope`.

Outside the two sources, nine rows match:
- `docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-02` and `#OP-04`, and `docs/audits/operator-findings-20261126-1719-guardian-unattended.md#OP-02` and `#OP-03`. These are the running guardian packages' own findings, `verification open`, not recurrences of `CR-02`.
- `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261126-2335.md#IV-01`. It asks that a Codex start show no hook-review dialog, both for the Codex acceptance cycle and for each Codex guardian. `CR-02` removes the guardian's half of it, and the cycle-launch half is Mateusz's attended trust act (`G-323`). It is deliberately no `**Source:**` of IMPL-1, for two reasons. A verified IMPL-1 would close it on half its requirement. And it is a target IV held by that running package, whose own guide cards it once its dirty cards are clean.
- `docs/audits/code-review-report-v15.md#CR-07` (a test docstring), `docs/audits/tests-review-report-v3.md#CR-04` (host-gate-lock signals under `zsh -c`), and IV-17 and IV-18 of `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md` (a launch-brief keyword list). Each matches on a generic word.

So no card carries an extra recurrence Source.

Before each finding became a card, its subject's lineage was walked through every finding row in `docs/audits/` and `docs/impl-guides/` that names `hooks.json`, hook trust, `Hooks need review`, `hook-review`, `--disable hooks`, `features.hooks`, `brain-memory-codex-session-start` or a SessionStart hook. For `CR-01` the walk also covered every row naming `writer_checks` or the delegated route's interpreter. The convergence gate:
- **`CR-02`, the guardian's start loading user-level Codex hooks.** One earlier finding names the subject: the unattended-start `IV-01` above. That package's round-1 verification emitted it, and no guide has carded it. Not attempted.
  - `docs/audits/operator-findings-20261009-1122-toolkit-defect-repair.md#OP-10` fenced the memory hook's instructions off delegated writers and stages. `…-impl-guide-20261009-1137-verify-report-20261010-0143.md` closed it, so it converged, and its subject is the writer and stage sessions, not the guardian's start.
  - v112's own history found no other record in v49 to v111.
  - Attempted count 0.
  - The adjacent subject, the unattended Codex round trip, stands at 3 attempted cycles: the guardian-mode guide's IMPL-4 in rounds 1 and 2, then the unattended-start guide's IMPL-3 in round 1. The unattended-start verification says its next re-plan fires the gate. This guide does not re-plan it: no card cites `OP-03` or `IV-01`, and the live round trip stays that package's.
- **`CR-01`, the writer's check runner's interpreter.** v110 `CR-01` and `CR-02` (the toolkit's own child launches) and v111 `CR-01` and `CR-02` (the wrapper's binding import) were repaired inline and closed `landed` under `G-308` and `G-319`. No card was written for any of them, they converged, and none reaches the writer's shell. v52 and v58 match only on `writer_checks`, about the toolchain host rule and `environment_refusal`. Attempted count 0.

Neither arm fires. The paperwork gate does not fire either. The last cycle on each lineage changed tools: `357a3458` changed `brain-memory/setup/setup.sh`, and the v110 and v111 repairs changed `tools/round_close.py`, `tools/codex_wave.py` and `tools/workflow_codex.py`.

This guide proposes nothing `rejected`, `discharged` or `landed`, and it writes no decision row. **IMPL-1 carries a decision** (`**Decision needed:**`, `## Open at planning`). Its two tokens make one committed reading of the running unattended-start package false: that package's IMPL-2 lead `OP-02g`, whose `launcher` key is an exact equality over the spawn argv. So when IMPL-1 may land is the operator's answer, not this planner's. Continuous mode's conservative default parks IMPL-1 unimplemented, and IMPL-2 proceeds (`references/continuous-mode.md`, decision-needed card).

Each card's Definition of Done ends in its observable: the source's reading of its finding, plus one lead that reads the half that reading does not reach. Each production effect needs a live event no card can run, so each is a Goal-doc criterion. BC-2 reads the first live Codex guardian spawn after IMPL-1 lands. BC-4 reads the first delegated Codex wave prepared after IMPL-2 lands.

## Planning base and evidence

- **Base.** The planning base is `f9ac65769df9361a15b645528ed287017ae895ec`, the branch head: `docs: G-325 — pragmatic v114 CR-01 repaired inline and closed landed`.
  - v112 was measured at `afaa15dd`, and `git diff --stat afaa15dd f9ac6576` prints nothing for `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`, `tools/guardian_register.py`, `tools/codex` and `tools/launch_preconditions.py`.
  - v113 was measured at `75353a53`, and `git diff --stat 75353a53 f9ac6576` prints nothing for `tools/wave_driver.py`, `tools/writer_checks.py`, `tests/test_wave_driver.py`, `tests/test_writer_checks.py` and `tools/workflow_codex.py`.
  - Between them, the canonical-layout round changed references and skills, and the v112 `CR-01` and v114 `CR-01` repairs changed `brain-memory/setup/setup.sh`, `impl-verify/SKILL.md` and two test modules. None is a Scope file, and every source reading re-run at the planning base prints the source's own value.
- **Trees,** all `git clone --shared` clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/hookint/`:
  - `pclone`, at the planning base. It ran the base readings, then the staged gate, plan admission and the package preflight over this guide and its Goal doc, staged. It is left in place.
  - `pplan`, the stand-in, built on the planning base:
    - `b20aec57c9d7aea99d7294d5743944f59bc5d1f5` applies the v113 author's `…/c30-next-20261116/v113/fix.patch` unchanged (SHA-256 `ec02d70f7a352b1d4d8fc35ce0055341d1f97e084265aba72bb74c6f0b7a1259`; four files, +39/−7);
    - `84dbf7a2bb334c8b894beef7191725aa47444ec1` then applies `plan/standin_cr02.py before-prompt` (`6efd6d0acac8185950e5595b84a613fae8baae06eac908bec5ce418521151230`): `--disable` and `hooks` before the prompt in `tools/guardian_host.py`, the same two tokens in the §4 row, and the test's expected `spawn` argv (three files, +5/−1).
  - The probe `f6d7e4ca65f480ce1ffe73e385298be7423f2f08`: `b20aec57` with the source's literal placement, the two tokens right after the launcher (`plan/standin_cr02.py after-launcher`).
  - `pbaseline`, at the whole-tree baseline `71b81026`, used only to count tests.

  The stand-in is planning evidence, not a deliverable. A writer may read it and need not follow it.
- **How the readings ran.** `plan/` is a folder of that same `hookint/` directory.
  - **Runner.** Every reading runs through `plan/run_readings.sh` (`9cc4e2afd37b5869da8044348065699299334a78cdf04776e50e980ac4c2955c`). That is `/bin/sh -c` from the tree's root, with `TMUX` and `TMUX_PANE` removed and `PYTHONDONTWRITEBYTECODE=1`, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`).
  - **Source cells.** `plan/source_cells.py` extracts the two cells from the committed reports. They are `plan/leads/v112-CR-02.cmd` (`378a934648d5975059fa3257a6b0a4d6f1dd553e647a3d78fd71db260e96c2ad`) and `plan/leads/v113-CR-01.cmd` (`51adc61647c8c153774300c9a4a04cdce047e95557161527dfc4c8831d476ddb`).
  - **The running packages' leads.** `plan/extract_lead.py` extracts these from their committed guides. They are `plan/leads/gu-IMPL-2-contract.cmd` (`f5b63e6684d27a3ce60d55f9cd6cdafd494303644573dfdf00c9cb32b7029e0a`, byte-equal to that planner's `plan/g306/leads/L2.cmd`), `gm-IMPL-2.cmd` and `gm-IMPL-4.cmd`.
  - **The `launcher` key.** `plan/leads/gu-OP-02g-launcher.cmd` evaluates in-process the first conjunct of the unattended-start `OP-02g`'s `launcher` key: the exact spawn child argv. The full `OP-02g` was not run, because it starts the `codex` binary and an `install.sh`.
  - **Log.** `plan/runs/readings-1.log` (`d8c07a5896a5a6452f2b190aeeeb2f990d38a5691ef9f204a8f156492387bbbc`). Every run exited 0 except the v113 cell at the base, which exits 1, as its value says.
- **Readings at the planning base, then on the stand-in `84dbf7a2`** (each card lists its own):
  - v112 `CR-02`'s cell: `absent`, then `hooks`. IMPL-1's lead: `[0] 0`, then `[1] 1`; its negative control `[] 0` at both.
  - v113 `CR-01`'s cell: exit 1 with `Ran 2 tests` and `FAILED (errors=1)`, then exit 0 with `Ran 2 tests` and `OK`. IMPL-2's lead: `1 writer-check failed`, then `0 writer-check ran`; its negative control `0 writer-check ran` at both.
  - The running packages' readings:
    - the unattended-start IMPL-2 contract lead prints `18 [] []` at both;
    - the guardian-mode IMPL-4 lead prints `1205 True []` at both;
    - the guardian-mode IMPL-2 lead prints `37398 [] []`, then `37414 [] []`;
    - the unattended-start `OP-02g` `launcher` argv equality prints `True`, then `False`.
  - On the probe `f6d7e4ca`, the unattended-start IMPL-2 contract lead prints `18 ['-c {root} {bin}/codex --model {model}'] []`, and the `launcher` equality still prints `False` (`plan/runs/probe-after-launcher.log`, `c0c7f690245418d5aa2f211e3e49e4bd68831ebc0cf4fcd742160a46278d6182`).
- **Probes on the stand-in,** each reverted:
  - with `tools/guardian_host.py` restored to the base and the stand-in's test kept, `test_each_accepted_command_uses_its_exact_child_argv` fails on its `spawn` subtest. `test_spawn_uses_codex_beside_the_wrapper_copy` passes;
  - T2, T3 and T4 of v113 reproduce at the planning base:
    - with the two tests alone, both fail, with `(0, 'login') != (0, 'runner')` and the brief's `python3 …` runner;
    - with only the `writer_checks.py` half, the brief test fails;
    - with only the `wave_driver.py` half, `RunnerInterpreterTests` fails.
- **The modules the cards change, run on the stand-in by module or class:**
  - `tests.test_guardian_host` runs 8 tests, OK.
  - `tests.test_writer_checks` with `tests.test_wave_driver.WriterTestScopeAdmissionTests` runs 35 tests, OK.
  - The brief's and the runner's other consumers, by class, 280 tests, all OK (`plan/runs/brief-*.log`):
    - `tests.test_wave_driver`: `PrepareEmitsEveryLaunchArtifactTests`, `DecisionsSlotTests`, `RenderedGuideHeadingsTests`, `JsonlRowSplittingTests` and `WriterTestScopeAdmissionTests`;
    - `tests.test_codex_wave`: `CodexWaveTests`, `DecisionsPromptTests` and `CodexWaveCloseTests`;
    - `tests.test_codex_native_flow.NativeFlowTests`, with `tests.test_delegated_pipeline_integrity`;
    - `tests.test_workflow_codex.WorkflowCodexTests`;
    - `tests.test_inner_redispatch.InnerRedispatchTests`.
  - `python3 -m ruff format --check` and `python3 -m ruff check` pass on the six changed source and test files. `python3 -m mypy` prints `Success: no issues found in 53 source files`.
- **Context budget.** `references/guardian-mode.md` is on the `delivery` family's mandatory path, through `review-cycle`. The other six Scope files are on none: the `CLAUDE.md` one-liner prints `[]` for each.
  - For the contract, the one-liner prints `[(37950, 'delivery')]` at the base and `[(37934, 'delivery')]` on the stand-in. `review-cycle`'s invocation goes 226,050 → 226,066 B. The family's maximum is `impl-verify`'s 239,998 B against a 264,000 B ceiling, and it does not move.
  - `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at both trees.
  - On the stand-in, `tests.test_skill_behaviour.ContextCostTests`, `tests.test_skill_behaviour.PerFileClaimInContextBudgetTests` and `tests.test_context_budget_rerecord.ContextBudgetRerecordTests` run 76 tests, OK.
  - So a mandatory-path byte count moves (+16 B), no recorded figure moves, and no re-record is owed. No SKILL.md changes, so `tools/skill_payload_budget.py` reads nothing either card changes.
- **Census.** Not the full suite.
  - **Candidates.** `plan/classmap.py` (`293685dea6c83a2964e145e27a012fb2889bed53e01f862a10c887e58cecf5a8`) walked every tracked `tests/*.py` with `ast`, transitively and across `from tests.x import y`. It kept definitions that name a Scope path or module, or an enumerator of skills, references, tools or tests: 419 candidate classes in 96 modules.
  - **Census.** `plan/census.py` (`11b94f839cbd6dae6786bb2fa15847006b08dc6df3d292c5725d249b6b03a183`, the canonical-layout planner's census plus one pre-import) ran, on `pplan` at `84dbf7a2`, the 268 candidate classes of the 62 modules under 34 s at the baseline and the 100 declared `corpus-sweep` tests of the eleven modules `GATE_COMMANDS` runs (`plan/list_sweeps.py`). That is 2,407 tests, all passing, in six processes. An audit hook recorded every `open` of a Scope file.
  - **Pre-import.** The three Scope tools and the three Scope test modules were imported before any id was attributed, so an import's own source read counts as no reader.
  - **Environment.** `tmux`, `codex`, `claude` and `gh` were absent from `PATH`, so no test could start one.
  - **What it misses.** A read made by a child process is not observed.
  - **Results.** `plan/runs/census-*.json`. Each card's Definition of Done names the readers measured to open its files: by class, or by test for a class of ten tests or more that opened them in only some tests.
  - **The test modules that name each Scope path were read too.** `tests/test_guardian_register.py` and `tests/test_install_contract.py` name `tools/guardian_host.py` only to install it and compare the copy with its source, and no test names `references/guardian-mode.md`. Every reader passes on the stand-in with only the cards' own test edits, so no further test module joins a Scope.
- **Version.** The toolkit read `16.12.28` from `version.txt` at the start of this run, and that is the version recorded above. The coordinator's brief names this package's release 16.12.29, the release that also carries the running guardian-mode, unattended-start and canonical-layout packages.
- **Whole-tree baseline.**
  - **The run of record.** `Ran 6103 tests in 341.9s across 127 modules (0 failed)`: `python3 tools/concurrent_test_run.py`, run by the full gate of `close-round 1 c30-cl-r2-w1 --final` at `71b8102630deb713bf75ff3226e66c5036b8a7bd` on this host (`records.noindex/c30-cl-r2-w1/close-round/full-gate.record.json`, exit 0, log SHA-256 `03e78956d0c28a148d3d13a7b4d92b4b2da68f8927c4888a330164a4d15c1721`).
  - **No reuse.** `python3 tools/round_evidence.py gate-reuse --root . --measured 71b81026… --head f9ac6576…` exits 1 with six changed gate inputs, among them `impl-verify/SKILL.md` and `tests/test_report_content_contract_2.py`. So no run is reused, and the round's own integrated whole-tree run, at its result commit, is its measurement.
  - **Collection alone.** `plan/count_tests.py`, which runs nothing, finds 6,111 tests at `71b81026`, 6,112 at the planning base (v114 added one) and 6,113 on the stand-in (IMPL-2 adds one).
  - **Expected runs.** On this host `tests.test_brain_memory_contract` runs 63 of its 71 collected tests. So the planning base is expected to run 6,104 and the round's result commit 6,105.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261127-0105-v112-hook-trust.md#G-322` closed v112 `CR-01` `landed`.
- `docs/audits/operator-decisions-20261127-0105-v112-hook-trust.md#G-323` (proposed, Mateusz's answer pending): `CR-02` stays open and is a card, `--disable hooks` on the Codex guardian spawn. `IV-01`'s cycle-launch half is Mateusz's attended trust act, automatic trust is not admitted, and the unattended-start repair round 2 waits for that act. `G-323` queued `CR-02` for that package's next round boundary; the coordinator's brief cards it here instead. The decision on IMPL-1 covers both.
- `docs/audits/operator-decisions-20261127-0225-v113-writer-interpreter.md#G-324` (proposed, Mateusz's answer pending): `CR-01` is a card at the next 16.12.29 package boundary, after the canonical-layout cycle. That cycle's last verification, `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-verify-report-20261127-0320.md`, verified all four cards. Its `O(2)` target subset is empty, and its closing outcome waits for the release.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline.
- `G-162` and `G-175` carry the release authority.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. No card creates a file, so `references/canonical-layout.md`'s placement rule has no subject here.
- **Memory.** This planner is a stage launched with a plumbrule brief. Under the operator's global instruction and the brief, the coordinator owns memory, so Step 2's memory read (`~/.claude/projects/…` and the vault) was not made.

**Deviations from the sources, with reasons:**
1. **The token position (`CR-02`).** The source has the argv gain `--disable`, `hooks` "after the launcher". IMPL-1 puts them after the last option and before the prompt, which is still after the launcher. Measured, the literal placement right after `{bin}/codex` also splits the unattended-start IMPL-2 contract lead's token `-c {root} {bin}/codex --model {model}`, which then prints `18 ['-c {root} {bin}/codex --model {model}'] []`. The planned placement keeps it `18 [] []` and keeps the prompt last, as `test_spawn_uses_codex_beside_the_wrapper_copy` asserts. The source's reading is position-independent and reads `hooks` either way.
2. **A conflict the source did not price (`CR-02`).** The source prices the change as two argv tokens, one contract row and one test edit. It does not name the running unattended-start package. That package's IMPL-2 lead `OP-02g` computes `launcher` as an exact equality with the spawn argv, and its IMPL-2 Definition of Done and Goal doc BC-2 require `True`. Any argv change makes it `False`: measured on the stand-in and on the probe. So IMPL-1 carries `**Decision needed:**`.
3. **The live readings are Goal criteria, not card readings.** v112 says only the next live acceptance observes the TUI effect. The coordinator's brief plans it as that package's next live-acceptance reading, owned by the integration owner after Mateusz's hook trust. BC-2 reads it at the first live Codex guardian spawn whose tree carries IMPL-1, which is that package's next live acceptance when its `<R>` carries IMPL-1. v113 measured its production effect inside a real Codex shell (C4). BC-4 reads the first delegated wave prepared after IMPL-2.
4. **Leads beside the source readings.** IMPL-1's lead reads the contract row, which the source's argv reading cannot see. IMPL-2's lead reads the runner half through this host's real `/bin/zsh -lc`, the shell v113 measured. Neither changes a source value.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **Two workstreams, one wave.** The two cards own disjoint files, and neither depends on the other. So Agent 1 runs IMPL-1 and Agent 2 runs IMPL-2, in one wave. Two agents also let IMPL-2 be prepared alone while IMPL-1 waits for its answer.
2. **The four wave relations, derived:**
   - Relation 1. IMPL-1's byte figures are over its own `references/guardian-mode.md`. IMPL-2 records no byte figure.
   - Relation 2. Neither card extends an artifact the other creates.
   - Relation 3, derived by running the readers that write recorded values:
     - `context_budget_rerecord.py check` reads `0 files changed` with both cards applied;
     - no SKILL.md changes, so `skill_payload_budget.py` reads nothing they change;
     - no fixture under `tests/fixtures/` names a Scope file (`grep -rl` over the fixtures prints nothing);
     - the coverage floors are no recorded value.

     Outside this guide, IMPL-1 moves one recorded reading of the running unattended-start package, its `OP-02g` `launcher` key. That is the decision, not a wave order.
   - Relation 4. Neither card removes anything.
3. **No claim conflict inside the guide.** IMPL-1 claims the guardian's argv and one contract row, and IMPL-2 claims the runner and the brief. Each observable holds on the stand-in, where both are applied. The one claim conflict is across guides: IMPL-1 against the unattended-start IMPL-2's `OP-02g`, named as the decision.
4. **Tiers.** Both cards are `standard`, which X-10 sends to Codex Luna.
   - Neither is `high`. No card on either subject recorded `failed` or `partial`, and this guide fixes each change's position, bytes and tests, so no architecture is left to a writer.
   - IMPL-2 is not `economy`. It changes four files of the delivery pipeline, beyond economy's three.
   - IMPL-1 changes three. But it edits a mandatory-path contract that two running packages read, with a placement constraint that keeps one of their leads green. So it keeps the default.

   ⚠️ severity selects no tier.
5. **Tests.** IMPL-1 adds no test. The source changes the existing exact-argv list, and that list's `spawn` case is the revert-checkable test (the probe above). IMPL-2 adds `RunnerInterpreterTests` and follows the brief test, as the source's patch does.
6. **Scope floor, derived.**
   - `CR-02`'s Location names `tools/guardian_host.py` and `references/guardian-mode.md` §4, and its subtraction names `tests/test_guardian_host.py`: IMPL-1.
   - `CR-01`'s Location names `tools/wave_driver.py` and `tools/writer_checks.py`, and its subtraction names `tests/test_writer_checks.py` and `tests/test_wave_driver.py`: IMPL-2.
   - The Area cells are review-area numbers and name no path.
   - The test modules that name a Scope path were read (`## Planning base and evidence`, census), and none joins a Scope.
7. **Gate reader.** No Scope names a module that `GATE_COMMANDS` runs as a whole `markdown-*` reader, so no card carries `**Gate reader:**`.
8. **Whole-tree readers, named.** The brief's lesson, and the 16.12.10 close that failed on reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So each Definition of Done names every reader class the census measured opening its files, the corpus sweeps whose live subject holds them, and, for IMPL-2, the brief's behavioural consumers.

Source assumptions carried into the cards:
- A-01: codex-cli 0.172.0 reads `--disable hooks` as `-c features.hooks=false`, under which `hooks/list` returns no hook (v112 P5). An older CLI is not measured.
- A-02: Codex trust is user-global. After Mateusz trusts the hook on this host, no Codex start shows its review dialog with or without IMPL-1 (v112 P4). From then on only the guardian's process argv tells IMPL-1's effect apart (BC-2).
- A-03: a consumer repository's check that relied on its login shell's `python3` or `ruff` now gets the toolkit interpreter's directory first. That was not measured on any consumer, and v113's Open operator question 2 leaves the predicate unproposed.
- A-04: the host's login profile, `/etc/zprofile`'s `path_helper` and `~/.zprofile`'s `brew shellenv`, is what makes IMPL-2's lead discriminate on this host. On a host whose login shell keeps the inherited `PATH` order, the lead prints `0 writer-check ran` before the card too.

## Open at planning

- The coordinator writes the parent cycle plan `docs/impl-guides/review-cycle-delivery-20261127-0340.md` and this package's live ledger after this guide (`round_close.py ledger-init`). Neither exists at the planning base. The draft package facts are `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/hookint/package-facts-hi.json`.
- **IMPL-1's decision.** The question is the card's `**Decision needed:**` line. The evidence behind it:
  - `OP-02g`, in IMPL-2 of `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835.md`, computes `launcher` as `w(Y,K+['spawn']+S+['prompt'])==(0,[['tmux','new-session',…,Bn+'/codex','--model','m',…,'prompt']])`. That package's Goal doc's BC-2 requires the whole `OP-02g` line with `'launcher': True`. On this guide's stand-in, its first conjunct reads `False`.
  - Under (A), the unattended-start repair round 2 runs on the current argv. Its live acceptance cannot observe IMPL-1, and the Codex guardian runs the memory hook once Mateusz has trusted it. IMPL-1 runs in a later repair round of this guide, after that package's Business-verify. This package's BC-2 then waits for a later guardian spawn.
  - Under (B), this package's wave carries both cards, and the unattended-start round 2's `<R>` descends from IMPL-1. Its verifier then reads `'launcher': False`. A reader correction needs that verifier's `Probe defect` IV and the same-guide supplement of `references/measurement-corrections.md`, which costs that package at least one more delivery round. And BC-2 there is immutable.
  - Under (C), the same conflict arises inside that package.
  - The conservative default in continuous mode parks IMPL-1, and the wave is prepared with `--cards IMPL-2`. The initial attempt still names both cards and reports IMPL-1 `blocked` (`## Execution plan`).
- **Concurrency.** The coordinator commits this package and prepares its wave only with no other wave, close-round or protected owner in flight. No commit lands between the wave's cut and its close.
  - The unattended-start repair round 2 owns IMPL-1's three files, through its IMPL-2 and IMPL-3 Scopes. So the two packages' rounds never overlap: whichever runs second starts from a base that carries the other's commits.
  - The guardian-mode package's round 3 reads that package's live-acceptance records, and the canonical-layout package's closing outcome is pinned at its own chain head. Neither shares a file with this guide.
- **X-10.** X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`, and this planning run's environment carries that session id (`CLAUDE_CODE_SESSION_ID`). A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act, or runs the agents natively at their tier.
- **This package's own wave runs before IMPL-2 lands.** Its briefs are rendered from the planning base, so each writer's runner command still starts as a bare `python3` under Codex's `zsh -lc`.
  - The coordinator adds the absolute interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` to each writer's approved criteria through `wave_driver.py prepare --decisions`, as the brief directs.
  - From the first wave prepared after IMPL-2's commit, the absolute interpreter is no longer needed. Dropping it there lets BC-4's fourth value read the card, not the workaround.
- **What IMPL-2 moves, and what it does not.**
  - `validate_writer_call` re-renders the brief under the validating process's `sys.executable`. A `round_evidence.py declare` run under another interpreter path, or across IMPL-2's commit for a wave prepared before it, therefore refuses `WRITER_TEST_SCOPE: brief differs from generated instructions (prefix, cards or suffix)`. `prepare`'s own `declare` runs as `sys.executable`, so a wave prepared and declared in one process is admitted. Do not re-declare a wave across that commit.
  - `read_spec` compares `spec["argv"]` with a fresh `executor_argv`, and the recorded brief's digest with `stdin_sha256`. `start-native` compares the brief instruction's digest. IMPL-2 changes none of them, so no retained spec or declaration refuses in `wait`, `status`, `collect` or `rebind` (v113 option (d); the review names `read_spec` refusals only for options (b) and (c)).
- **The installed guardian copy.** `{bin}/guardian_host.py` on this host is refreshed only by `./install.sh` or `guardian_register.py`. Until then a real guardian spawn uses the copy installed earlier, without the tokens. The unattended-start live acceptance installs its own copy from `$A/toolkit` at its `<R>`, so its spawn carries IMPL-1 only when that `<R>` does.
- Mateusz's attended hook-trust act (v112 Q4) stays the unattended-start repair round 2's prerequisite under `G-323`. IMPL-1 does not replace it: the Codex acceptance cycle's launch still loads the hook.
- If the integrator stage of an agent commits nothing, `close-round` refuses at that agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
- At the baseline, the slowest modules of the whole-tree gate on this host were `tests.test_report_content_contract` (324.0 s), `tests.test_report_content_contract_2` (277.5 s) and `tests.test_round_close_outcome_recovery_2` (273.2 s). They run against the 1,800 s module bound. A timeout or error under load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- **The release.** `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the one 16.12.29 release step (`G-162`, `G-175`). That step comes after every card of the packages that release carries is verified and after `CLAUDE.md`'s readers run. The release's `./install.sh` in the primary checkout refreshes the guardian copy for every later real guardian.
- Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until this package's closing outcome is committed. Its `hookint/` folder holds this guide's planning evidence, and `v112/` and `v113/` hold the sources'.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 63 refs `finding_guard.py open` lists at the planning base. Among them are the unattended-start `IV-01`, its `OP-02` and `OP-03`, and the guardian-mode `OP-02` and `OP-04`;
- v112's options (b), the app-server trust routine, and (d), the `## Failure modes` hook-review row and a narrower `CLAUDE.md` line. Both were routed to `IV-01`'s operator decision and guide;
- v113's options (a), (b), (c) and (e), the `PLUMBRULE_PYTHON` export and the consumer-scope predicate, which v113 dropped;
- `render_brief`'s shared-workspace startup command, which also names a bare `python3` for `round_evidence.py start-native`. No finding names it, it was not measured, and the delegated route X-10 uses, an isolated workspace, never renders it;
- `writer_checks.environment_refusal`, `_bind_executor_record`'s `card_statuses`, `doctor.sh`'s hook warning and every file of `brain-memory/`;
- every file but the seven the two cards name: `tools/codex`, `tools/launch_preconditions.py`, `tools/guardian_register.py`, `install.sh`, `tools/workflow_codex.py`, `tools/workflow_codex.sh`, `tools/delegated_routing.py`, `review-cycle/SKILL.md`, `CLAUDE.md`, `CHANGELOG.md` and `version.txt` among them.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v112.md#CR-02` | A Codex review-cycle session's guardian step runs `{bin}/guardian_host.py --root {root} spawn …` (§4). The installed copy's `_child_command` builds the `tmux new-session` argv, which starts `{bin}/codex … --ask-for-approval {approval} --disable hooks '{prompt}'`. Codex then loads no lifecycle hook in the detached pane: no hook-review dialog gates it, and the memory hook does not run in it. `install.sh` and `guardian_register.py` install the copy unchanged. IMPL-1, Agent 1 | `CR-02`'s reading; IMPL-1's lead; BC-2's live reading of the guardian pane's process argv | Orchestrator integration owner. The integration owner of the first live Codex guardian spawn whose tree carries IMPL-1 records BC-2: the unattended-start package's next live acceptance when its `<R>` carries IMPL-1 |
| `docs/audits/pragmatic-review-report-v113.md#CR-01` | `wave_driver.py prepare` → `render_brief` writes the `## Test scope` runner command on `sys.executable`, the interpreter `prepare_executor` records as the wrapper's `interpreter`. The delegated writer runs it under Codex's `/bin/zsh -lc`. `writer_checks.py` `run_check` starts each check with that interpreter's directory first on `PATH`, so a check's bare `python3`, `ruff`, `mypy` and `coverage` resolve from the toolkit's venv. IMPL-2, Agent 2 | `CR-01`'s reading; IMPL-2's lead; BC-4's reading over the first delegated wave prepared after IMPL-2 | Orchestrator integration owner. The integration owner of that wave records BC-4 |

Each card's production caller is a toolkit command a session runs. The legs that need a live event, a real Codex guardian spawn and a real delegated Codex writer, are not exercised inside a card. BC-2 and BC-4 read them.

## Cards

### IMPL-1: the Codex guardian's spawn runs Codex with `--disable hooks` before its prompt, and the contract's §4 `spawn` row names the same two tokens

**Source:** `docs/audits/pragmatic-review-report-v112.md#CR-02`
**Severity/Priority:** medium
**Workstream:** A — guardian spawn hooks
**Wave:** 1
**Reasoning tier:** standard
**Decision needed:** When may this card's commit land? Its two tokens make the running unattended-start package's IMPL-2 reading `OP-02g` print `'launcher': False` at any head that carries them (measured on this guide's stand-in), and that package's IMPL-2 Definition of Done and its Goal doc's BC-2 require `True`. (A) Only after that package's Business-verify has read its BC-2. Its next live acceptance then runs without this card, and this package's BC-2 is read at the first Codex guardian spawn after this card's commit. (B) In this package's wave 1, before that package's repair round 2. That round's live acceptance reads this card's effect, and its IMPL-2 reading and BC-2 then need that package's own reader correction or Mateusz's decision on BC-2. (C) Not in this package. `CR-02` returns to that package's queue as `G-323` proposed, and a later guide of that package that cards `CR-02` supersedes this card.
**Test baseline:** `Ran 6103 tests in 341.9s across 127 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `71b8102630deb713bf75ff3226e66c5036b8a7bd` on this host by the full gate of `close-round 1 c30-cl-r2-w1 --final`. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_guardian_host` 1.1 s (8 tests), `tests.test_guardian_register` 1.8 s (27 tests), `tests.test_install_contract` 3.8 s (16 tests), `tests.test_concurrent_test_run` 2.2 s (54 tests), `tests.test_finding_prefix_census` 2.1 s (1 test), `tests.test_protected_runtime_record` 11.0 s (79 tests), `tests.test_context_budget_rerecord` 25.7 s (28 tests), `tests.test_skill_behaviour` 9.7 s (296 tests), `tests.test_lightweight_contract` 14.4 s (132 tests), `tests.test_runtime_execution_contract` 33.8 s (340 tests), `tests.test_falsifiable_card_contract` 7.1 s (217 tests), `tests.test_gate_reader_scope_contract` 2.9 s (25 tests), `tests.test_goal_loop_contract` 28.4 s (38 tests), `tests.test_review_cycle_change_brief_contract` 0.7 s (44 tests), `tests.test_tests_review_contract` 0.6 s (83 tests), `tests.test_finding_guard` 91.7 s (180 tests), `tests.test_probe_runner` 21.4 s (169 tests), `tests.test_version_consistency` 0.5 s (32 tests). Read from that run's `full-gate.log`; the seconds figures are retained only to size the run.

#### Context

The Codex guardian runs every enabled user-level Codex hook, because `hooks` is a stable feature in codex-cli 0.172.0. Hook trust is user-global (v112 P4).
- **The dialog.** An untrusted or modified hook stops the guardian's TUI at "Hooks need review", in a detached pane nobody attaches to. The contract's `## Failure modes` "startup dialog" remedy, `./install.sh` and `guardian_register.py`, writes only `projects.<root>.trust_level`, so it cannot clear that dialog.
- **The hook.** On this host the only such hook is the brain-memory SessionStart hook. Its payload is 1,892 B of instructions to read the vault and write a session note. `## Safety boundary` names any change to the operator's memory or vault as needing a fresh operator answer, so for the guardian that payload is cost only.
- **Nothing the guardian uses is lost.** The toolkit tracks no `.codex/` project hook, and `plugin_hooks` is `removed`.
- **What the flag does.** `--disable hooks` means `-c features.hooks=false` by `codex --help`. Under it, `hooks/list` returns no hook (v112 P5). It neither trusts nor bypasses: it does not run the unreviewed hook, so it is not the `--dangerously-bypass-hook-trust` that `fc996608` forbids.
- **The launcher.** The launcher `{bin}/codex` passes every option through: `codex_launcher_main` parses only its own three flags, and `delegated_multi_agent_enabled` reads only `--enable multi_agent` and its `-c` form.
- **The rule.** The host rule names the copy, `--root` and `{root}`, and the tokens are in the child argv the copy builds, so the rule needs no change.
- **A running package owns these files.** The unattended-start package wrote all three, under its IMPL-2 (`3c8b6e61`, `ad54cb44`). That card is `partial`, and its repair round 2 waits for Mateusz's hook trust (`G-323`). That package's own readings pin the spawn argv, which is this card's decision.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v112.md#CR-02` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tools.guardian_host import _child_command as c;a=c('/r',['spawn','--model','m','--effort','high','--sandbox','workspace-write','--approval','on-request','p']);print(a[a.index('--disable')+1] if '--disable' in a else 'absent')"`. This is an exact structural reading: list membership and the next index of the argv the wrapper returns

Value at emission: `absent` at `afaa15dd` (T0b, T7)

The two lines above are the source cell and its value, verbatim, behind the ref, so `close-round --final` runs the cell's command. This lead reads the half the cell does not reach, the contract's row, and the final close runs it too:

`references/guardian-mode.md` — From the repository root run `python3 -c "p='references/guardian-mode.md';t=open(p,encoding='utf-8').read();r=[l for l in t.splitlines() if l.startswith('  | '+chr(96)+'spawn'+chr(96)+' | ')];print([l.count('--disable hooks') for l in r],t.count('--disable hooks'))"`. For each line of §4's wrapper command table that opens with the `spawn` call, it prints how often that line names `--disable hooks`, then how often the whole contract does. proxy: the table row as a line opening with two spaces, a bar and the backticked `spawn`, and `--disable hooks` counted as a substring with `str.count`; negative control: the same command with `p='references/continuous-mode.md'` (`plan/leads/A1-neg.cmd`), a contract with no `spawn` row and no such token → `[] 0` at the planning base and on the stand-in.

Re-run at the planning base `f9ac6576`:
- the cell's command prints `absent`, exit 0, and on the stand-in `pplan` (`84dbf7a2`) it prints `hooks`;
- the lead prints `[0] 0` at the planning base and `[1] 1` on the stand-in. Its negative control prints `[] 0` at both;
- on the probe `f6d7e4ca`, with the tokens right after the launcher, the cell prints `hooks` and the lead `[1] 1` as well. But the unattended-start IMPL-2 contract lead loses one token there (`## Triage notes`, deviation 1).

#### What to do

1. **`tools/guardian_host.py`.** In `_child_command`'s `spawn` branch, add `"--disable"` and `"hooks"` to the returned list after `approval` and before `prompt`, two list items. The prompt stays the argv's last element, and `"-c"`, `root`, the launcher and `"--model"` stay adjacent. Change no other branch, no validation and no refusal.
2. **`references/guardian-mode.md`.** In §4's wrapper command table, the `spawn` row's child command gains `--disable hooks` between `--ask-for-approval {approval}` and `'{prompt}'`, +16 B. Change no other byte:
   - the in-tree spawn strings in §4's rule bullet and in `## Safety boundary` stay byte-identical, because they are the guardian-mode IMPL-4 lead's token;
   - `## Failure modes` gains no row, because v112's option (d) belongs to `IV-01`'s guide.
3. **`tests/test_guardian_host.py`.** In `test_each_accepted_command_uses_its_exact_child_argv`, the expected `spawn` argv gains `"--disable"` and `"hooks"` before `prompt`. Add no test, and change no other case or test.
4. Change no file outside the Scope:
   - `tools/codex` and `tools/launch_preconditions.py`, the launcher;
   - `tools/guardian_register.py` and `install.sh`, which install the copy unchanged;
   - `brain-memory/`, `review-cycle/SKILL.md` and `CLAUDE.md`.

Reuse:
- the spawn's option list in `_child_command`: `grep -n '"--ask-for-approval",' tools/guardian_host.py` → hit;
- the stand-in `84dbf7a2` carries all three edits at +5/−1. It is evidence a writer may read.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Run no real `tmux`, `codex` or `gh`: the module's own tests use stubs. Drop `TMUX` and `TMUX_PANE` from every child environment.

#### Scope
- Files: `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `CR-02`'s reading prints `hooks` at the round's result commit, where the planning base prints `absent`.
- [ ] The lead prints `[1] 1`, where the planning base prints `[0] 0`. Its negative control prints `[] 0`.
- [ ] `spawn`'s child argv is the planning base's with `--disable` and `hooks` inserted right before the prompt, which stays last. The other nine calls' child argv are unchanged. `python3 -m unittest tests.test_guardian_host` prints `OK` with `Ran 8 tests`: `test_each_accepted_command_uses_its_exact_child_argv`'s `spawn` case carries the two tokens, and every other case and test is unchanged.
- [ ] The updated test discriminates the change. In a scratch clone at the result commit with `tools/guardian_host.py` restored from the wave base, `test_each_accepted_command_uses_its_exact_child_argv` fails on its `spawn` subtest. Measured on the stand-in: `FAIL … (arguments='spawn')`, `Ran 2 tests`, `FAILED (failures=1)`.
- [ ] The contract changes only the `spawn` row. `git diff -U0 <base> <result> -- references/guardian-mode.md` shows one removed and one added line, with the wave base `close-round` records as `base`.
- [ ] The running packages' committed readings over these files keep their values at the round's result commit, each run verbatim from its guide:
  - the IMPL-2 contract lead of `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835.md` prints `18 [] []`;
  - the IMPL-4 lead of `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md` prints `1205 True []`;
  - that guide's IMPL-2 lead prints `<g> [] []` (`37414 [] []` on the stand-in).

  The unattended-start `OP-02g`'s `launcher` key is this card's decision, and no bullet here.
- [ ] No recorded context figure moves. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. The `CLAUDE.md` one-liner prints `[(<h>, 'delivery')]` for `references/guardian-mode.md`, with `h` the planning base's 37,950 less the row's added bytes: 37,934 with `--disable hooks` and its space. That stays at least 24,002, the unattended-start Goal doc's BC-4 bound.
- [ ] The whole-tree readers measured to open the three files pass at the round's result commit.
  - For `references/guardian-mode.md`:
    - `tests.test_context_budget_rerecord.ContextBudgetRerecordTests` and `tests.test_falsifiable_card_contract.CoverageFloorLimitTests`;
    - `tests.test_gate_reader_scope_contract.ContractTextTests` and `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
    - `tests.test_lightweight_contract`: `LightweightContractTests`' `test_every_reference_citation_inside_a_reference_resolves` and `test_every_reference_is_cited_by_an_active_instruction`; `RepeatableArtifactTests`' `test_no_active_instruction_mints_a_name_from_its_predecessor` and `test_no_active_instruction_names_a_fixed_output_path`;
    - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests`' `test_contract_mutations_redden_the_exact_named_set` and `test_the_source_report_template_has_exactly_one_non_docs_owner`;
    - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`' `test_the_effort_rule_has_exactly_one_home` and `test_the_uplift_rule_has_exactly_one_home`; `ManagedProbeWorkspaceContractTests`; `RuntimeExecutionContractTests.test_the_two_measuring_runs_rule_now_lives_in_exactly_one_binding_file`;
    - `tests.test_skill_behaviour`: `AgentBriefBoundaryTests`' `test_dropping_the_boundary_from_any_one_launch_brief_reddens_the_sweep`, `test_no_installed_launch_brief_omits_the_boundary` and `test_the_launch_set_covers_every_brief_the_verification_measured`; `AgentRecoveryBriefTests`; `ContextCostTests`' `test_claude_context_budget_gotcha_derives_the_live_binding_pair`, `test_delivery_remeasurement_delta_matches_structured_component_arithmetic`, `test_no_invocation_exceeds_its_family_ceiling`, `test_the_recorded_family_maximum_matches_a_live_remeasure` and `test_wrong_literal_or_live_derivation_reddens_the_gotcha_guard`; `DetachedLaunchBoundaryTests`, `ReadOnlyAgentClassTests`, `RuntimeActionConsumerTests`, `RuntimeExecutionBriefTests` and `StandaloneMandatedGateRuleTests`;
    - `tests.test_tests_review_contract`: `TestsReviewFlakeLensTests`; `TestsReviewLaneLensTests.test_the_reader_this_finding_closes_against_is_above_its_emission`.
  - For `tools/guardian_host.py`:
    - `tests.test_guardian_host.GuardianHostTests` and `tests.test_guardian_register.GuardianRegisterTests`;
    - `tests.test_install_contract.InstallContractTests`' `test_failing_guardian_routine_keeps_links_and_install_exit_zero`, `test_install_refreshes_stale_copy_and_preserves_unchanged_mtimes`, `test_install_registers_both_roots_and_repeat_is_unchanged` and `test_skip_codex_leaves_codex_configuration_and_copy_unchanged`;
    - `tests.test_concurrent_test_run.TimingLogTests` and `tests.test_finding_prefix_census.FindingPrefixCensusTests`;
    - `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`.
  - For `tests/test_guardian_host.py`:
    - `tests.test_lightweight_contract`: `ProseAssertionSubjectTests` (its `test_the_live_post_rule_assertion_set_is_clean`) and `LifecycleFixtureRoleTests`;
    - `tests.test_concurrent_test_run.TimingLogTests` and `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests`;
    - `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`;
    - `tests.test_probe_runner.NodeTestInventoryTests`' `test_a_dotted_python_identity_still_resolves_through_method_name` and `test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm`.
- [ ] The corpus sweeps whose live subject holds the three files pass at the round's result commit.
  - For `references/guardian-mode.md`:
    - `tests.test_falsifiable_card_contract.CoverageFloorLimitTests`' three sweeps;
    - `tests.test_finding_guard.FindingGuardTests`' `test_both_parsers_read_every_tracked_document_identically`, `test_every_tracked_artifact_agrees_with_the_rendered_document`, `test_no_line_a_reader_is_shown_is_quoted`, `test_no_quoted_range_overlaps_or_runs_past_the_document` and `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused`;
    - `tests.test_gate_reader_scope_contract.ContractTextTests.test_the_rule_has_exactly_one_home` and `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
    - the four `tests.test_lightweight_contract` sweeps named above;
    - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
    - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`' two `…_has_exactly_one_home` sweeps, and `ManagedProbeWorkspaceContractTests`' `test_active_instructions_expose_no_lower_level_probe_route`, `test_every_documented_managed_route_uses_the_fixed_grammar` and `test_no_active_instruction_contains_an_executable_clone_route`.
  - For `tests/test_guardian_host.py`: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] The card changes no file outside its Scope, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Tokens placed after the prompt fail `test_spawn_uses_codex_beside_the_wrapper_copy`, which asserts that the argv's last element is the prompt.
- Tokens placed right after the launcher make the unattended-start IMPL-2 contract lead print `18 ['-c {root} {bin}/codex --model {model}'] []`, as measured on the probe.
- Tokens written into the in-tree spawn strings remove the guardian-mode IMPL-4 lead's token, and that lead then lists it as missing. Those strings are §4's rule bullet and `## Safety boundary`.
- A writer that edits `tools/guardian_register.py` or `install.sh` to rewrite the copy fails the ownership check at collection, because neither is in this Scope. The copy installs byte-equal to the new source with no edit, and `GuardianRegisterTests` compares exactly that.
- `git ls-files .codex` prints nothing at the result commit, so the flag disables no hook this toolkit tracks.
- Not testable here, and why: whether a live guardian's TUI shows no hook-review dialog and runs no SessionStart hook. That needs a real Codex start, which no card runs. BC-2 reads the guardian's process argv at the first live spawn after this card. After Mateusz's trust act only the argv tells the effect apart (A-02).

#### Test scenarios
- **Unit:** `_child_command(root, ['spawn', …])` returns the base argv with `--disable`, `hooks` before the prompt. The exact-argv test fails when `tools/guardian_host.py` lacks them, and the other nine calls' exact argv are unchanged.
- **Integration:** a real-subprocess spawn of the wrapper copy, run with a recording `tmux` stub, records the argv with the launcher beside the copy and the prompt last (`test_spawn_uses_codex_beside_the_wrapper_copy`). `install.sh` and `guardian_register.py` install the new bytes as the mode-0555 copy byte-equal to the source (`InstallContractTests`, `GuardianRegisterTests`).

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: the writer's check runner starts on the interpreter `prepare` recorded, and every check it runs finds that interpreter's directory first on `PATH`

**Source:** `docs/audits/pragmatic-review-report-v113.md#CR-01`
**Severity/Priority:** medium
**Workstream:** B — writer check interpreter
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6103 tests in 341.9s across 127 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `71b8102630deb713bf75ff3226e66c5036b8a7bd` on this host by the full gate of `close-round 1 c30-cl-r2-w1 --final`. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_writer_checks` 6.3 s (27 tests), `tests.test_wave_driver` 111.6 s (178 tests), `tests.test_codex_wave` 66.3 s (74 tests), `tests.test_codex_native_flow` 35.5 s (27 tests), `tests.test_delegated_pipeline_integrity` 3.8 s (33 tests), `tests.test_workflow_codex` 88.7 s (73 tests), `tests.test_inner_redispatch` 39.2 s (80 tests), `tests.test_concurrent_test_run` 2.2 s (54 tests), `tests.test_finding_prefix_census` 2.1 s (1 test), `tests.test_protected_runtime_record` 11.0 s (79 tests), `tests.test_lightweight_contract` 14.4 s (132 tests), `tests.test_gate_reader_scope_contract` 2.9 s (25 tests), `tests.test_falsifiable_card_contract` 7.1 s (217 tests), `tests.test_probe_runner` 21.4 s (169 tests), `tests.test_version_consistency` 0.5 s (32 tests). Read from that run's `full-gate.log`; the seconds figures are retained only to size the run.

#### Context

Codex 0.172.0 runs every writer command as `/bin/zsh -lc` (v113 H2, C1). On this host, `/etc/zprofile`'s `path_helper` and `~/.zprofile`'s `brew shellenv` move the inherited venv `bin` behind `/opt/homebrew/bin`. So a bare `python3` is Homebrew's 3.14, without `markdown_it` or `coverage` (P1).
- **Two bare names.** `render_brief` hard-codes `python3` for the `## Test scope` runner command (`dd8f997d`, no reason recorded), and `run_check` resolves each check's bare `python3` from that login `PATH`.
- **The rest of the route already names the recorded interpreter:** `launcher_brief` for `launch` and `wait`, `stages` for `collect` and the fix stage's commit, and `prepare_executor`'s recorded `interpreter`.
- **What it costs.**
  - In `c30-cl-w1`, 11 of the writer's 49 commands exited non-zero. v113 counts 10 of them failing on a missing module, and the eleventh's output names one too: a test whose own child failed on `markdown_it`. All four cards were reported `FAILED`, and the fix stage was spent on a re-run that found nothing to fix.
  - In `c30-gu-w1`, 8 of 20 non-zero commands named one, and six checks were pended to final integration.
- **Why no existing mechanism suffices.** `writer_checks.environment_refusal` reads only EPERM records, and v58 kept it. Options (b) and (c) need Codex configuration: they drop the login profile's toolchains, and the recorded argv change makes every retained spec refuse in `read_spec`. The source's option (d), this card, needs neither.

#### Reading at guide time

`docs/audits/pragmatic-review-report-v113.md#CR-01` — From the repository root run `python3 -m unittest tests.test_writer_checks.RunnerInterpreterTests.test_a_checks_python3_is_the_runners_interpreter_not_the_login_paths tests.test_wave_driver.WriterTestScopeAdmissionTests.test_every_writer_is_handed_its_own_checks_ledger_and_pending_owner`. This is an exact structural reading: unittest's own result line over a tuple equality of the check's exit status and first output line, and a list equality of the brief's runner command

Value at emission: `FAILED (errors=1)` at `75353a53`, where the first test is absent (T0b). With the tests alone it is `FAILED (failures=2)`: `(0, 'login') != (0, 'runner')`, and the brief's `python3 …` runner (T2). With only one source half it is `FAILED (failures=1)` (T3, T4). With `fix.patch` it is `OK` (T1b).

The two lines above are the source cell and its value, verbatim, behind the ref, so `close-round --final` runs the cell's command. This lead reads the runner half through this host's real login shell, the shell a Codex writer's commands run in, and the final close runs it too:

`tools/writer_checks.py` — From the repository root run `python3 -c "import os,shlex,shutil,subprocess,sys,tempfile;d=tempfile.mkdtemp();e={k:v for k,v in os.environ.items() if k not in ('TMUX','TMUX_PANE')};c=[sys.executable,os.path.abspath('tools/writer_checks.py'),'--ledger',os.path.join(d,'l.jsonl'),'run','--family','interpreter','--','python3','-c','import markdown_it,coverage'];r=subprocess.run(['/bin/zsh','-lc',shlex.join(c)],env=e,capture_output=True,text=True);shutil.rmtree(d);print(r.returncode,(r.stdout.strip().splitlines() or [''])[-1].split(':')[0])"`. It starts the runner on the reading's own interpreter, as the brief does after this card, inside `/bin/zsh -lc`. There, this host's login profile puts `/opt/homebrew/bin` ahead of the inherited venv `bin`. The runner runs a bare `python3` that imports `markdown_it` and `coverage`, and the reading prints the runner's exit status and its status line up to the first colon. proxy: the runner's status line before its first colon; negative control: the same command with `'import sys'` in place of `'import markdown_it,coverage'` (`plan/leads/B1-neg.cmd`), a check any `python3` passes → `0 writer-check ran` at the planning base and on the stand-in. So the planning base's failure is the missing module, not the runner.

Re-run at the planning base `f9ac6576`:
- the cell's command exits 1 with `Ran 2 tests` and `FAILED (errors=1)`: `AttributeError: module 'tests.test_writer_checks' has no attribute 'RunnerInterpreterTests'`. On the stand-in `pplan` (`84dbf7a2`) it exits 0 with `Ran 2 tests` and `OK`;
- v113's T2, T3 and T4 reproduce at the planning base (`## Planning base and evidence`, probes);
- the lead prints `1 writer-check failed` at the planning base and `0 writer-check ran` on the stand-in. Its negative control prints `0 writer-check ran` at both.

#### What to do

1. **`tools/wave_driver.py`.** In `render_brief`, the runner command's first word becomes `sys.executable` in place of `"python3"`, +1/−1. That is prepare's own interpreter, the value `prepare_executor` records as the wrapper's `interpreter`. Leave every other `python3` in the file as it is, the shared-workspace startup command's included.
2. **`tools/writer_checks.py`.** In `run_check`, build the checks' `PATH` once, before the run loop: `os.path.dirname(sys.executable)` followed by the inherited `PATH`, with an empty part dropped. Pass each `subprocess.run` an environment equal to `os.environ` with that `PATH`, +5/−0. Keep `_now`'s comment. Change no refusal reading, no ledger record and no other function.
3. **`tests/test_writer_checks.py`.** Add `RunnerInterpreterTests(WriterChecksCase)` with `test_a_checks_python3_is_the_runners_interpreter_not_the_login_paths`.
   - The test puts first on `PATH` a directory whose `python3` prints `login`. It sets the runner's `sys.executable` to a `python3` symlink, pointing at the real interpreter, in a second directory, and runs the check `python3 -c "print('runner')"` through the runner's own command line, unsandboxed.
   - It asserts `(exit status, first output line) == (0, 'runner')` with `assertEqual`, never a substring.
4. **`tests/test_wave_driver.py`.** In `WriterTestScopeAdmissionTests.test_every_writer_is_handed_its_own_checks_ledger_and_pending_owner`, the expected runner list starts with `sys.executable`, and the brief regex no longer requires a `python3 ` prefix.
5. Change no file outside the Scope. In particular, leave alone `tools/workflow_codex.py`, `tools/workflow_codex.sh`, `tools/delegated_routing.py` and `tools/launch_preconditions.py`, so that `executor_argv` and every retained spec stay as they are.

Reuse:
- the source author's patch `…/c30-next-20261116/v113/fix.patch` (`ec02d70f7a352b1d4d8fc35ce0055341d1f97e084265aba72bb74c6f0b7a1259`) carries all four edits, and the stand-in `b20aec57` applies it unchanged. It is evidence a writer may read and need not follow;
- the runner's own command line in-process: `grep -n 'def writer(' tests/test_writer_checks.py` → hit (`WriterChecksCase.writer`).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Until this card lands, your own runner command still starts as a bare `python3`. Run your checks with the absolute interpreter your approved criteria name.

#### Scope
- Files: `tools/wave_driver.py`, `tools/writer_checks.py`, `tests/test_wave_driver.py`, `tests/test_writer_checks.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `CR-01`'s reading prints `OK` with `Ran 2 tests` at the round's result commit, where the planning base prints `FAILED (errors=1)`.
- [ ] The lead prints `0 writer-check ran`, where the planning base prints `1 writer-check failed`. Its negative control prints `0 writer-check ran`.
- [ ] Each half is necessary:
  - in a scratch clone at the result commit with `tools/wave_driver.py` restored from the wave base, the brief test fails;
  - with `tools/writer_checks.py` restored instead, `RunnerInterpreterTests` fails.

  The planning probes T3 and T4 show both at the planning base.
- [ ] `render_brief`'s runner command is `shlex.join([sys.executable, <toolkit>/tools/writer_checks.py, --ledger, <ledger>])`. `git diff -U0 <base> <result> -- tools/wave_driver.py` shows one removed and one added line, with the wave base `close-round` records as `base`.
- [ ] `run_check` hands each check the inherited environment with `PATH` set to `os.path.dirname(sys.executable)` followed by the inherited `PATH`. With no `PATH` inherited, it hands the interpreter's directory alone. `python3 -m unittest tests.test_writer_checks` prints `OK` with `Ran 28 tests`, one more than the planning base.
- [ ] The route's other files stay unchanged: `git diff --stat <base> <result> -- tools/workflow_codex.py tools/workflow_codex.sh tools/delegated_routing.py tools/launch_preconditions.py` prints nothing.
- [ ] The whole-tree readers measured to open the four files pass at the round's result commit.
  - For `tools/wave_driver.py` and `tools/writer_checks.py`: `tests.test_concurrent_test_run.TimingLogTests`, `tests.test_finding_prefix_census.FindingPrefixCensusTests` and `tests.test_protected_runtime_record.ProtectedRuntimeRecordTests.test_every_producer_call_site_is_classified_new_or_replay`.
  - For `tests/test_wave_driver.py` and `tests/test_writer_checks.py`:
    - `tests.test_lightweight_contract`: `ProseAssertionSubjectTests` (its `test_the_live_post_rule_assertion_set_is_clean`) and `LifecycleFixtureRoleTests`;
    - `tests.test_concurrent_test_run.TimingLogTests` and `tests.test_gate_reader_scope_contract.MisdeclaredCorpusSweepTests`;
    - `tests.test_falsifiable_card_contract.LifecycleGlobSelectorSweepTests.test_no_tracked_test_module_offends` and `tests.test_version_consistency.VersionConsistencyTests.test_every_documented_test_name_resolves_to_a_defined_test`;
    - `tests.test_probe_runner.NodeTestInventoryTests`' `test_a_dotted_python_identity_still_resolves_through_method_name` and `test_the_python_inventory_is_byte_identical_to_the_pre_node_algorithm`.
- [ ] The brief's and the runner's behavioural consumers pass at the round's result commit, as they did on the stand-in:
  - `tests.test_writer_checks`, whole;
  - `tests.test_wave_driver`: `PrepareEmitsEveryLaunchArtifactTests`, `DecisionsSlotTests`, `RenderedGuideHeadingsTests`, `JsonlRowSplittingTests` and `WriterTestScopeAdmissionTests`;
  - `tests.test_codex_wave`: `CodexWaveTests`, `DecisionsPromptTests` and `CodexWaveCloseTests`;
  - `tests.test_codex_native_flow.NativeFlowTests` and `tests.test_delegated_pipeline_integrity`;
  - `tests.test_workflow_codex.WorkflowCodexTests` and `tests.test_inner_redispatch.InnerRedispatchTests`.

  The whole-tree gate runs the rest, `tests.test_round_evidence`'s `declare` among them.
- [ ] The corpus sweep whose live subject holds the two test modules passes at the round's result commit: `tests.test_lightweight_contract.LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] The card changes no file outside its Scope, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit, `coverage report --include='tools/*' --fail-under=83` among them.

#### Edge cases
- A check whose argv starts with an absolute interpreter path, such as `/opt/homebrew/bin/python3 -c …`, runs exactly that interpreter: the new `PATH` order changes only how a bare name resolves.
- A runner started on a Homebrew framework base interpreter does not change which `python3` its checks find. That interpreter's directory, `/opt/homebrew/opt/python@3.14/bin`, holds no `python3` (v113), so a check's bare `python3` still resolves from the inherited `PATH`.
- A check with no inherited `PATH` gets `os.path.dirname(sys.executable)` alone, never an empty first part, because the joined parts drop empties.
- `ruff`, `mypy` and `coverage` named bare resolve from the venv `bin` as well. With a launch `PATH` of `/usr/bin:/bin`, `python3 -m ruff --version` printed `ruff 0.16.2` (v113 E2).
- A `round_evidence.py declare` run under an interpreter path other than prepare's refuses `WRITER_TEST_SCOPE: brief differs from generated instructions (prefix, cards or suffix)`. `prepare`'s own `declare` runs as `sys.executable` and is admitted.
- A spec prepared before this card still reads in `wait`, `status`, `collect` and `rebind`. `read_spec` compares `executor_argv`, which this card does not change, and the retained brief's own digest.
- A consumer check that relied on its login shell's `python3` gets the toolkit's interpreter directory first. Not testable here, and why: no consumer check was measured, and the predicate that would limit it is unproposed (A-03).
- Not testable here, and why: the writer's real Codex shell. No card starts Codex. The lead reads this host's real login shell, and BC-4 reads the first delegated wave after this card.

#### Test scenarios
- **Unit:** with a `login` `python3` first on `PATH` and the runner's `sys.executable` in another directory, a check's bare `python3` prints `runner`, and the runner exits 0. With `tools/writer_checks.py` at the base, it prints `login`.
- **Integration:** `wave_driver.py prepare` renders a brief whose runner command is `shlex.join([sys.executable, …/writer_checks.py, --ledger, <ledger>])`, and `validate_writer_call` re-renders it byte for byte in the same process. Under `/bin/zsh -lc` on this host, the runner started that way runs a check importing `markdown_it` and `coverage` to exit 0. With `tools/writer_checks.py` at the base, the same check fails.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave. Its two agents own disjoint files and depend on nothing in each other.
- **Routing.** Both are delegated, and both are `standard`. They run through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. Their integrator and fix stages run at that tier.
- **IMPL-1's decision.** Under answer (B), the wave is prepared with `--cards IMPL-1,IMPL-2`. Until IMPL-1's question is answered, the wave is prepared with `--cards IMPL-2`, and IMPL-1 stays parked:
  - the initial attempt still names both cards, because `begin_implementation_attempt` requires an initial attempt to cover every target card. Measured: the identity preflight over IMPL-2 alone refuses `implementation attempt must equal the repair selection`. So the implementation report records IMPL-1 `blocked`, naming its decision;
  - in later rounds, `round_evidence.py repair-preflight --parked <register>#D-nn` parks IMPL-1 through the decision-register entry continuous mode writes for it (`R6`), while it waits;
  - under (A), IMPL-1 runs as this guide's exact repair, `/start-impl` with `IMPL-1` and the then-current verification report, after the unattended-start package's Business-verify.
- No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: guardian spawn hooks** — IMPL-1 — files: `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: writer check interpreter** — IMPL-2 — files: `tools/wave_driver.py`, `tools/writer_checks.py`, `tests/test_wave_driver.py`, `tests/test_writer_checks.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 2 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus the tests that read its files. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely, card by card:
- after IMPL-1, in its agent:
  - its cell, its lead and the lead's negative control, each in its own invocation;
  - `python3 -m unittest tests.test_guardian_host`;
  - the running packages' three leads its Definition of Done names, run verbatim from their guides;
  - `python3 tools/context_budget_rerecord.py check --root .`;
  - then its Definition of Done's readers and sweeps by class or test name.
- after IMPL-2, in its agent:
  - its cell, its lead and the lead's negative control, each in its own invocation;
  - `python3 -m unittest tests.test_writer_checks`;
  - the `tests.test_wave_driver`, `tests.test_codex_wave`, `tests.test_codex_native_flow`, `tests.test_workflow_codex` and `tests.test_inner_redispatch` classes its Definition of Done names, by class;
  - `tests.test_delegated_pipeline_integrity`;
  - then its readers by class or test name.

Not in a worker:
- the whole suite;
- `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract` and `tests.test_version_consistency`, each whole;
- `tests.test_wave_driver*`, `tests.test_report_content_contract*`, `tests.test_round_evidence*`, `tests.test_round_close*`, `tests.test_review_cycle_phase_contract*` and `tests.test_delivery_flow_e2e*`, each whole;
- a real `tmux`, `codex`, `claude` or `gh`, or any Codex or Claude session;
- `python3 tools/context_budget_rerecord.py apply`, in any form.

The whole-tree gate runs the modules. Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them, and with `TMUX` and `TMUX_PANE` dropped. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- **Records root.** This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Every delegated `prepare` before IMPL-2's commit passes `--decisions` naming the absolute interpreter for each writer (`## Open at planning`).
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcomes are committed.
- **Wave 1.** The delegated run `c30-hi-w1` is prepared with the cards the `IMPL-1's decision` bullet above names, and closed by `close-round 1 c30-hi-w1 --final`, under the integration owner that `close-round` records. If an integrator stage commits nothing, follow `## Open at planning`. If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- **No context re-record.** Relation 3 found no recorded figure that either card moves. If the close's `context` step reports one, record it as a deviation and land it as the close's own commit.
- **Whole-tree gate.** The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit. It runs under the host gate lock the coordinator's close sets, on a quiet host, with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/asystent-frozen-9118d6c0`.
- **Final readings.** `close-round --final` runs the selected cards' readings in its clean clone:
  - IMPL-1: `CR-02`'s command and its lead;
  - IMPL-2: `CR-01`'s command and its lead.
- **Report kit.** Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-hi` and the run directory `records.noindex/c30-hi-w1`.
- **Before the verifier.** The protected verifier launches only with no wave, gate or protected owner in flight: `launch-verify --model opus --effort high`, with the `--integration-path`/`--integration-repair` pairs the final close's handover carries, if any.
- **Release step.** Under `G-162` and `G-175` the coordinator releases 16.12.29 once, after every card of the packages that release carries is verified. `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the release, after `CLAUDE.md`'s readers run. The release's `./install.sh` in the primary checkout refreshes the guardian copy.
- **BC-2 and BC-4.**
  - BC-2: the integration owner of the first live Codex guardian spawn whose tree carries IMPL-1 records the guardian pane pid's `ps -ww -o args=` and every pane capture it makes. Under answer (B), that is the unattended-start package's next live acceptance, step (b) of its Codex half.
  - BC-4: the integration owner of the first delegated Codex wave prepared after IMPL-2's commit records that run's directory. BC-4's reading runs over it.
- **Closing outcomes, at the closing verification-chain head.**
  - The owner of `docs/audits/pragmatic-review-report-v112.md` re-runs `CR-02`'s reading and re-reads `G-322`'s `landed` row for `CR-01`.
  - The owner of `docs/audits/pragmatic-review-report-v113.md` re-runs `CR-01`'s reading.
  - Business-verify then reads the Goal doc's BC-1 to BC-6.

## Handoff
- Source: `docs/audits/pragmatic-review-report-v112.md`, `docs/audits/pragmatic-review-report-v113.md`
- Scope: `docs/audits/pragmatic-review-report-v112.md#CR-02`, `docs/audits/pragmatic-review-report-v113.md#CR-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `f9ac65769df9361a15b645528ed287017ae895ec`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/pragmatic-review-report-v112-impl-guide-20261127-0340.md`
