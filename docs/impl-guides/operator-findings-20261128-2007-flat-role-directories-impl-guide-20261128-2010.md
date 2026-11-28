# Implementation guide — 16.12.38: flat role directories — `tools/layout_census.py` reads one level below a role directory by a size trigger and a name-key trigger, and `references/canonical-layout.md` judges a listed role directory and proposes its grouping (OP-01); a writer adding a file to a listed directory records the tool's line as a deviation (OP-02)

**Toolkit version:** 16.12.37
**Source:** `docs/audits/operator-findings-20261128-2007-flat-role-directories.md`
**Generated:** 2026-11-28 20:10 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261128-2007-flat-role-directories-impl-guide-20261128-2010-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261128-2007-flat-role-directories-impl-guide-20261128-2010.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261128-2010.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the flat role directories package from one root, `docs/audits/operator-findings-20261128-2007-flat-role-directories.md`. Its two findings become two cards in one agent:
- `OP-01` → IMPL-1: the new `tools/layout_census.py` and `tests/test_layout_census.py`, one paragraph in `references/canonical-layout.md` `## Reading`, one sentence in its `## Recording`, and one `review-cycle/SKILL.md` step-table row that claims the tool (`G-371` D4-A, D5-A at 20, D6-A; `G-372` (1) to (10), (12), (13)).
- `OP-02` → IMPL-2: one clause on the G-316 sentence of `## Reading`, and the two crossing tests in IMPL-1's module (`G-371` D4-A, D5-A; `G-372` (11), (12)).

IMPL-2 extends the paragraph, the tool and the test module IMPL-1 creates this round, so both cards share one agent, IMPL-1 first. That is the source's own instruction, and it is relation 2 of `impl-guide/SKILL.md` Step 4.

The decisions are recorded in `docs/audits/operator-decisions-20261128-2009-flat-role-directories.md`. `G-371` holds Mateusz's answers "D4-A", "D5-A z warunkiem 20" and "D6-A". `G-372` holds the coordinator's promotion defaults in continuous mode, for his review, with P1 not promoted. The floor is `low`. `OP-01` is medium and `OP-02` is low, so both clear it, and the source's own Handoff names this invocation.

The package stamp `2010` is the coordinator's: the parent cycle plan `docs/impl-guides/review-cycle-direct-change-20261128-2010.md` carries it, and this planning run started at 20:11 CET on 2026-11-28. The coordinator writes that plan after this guide. The planner wrote this guide and its Goal doc off-tree and ran the staged gate and plan admission in a shared clone.

`python3 references/finding_guard.py open --root .` at the planning base prints `open findings: 62 / 1873`. `OP-01` and `OP-02` are among them, both `unplanned`. Each open ref's own finding row was matched against the subject's keywords: `canonical layout`, `canonical-layout`, `layout_census`, `flat director`, `flat role`, `role director`, `one level below`, `name key`, `feature folder`, `feature director`, `by-feature`, `by feature`, `group by feature`, `views/`, `g-316`, `g-314` and `top-level source` (`plan/lineage.py`). Only this source's two rows match, so no card carries an extra recurrence Source.

Before each finding became a card, its subject's lineage was walked through every finding row in `docs/audits/` and `docs/impl-guides/` with the same keywords (`plan/runs/lineage.txt`). The nearest lineage is the layout rule itself:
- `docs/audits/operator-findings-20261126-2225-canonical-layout.md` `OP-01` to `OP-04` created `references/canonical-layout.md` and its citations. `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md` `IMPL-1` to `IMPL-4` carried them, and its verification reports record all four `verified`. The cycle converged.
- Its closing outcome `docs/audits/outcome-review-operator-findings-20261126-2225-canonical-layout-20261128-1326.md#EFF-01` read that a consumer review raised one combined layout finding where the acceptance expected two by kind. It closed `rejected` by `docs/audits/operator-decisions-20261128-1833-cl-eff01-rejected.md#G-370`. That subject is how departure kinds are counted, not the files inside one role directory.
- The `views/` and `canonical-layout` hits elsewhere (`code-review-report-v12.md#CR-22`, `latest-changes-review-20260802-2214.md#LCR-07`, two `IV` rows and `pragmatic-review-report-v124.md#CR-01`) are `reviews/` paths and an outcome-recovery refusal, other subjects.

The convergence gate:
- **`OP-01`, reading one level below a role directory.** No earlier finding names the files inside one role directory, a size trigger or a name key (`E-04`). Attempted count 0.
- **`OP-02`, the writer records the departure.** No earlier finding names a writer's deviation for a flat directory. G-316 decided the placement, which this card keeps. Attempted count 0.

Neither arm fires. The paperwork gate does not fire either: the one earlier cycle on the layout rule changed references and skills, and it converged.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. No card waits for an operator decision. Three consequences go to the coordinator (`## Open at planning`): `learn-project`'s invocation budget, which the source's size figure would break; `review-cycle/SKILL.md`'s 239 B under its payload target after the row; and the release step.

Each card's Definition of Done ends in its observable: the source's reading of its finding, and a lead that reads the half of the requirement that reading does not reach.

## Planning base and evidence

- **Base.** The planning base is `9f07f7ebbfda1cb0313db93fd0421c264f8c168f`, the commit of `G-371` and `G-372`. The source was measured at `0b3dd2ea`. `git diff --stat 0b3dd2ea 9f07f7eb` names 18 paths: `CHANGELOG.md`, `CLAUDE.md`, `version.txt`, `docs/current-state-history.md`, six lifecycle reports, `references/runtime-execution.md`, `start-impl/SKILL.md`, `tools/round_close.py`, `tools/outcome_measurement_recovery.py` and four test modules. None is a file a card changes or a reading reads. Every source reading and budget figure at the planning base prints the source's own values.
- **Trees,** all `git clone --shared` clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/flat/`:
  - `pclone`, at the planning base. Every base reading ran there, and later the staged gate and plan admission over this guide and its Goal doc, staged. It is left in place.
  - `pplan`, the planner's stand-in, on the planning base. `b3db7c21` carries the source's stand-in tool and reference (`standin2/`, `E-11`), the source's row of `E-14`, and this planner's stand-in test module. `2328eeec` replaces the reference with a trimmed one, `plan/standin/references/canonical-layout.md` (SHA-256 `ecef28818d4b8e978342708ac6d2904e1adf269e7bf25a58d54e99ad7986cc8d`, 3,500 B), because the source's stand-in breaks `learn-project`'s budget (deviation 1). `75b5df0d` adds the shared-widgets fixture to the stand-in test module, `plan/standin/test_layout_census.py` (`ebdc142aeeb1a3d9eb106360a8aa583f01632aa70cc2a3eb3073ea492461b4f3`).

  The stand-ins are planning evidence, not deliverables. A writer may read them and need not follow them. The stand-in tool is the source's, `E-11`, and is not production code.
- **How the readings ran.** `plan/` below is this planner's folder in that `flat/` directory. Every command runs through `/bin/sh -c` from the tree's root, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`). `plan/readings.py` (SHA-256 `6a731dc056bf43ecb28913399484d23b4b0645b7fb6f95b61eb57e114ebfcac9`) extracts each `Read how` command from the committed source report at the planning base and applies exactly the substitution its negative control declares. Its logs are `plan/runs/readings-base.jsonl`, `readings-standin.jsonl` (the source's stand-in), `readings-standin3.jsonl` (the trimmed one, `ff233bd1f16f88a108db7c0bf43c8e911a4e9b49dd1aa086be4d3d4f38cfb4a1`) and `readings-mutants.jsonl` (`ff59dfd0875dde7191d0ebb1171ff3cb0c602d0d1ba7c23051f791ccab38fd18`). The leads are `plan/leads/L1.cmd`, `L1-neg.cmd` and `L2.cmd` (SHA-256 `2b00e5b215b5a25135f56e71e223cb1e8223f0771e60c78388c45fc19a487ee1`, `5cbee286170873cbe8c11eccafa75280b40e93cdaf8e3ee30fc62ebff49603a0`, `8a719b7e9517389dfdd13a19e4a6231123db1951c3754fcf6791dd03d6831c4c`), each one line, logged in `plan/runs/leads-3.log` (`c90a4440417b301acdf24b2b8fda2cb5e1d8b281cd62165def8973f9c2bbe628`), their final form; `leads-1.log` and `leads-2.log` hold earlier drafts, the second with identical output. Every run exited 0.
- **Readings at the planning base and on the stand-in** (each card lists its own):
  - `OP-01` prints the source's emission value, every fixture `'absent'` and `'cited': False`, then the source's positive-control value on both stand-ins. Its negative control prints `'cited': False` at all three;
  - `OP-02` prints the source's emission value, then its positive-control value on both stand-ins. Its negative control prints `'clause': False` at all three;
  - the six mutants of `E-12`, whose SHA-256 prefixes match the source's, each change at least one value of `OP-01` from its passing value. `neg2size` and `neg2nosize` also change `OP-02`'s, as the source records. The other four leave `OP-02` at its passing value.
  - The stand-in test module, run with each mutant in place of the tool, fails six times out of six (`plan/runs/mutant-tests.log`, `15aa786a41cb24580807d1e42aad0bcaacfe76c89f1d5f8471bd7822b32d8ef5`). Without the shared-widgets fixture `neg2share` passed it, which is why the source's test list names that fixture and the Goal doc reads this check.
- **Budgets,** at the planning base, then on the source's stand-in, then on the trimmed stand-in `pplan`:
  - `references/canonical-layout.md` 2,450 → 3,854 → 3,500 B; `review-cycle/SKILL.md` 47,640 → 47,761 B on both. `python3 tools/skill_payload_budget.py` exits 0 at all three, with `TARGET_BYTES` 48,000 and `TARGET_EXEMPTIONS` empty; it warns about `impl-guide` (47,953 B), which no card touches.
  - The `CLAUDE.md` context one-liner prints `[]` for `references/canonical-layout.md` at all three: it is on no family's mandatory path. For `review-cycle/SKILL.md` it prints `[(37631, 'delivery')]` on the stand-in: `review-cycle` is not the delivery maximum. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` on the stand-in. **No context re-record is owed**, as `E-14` measured.
  - `invocation_bytes('learn-project')` reads 66,929 → 68,333 → 67,979 B, and `invocation_bytes('kickstart')` 43,786 → 45,190 → 44,836 B. `kickstart` has no budget. `learn-project`'s is `LEARN_PROJECT_INVOCATION_BUDGET = 68_000` in `tests/test_project_context_contract.py`, and the source's stand-in breaks it (deviation 1).
- **Census.** Not the full suite. `plan/classmap.py` (`af1d60bd59ca6d15abf3a71ebb5f47cf34c67e7de9ecc923d79271a183c68668`) and `plan/classmap_narrow.py` (`7dd2a33bb2c453299f0292fab4b53f4b3a86e95281f2e6f9e1dc0128c51c21df`), the 16.12.36 planner's map with this guide's seeds, walked every tracked `tests/*.py` with `ast` for definitions that name a Scope path, a Scope skill or an enumerator of tools, tests, references or skills. `plan/census.py` (`b838444e08a5a8af685091f16af56c4799578d961b32af5858f09a02422fd0d9`, the same planner's) ran the candidates under an audit hook that records every `open` of a Scope file. A read made by a child process is not observed, and a reader of path names only, such as the path-component ceiling, opens nothing.
  - The first run, on the source's stand-in `b3db7c21`, ran 262 classes and 2,274 tests (`plan/runs/census-A.json`, `census-B.json`). It failed exactly one test: `tests.test_project_context_contract.LearnProjectFanoutContractTests.test_frontmatter_description_and_memory_budget_are_unchanged`, `68333 not less than 68000` (`plan/runs/census-A.log`).
  - On the trimmed stand-in `2328eeec`, the 76 classes that opened a Scope file, the budget class among them, ran 895 tests, and all pass (`plan/runs/census-C.json`, `d18bdf8f376ce4b7f9018930b3d52ae775f2934b832282022635f6e614f6081e`). After `75b5df0d` the eleven classes that opened the tool or the test module, and the module itself, ran again, and all pass (`plan/runs/census-D.json`).
  - 22 tests declared `corpus-sweep` open a Scope file on the stand-in, and all pass (`plan/runs/sweeps.txt`, `c58417349b4e04182095a2840a9c74f6840ff04dd5cf9b66f1ef428a38f142b2`).
  - The readers each card's Definition of Done names are the classes that opened that card's files in these runs.
  - On the stand-in, `python3 -m ruff format --check` and `python3 -m ruff check` over the tool and the test module, and `python3 -m mypy`, exit 0. The stand-in test module alone covers the stand-in tool at 92 % (`coverage run --branch`).
- **Version.** The toolkit read `16.12.37` from `version.txt` at the start of this run, and that is the version recorded above. The coordinator's brief names this package's release as 16.12.38.
- **Whole-tree baseline.** `Ran 6045 tests in 207.3s across 123 modules (0 failed)`: `python3 tools/concurrent_test_run.py`, the 16.12.37 release gate at `44ff90e3112716dbcff7aa23617443b71f2a803a` on this host. `python3 tools/round_evidence.py gate-reuse --root . --measured 44ff90e3… --head 9f07f7eb…` exits 1, naming six changed gate inputs, among them `CLAUDE.md` and `version.txt` (`plan/runs/gate-reuse.txt`). So no run is reused, and the round's own integrated whole-tree run, at its result commit, is its measurement. IMPL-1 adds `tests/test_layout_census.py`, so the round's count rises by that module's tests.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261128-2009-flat-role-directories.md#G-371`: D4-A, reviews read one level below a role directory and a writer raises the departure; D5-A, a role directory of 20 or more direct files and no subdirectory is a departure whatever the names, and the finding proposes a grouping; D6-A, role words are dropped from both ends of a stem before keying, and the list lives in the tool only.
- `#G-372`, the coordinator's promotion defaults in continuous mode, for Mateusz's review, as the source's `G-DECISION` row lists them, (1) to (14), with P1 not promoted.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. Delegated writers now run the skills-runtime venv interpreter (v110, v111).
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. IMPL-1 creates the one new module, `tools/layout_census.py`, and its Context says why no existing tool suffices. Its path follows `references/canonical-layout.md`: `CLAUDE.md`'s structure keeps CLIs in `tools/` and tests in `tests/`.

**Deviations from the source, with reasons.** Neither narrows a requirement:
1. **`learn-project`'s invocation budget caps the reference.** `E-14` measured `learn-project` 66,929 → 68,333 B and noted that the skill belongs to no context family, which holds. But `tests/test_project_context_contract.py` bounds that invocation at 68,000 B on its own, and `LearnProjectFanoutContractTests.test_frontmatter_description_and_memory_budget_are_unchanged` fails on the source's stand-in (`## Planning base and evidence`). The earlier layout cycle met the same bound and capped the reference then (`docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md`, its deviation 1). So the two cards together may grow `references/canonical-layout.md` by at most 1,070 B, to 3,520 B, while every other file on `learn-project`'s path is unchanged. The trimmed stand-in grows it by 1,050 B and keeps every element the source asks of the reference: the tool and the pipe, both triggers in words with D5-A and Step 3's count, the role words only as the tool's, the three-way judgment, the writer's clause and the grouping proposal. What it drops is the reference's restatement of the floor and of the boundary cases, which the tool and its tests carry. Trimming is this round's own new text, so it is available. Raising the budget instead needs "a measurement, a commit and a decision row", as the test's own message says, and that is an operator decision, never a writer's.
2. **Leads beside the source's readings.** IMPL-1's lead reads `name_key` on `E-11`'s nine names, the size constant, the role words, one whole JSON entry, the tool's imports, the role words in `## Reading`, the grouping sentence and the step-table row. IMPL-2's reads the bytes of the two references that change by 0 B, the layout reference's bytes and `learn-project`'s invocation. They add readings and change no source value.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **One agent, one wave.** Both cards write `references/canonical-layout.md` and `tests/test_layout_census.py`, and IMPL-2 extends what IMPL-1 creates. So they share Agent 1, IMPL-1 first.
2. **The four wave relations, derived:**
   - Relation 1: no card records a measurement over another card's bytes while that sibling may still change them. Every byte figure, the layout reference's, `learn-project`'s and `review-cycle/SKILL.md`'s, is read at the round's result commit, after both cards. The reference's combined figure is IMPL-2's, the last card to write it, and the step-table row's payload figure is IMPL-1's, the only card that changes `review-cycle/SKILL.md`.
   - Relation 2: IMPL-2 extends the paragraph, the tool and the test module IMPL-1 creates, so both are in the same agent.
   - Relation 3, derived by running the readers that write the values. On the stand-in `python3 tools/context_budget_rerecord.py check --root .` changes 0 files, `python3 tools/skill_payload_budget.py` exits 0 with `TARGET_EXEMPTIONS` empty, and the census found no test module whose recorded value moves except `learn-project`'s budget, which is a bound, not a recorded value (deviation 1). So no value recorded elsewhere moves, and no re-record is owed.
   - Relation 4: no card removes anything.
3. **No claim conflicts.** IMPL-1 claims the tool, its module, the reading paragraph, the grouping sentence and the row. IMPL-2 claims the G-316 clause and the two crossings. Every observable holds on the stand-in, where both are applied together.
4. **Tiers.** Both cards are `standard`, so Agent 1 is `standard`, which X-10 sends to Codex Luna. Neither is `high`: no card on these subjects recorded `failed` or `partial`, and the tool is a standalone CLI no other card's mechanism depends on. IMPL-2 alone would fit `economy`, but it shares IMPL-1's agent, and one agent line carries one tier. ⚠️ severity selects no tier.
5. **Scope floor, derived.** Each Area cell's paths are covered:
   - `OP-01`'s names `tools/layout_census.py`, `tests/test_layout_census.py`, `references/canonical-layout.md` and `review-cycle/SKILL.md` (IMPL-1).
   - `OP-02`'s names `references/canonical-layout.md` and `tools/layout_census.py` (IMPL-2). IMPL-2 also owns `tests/test_layout_census.py`, where the source puts its two tests.
   - The tracked `tests/*.py` that name a Scope path were read. Every reader passes on the stand-in with no test edited, so no other test module joins a Scope. `tests/test_project_context_contract.py` reads the reference through `invocation_files('learn-project')`, and it stays unedited: deviation 1 keeps it green.
6. **Gate reader.** No Scope names a module that `GATE_COMMANDS` runs as a whole `markdown-*` reader, so no card carries `**Gate reader:**`.
7. **Whole-tree readers, named.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So each Definition of Done names every reader class the census measured opening its files, and the corpus sweeps whose live subject holds them. The new test module is read by `ProseAssertionSubjectTests`, so its tests compare exact values with `assertEqual` and declare a prose subject only where the text is the subject (`CLAUDE.md`, gotcha "A behavioural test that reads fixture text is still checked as prose"). `review-cycle/SKILL.md` is read by `tests.test_skill_behaviour`'s digest and classification readers (`ReferenceClassificationPinTests`, `ContextCostTests`) and by `StepOwnershipTests`, and each passes on the stand-in with the row added.
8. **Self-application.** This cycle's target is the toolkit. The installed skills resolve to the primary checkout, so no closing re-audit is owed. The first review or writer that runs the tool on a real tree does so after this release is installed, and that is the next review's evidence, not a closing criterion (the source's own note under `## Expected effects`).

Source assumptions carried into the cards:
- A-01: infrastructure name families such as `HTTPClient` and `URLParser` read as features under the keys trigger. Only a role directory the census assigned is judged, so the reviewer's role judgment carries it (non-material).
- A writer may word every line differently from the stand-in. Each reading and lead keys on a heading pair, a path, a function or constant name, a JSON key, a byte count or a whole word, never on the stand-in's sentences.

## Open at planning

- The coordinator writes the parent cycle plan `docs/impl-guides/review-cycle-direct-change-20261128-2010.md` and this package's live ledger after this guide (`round_close.py ledger-init`). Neither exists at the planning base.
- The coordinator commits this package and prepares its wave only with no other wave, close-round or protected owner in flight, and no commit lands between the wave's cut and its close.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`, and this planning run's environment carries that session id (`CLAUDE_CODE_SESSION_ID`). A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act, or runs the agent natively at its tier.
- **`learn-project`'s budget.** The two cards may grow `references/canonical-layout.md` to 3,520 B at most (deviation 1). The trimmed stand-in reaches 3,500 B, 21 B under the bound. If the writer's wording cannot fit, the repair is shorter text in this round's own paragraph, clause or sentence, never a citation made conditional and never an edit of `LEARN_PROJECT_INVOCATION_BUDGET`. A raise is Mateusz's decision, recorded with its measurement, as the test's message requires.
- **`review-cycle/SKILL.md`'s payload headroom.** After the row it leaves 239 B under the 48,000 B target, below the 500 B floor that `skill_payload_budget.py` reports for the largest skill. The tool exits 0 and names only `impl-guide`, 47 B under the target, as at the planning base. The next card that grows `review-cycle/SKILL.md` needs a byte-neutral trim beside it, or Mateusz's decision on the target. This round needs neither.
- If an integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
- At the baseline the slowest modules of the whole-tree gate on this host were `tests.test_terminal_owner` (184.8 s), `tests.test_round_close_outcome_recovery_2` (174.2 s) and `tests.test_round_close_2` (165.4 s), at `jobs` 18. They run against the 1,800 s module bound. A timeout or error under load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the one 16.12.38 release step (`G-162`, `G-175`), after every card is verified and `CLAUDE.md`'s readers run. No card adds a skill, so `./install.sh` links nothing new.
- Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. Its `flat/` folder holds this guide's planning evidence, the source's stand-in and the six mutants the verifier re-runs.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 60 refs `finding_guard.py open` lists at the planning base;
- P1, not promoted (`G-372` (14)): a `--root` Git mode for the tool;
- moving any file of a target, a writer refusal, a stack name, URL or role word in the reference, an `IV-nn` for a G-316-correct placement, and any change to G-314's severity rule;
- `references/worker-execution-protocol.md`, `references/convention-fit.md`, `learn-project/SKILL.md`, `kickstart/SKILL.md`, `impl-guide/SKILL.md`, any family ceiling, the payload target and `LEARN_PROJECT_INVOCATION_BUDGET`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261128-2007-flat-role-directories.md#OP-01` | A review that applies the layout rule reaches `references/canonical-layout.md` through `references/convention-fit.md` `## Inputs` (`E-08`). Its `## Reading` now pipes the census's `git ls-files` into `tools/layout_census.py`, judges each listed role directory, and its `## Recording` proposes the grouping. The tool reads paths on stdin and prints JSON, and `review-cycle/SKILL.md`'s step table claims it. IMPL-1, Agent 1 | `OP-01`'s reading over the tool's JSON and the reference; IMPL-1's lead; `tests/test_layout_census.py` | Orchestrator integration owner |
| `docs/audits/operator-findings-20261128-2007-flat-role-directories.md#OP-02` | A writer reaches the same reference through `references/worker-execution-protocol.md` `### Step 4: Implement` item 1 and convention fit's `## Inputs`, with 0 B added to either (`E-08`). The G-316 sentence's clause tells it to run the tool with its new file included and record the tool's line under `## Deviations from plan`. IMPL-2, Agent 1 | `OP-02`'s reading over the tool's JSON with and without the new file, and the clause; IMPL-2's lead | Orchestrator integration owner |

The production callers are instruction text a session reads, and the tool a session runs on a tree's path list. The cards' readings run the tool on synthetic path lists and read that text. A real review proposing a grouping, and a real writer recording the deviation, happen at the next whole-tree review and the next delivery after the release, and they are not exercised inside the cycle (the source's note under `## Expected effects`). No test or reading opens another repository.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A read-only layout CLI that reads repository paths on stdin, as `git ls-files` prints them, runs no Git, imports nothing from the toolkit and prints one JSON object of flat directories by named triggers | IMPL-1 | `tools/layout_census.py`, `tests/test_layout_census.py` | IMPL-1 (`references/canonical-layout.md` `## Reading`), IMPL-2 (the writer's clause and the crossing tests) |

**Note:** IMPL-1 creates the tool and its module in Agent 1, before IMPL-2 extends them.

## Cards

### IMPL-1: `tools/layout_census.py` lists a directory whose direct files are flat by the size trigger (20 or more, no subdirectory) or the name-key trigger, `references/canonical-layout.md` judges a listed role directory and proposes its grouping, and the step table claims the tool

**Source:** `docs/audits/operator-findings-20261128-2007-flat-role-directories.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — flat role directories
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6045 tests in 207.3s across 123 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `44ff90e3112716dbcff7aa23617443b71f2a803a` on this host by the 16.12.37 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_continuous_mode_contract` 0.8 s (56 tests), `tests.test_project_context_contract` 0.6 s (23 tests), `tests.test_skill_payload_budget` 0.4 s (31 tests), `tests.test_context_budget_rerecord` 29.6 s (28 tests), `tests.test_skill_behaviour` 10.4 s (293 tests), `tests.test_lightweight_contract` 11.8 s (130 tests), `tests.test_runtime_execution_contract` 7.8 s (316 tests), `tests.test_falsifiable_card_contract` 4.5 s (210 tests), `tests.test_finding_guard` 39.3 s (178 tests), `tests.test_lifecycle_gate_dispatch` 39.0 s (120 tests), `tests.test_concurrent_test_run` 2.2 s (54 tests); `tests.test_layout_census` unmeasured, new. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

`references/canonical-layout.md` `## Reading` censuses top-level source directories only. Nothing reads the files inside one role directory, so a hundred views side by side in one `views/` directory are never a departure unless the shared-versus-feature question already has no single answer (`E-04`, `B-01`). D4-A extends the reading one level below a role directory, D5-A adds a size trigger at 20 direct files and no subdirectory, and D6-A drops role words before keying file names (`G-371`). No existing tool suffices: the toolkit's censuses read lifecycle documents, Git processes or skills, and none groups the files of one source directory by name, so a new standalone CLI under `tools/` is the smallest owner. Its rules live in the tool and are stated in words in the reference, which names no stack, URL or role word (`G-372` (12)). The source's stand-in shows both readings discriminate, and six one-change mutants falsify them (`E-11`, `E-12`).

#### Reading at guide time

`docs/audits/operator-findings-20261128-2007-flat-role-directories.md#OP-01` — Read how: `python3 -c "import os,sys,json,subprocess;p='tools/layout_census.py';F=['booking','hotel','search','payment','profile','review','offer','map','login','cart'];R=['list','detail','edit','card','header','footer','empty','error','loading','summary'];W=['avatar','badge','banner','checkbox','chip','dialog','divider','dropdown','icon','loader','menu','modal','rating'];U=lambda n:['lib/views/%s%s_view.dart'%(chr(97+i//26),chr(97+i%26)) for i in range(n)];X={'flat':['lib/views/%s_%s_view.dart'%(f,r) for f in F for r in R],'grouped':['lib/views/%s/%s_%s_view.dart'%(f,f,r) for f in F for r in R],'small':['lib/views/%s_%s_view.dart'%(f,r) for f,r in (('booking','list'),('booking','detail'),('booking','edit'),('hotel','list'),('hotel','detail'))],'one_feature':['lib/views/booking_step%d_view.dart'%i for i in range(1,20)],'shared':['lib/widgets/%s_widget.dart'%w for w in W]+['lib/widgets/%s.dart'%n for n in ('app_bar','app_card','app_button','date_picker','date_range','date_label')],'no_prefix':['lib/views/view%d.dart'%i for i in range(1,20)],'unique_25':U(25),'unique_19':U(19),'unique_25_subdir':U(25)+['lib/views/shared/divider.dart'],'widget_prefix':['lib/widgets/widget_%s_%s.dart'%(f,r) for f in ('booking','hotel') for r in ('card','list','header')],'role_only':['lib/views/booking_%s_view.dart'%r for r in ('list','detail','edit')]+['lib/views/view.dart','lib/views/view.g.dart','lib/views/view.freezed.dart']};r=lambda P:[d['directory']+':'+'+'.join(d['triggers']) for d in json.loads(subprocess.run([sys.executable,p],input=chr(10).join(P),capture_output=True,text=True,check=True).stdout)['flat']] if os.path.isfile(p) else 'absent';H='Reading';t=open('references/canonical-layout.md',encoding='utf-8').read();s=t.find(chr(10)+'## '+H+chr(10));e=t.find(chr(10)+'## ',s+1);e=len(t) if e<0 else e;print({**{k:r(v) for k,v in X.items()},'cited':s>=0 and 'tools/layout_census.py' in t[s:e]})"` — from the toolkit root; the eleven fixture values are exact structural readings of the tool's JSON (`json.loads`, key `flat`, each entry's `directory` and `triggers`); proxy: `cited` reads `tools/layout_census.py` as a substring of the text from the `## Reading` heading to the next `## ` heading, located with `str.find`; negative control: the same command with `H='Recording'` in place of `H='Reading'` → `'cited': False`, exit 0, at `0b3dd2ea` and on the stand-in (E-11); falsifiability: each of the six mutants of E-12 → at least one fixture value differs from the passing value; positive control: the stand-in of E-11 → {'flat': ['lib/views:keys+size'], 'grouped': [], 'small': [], 'one_feature': [], 'shared': [], 'no_prefix': [], 'unique_25': ['lib/views:size'], 'unique_19': [], 'unique_25_subdir': [], 'widget_prefix': ['lib/widgets:keys'], 'role_only': [], 'cited': True}

Value at emission: {'flat': 'absent', 'grouped': 'absent', 'small': 'absent', 'one_feature': 'absent', 'shared': 'absent', 'no_prefix': 'absent', 'unique_25': 'absent', 'unique_19': 'absent', 'unique_25_subdir': 'absent', 'widget_prefix': 'absent', 'role_only': 'absent', 'cited': False} at `0b3dd2ea`; after this finding: {'flat': ['lib/views:keys+size'], 'grouped': [], 'small': [], 'one_feature': [], 'shared': [], 'no_prefix': [], 'unique_25': ['lib/views:size'], 'unique_19': [], 'unique_25_subdir': [], 'widget_prefix': ['lib/widgets:keys'], 'role_only': [], 'cited': True}

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead reads the half the cell does not reach, and the final close runs it too:

`tools/layout_census.py` — From the repository root run `python3 -c "import ast,os,re,sys,json,subprocess,importlib.util as u;p='tools/layout_census.py';H='## Reading';t=open('references/canonical-layout.md',encoding='utf-8').read();s=t.find(chr(10)+H+chr(10));e=t.find(chr(10)+'## ',s+1);e=len(t) if e<0 else e;g=t[t.find(chr(10)+'## Recording'):];c=open('review-cycle/SKILL.md',encoding='utf-8').read().split(chr(10));o={'tool':os.path.isfile(p),'recording':any('judgment' in l and 'name key' in l for l in g.split(chr(10))),'rows':sum(l.startswith('| ') and 'tools/layout_census.py' in l for l in c)};m=(lambda S:(S.loader.exec_module(M:=u.module_from_spec(S)),M)[1])(u.spec_from_file_location('lc',p)) if o['tool'] else None;N=['widget_booking_card.dart','booking_screen.dart','ScreenBooking.kt','BookingListFragment.kt','booking-list.component.ts','booking_view_model.dart','screen.dart','view12.dart','.gitignore'];W=['lib/widgets/widget_%s_%s.dart'%(f,r) for f in ('booking','hotel') for r in ('card','list','header')];o.update({'name_keys':[m.name_key(n) for n in N],'size_constant':m.SIZE_TRIGGER_FILES,'role_words':sorted(m.ROLE_WORDS),'entry':json.loads(subprocess.run([sys.executable,p],input=chr(10).join(W),capture_output=True,text=True,check=True).stdout)['flat'],'forbidden_imports':sorted({(a.module if isinstance(a,ast.ImportFrom) else n.name).split('.')[0] for a in ast.walk(ast.parse(open(p,encoding='utf-8').read())) if isinstance(a,(ast.Import,ast.ImportFrom)) for n in a.names}&{'subprocess','tools','references','tests'}),'reading_role_words':sorted(w for w in m.ROLE_WORDS if re.search(r'(?i)\b'+w+r'\b',t[s:e]))} if m else {});print(o)"`. It prints whether the tool exists, whether a line of `## Recording` names both `judgment` and `name key`, and how many step-table rows of `review-cycle/SKILL.md` name the tool. With the tool present it also prints `name_key` over `E-11`'s nine names, `SIZE_TRIGGER_FILES`, the sorted `ROLE_WORDS`, the whole JSON `flat` list for the six `widget_{booking,hotel}_{card,list,header}.dart` files, the tool's imports among `subprocess`, `tools`, `references` and `tests`, and the role words that occur as whole words in `## Reading`. proxy: the `## Reading` section located from its heading to the next `## ` with `str.find`, each role word as a case-insensitive whole-word regex over it, `judgment` and `name key` as substrings of one `## Recording` line, and the tool path as a substring of a table row; negative control: the same command with `H='## The rule'` in place of `H='## Reading'` (`plan/leads/L1-neg.cmd`), a section that names "the page URL" → `'reading_role_words': ['page']` on the stand-in.

Re-run at the planning base `9f07f7eb`:
- the cell's command prints its emission value, exit 0, and its negative control `'cited': False`;
- on the stand-in `pplan` the cell prints `{'flat': ['lib/views:keys+size'], 'grouped': [], 'small': [], 'one_feature': [], 'shared': [], 'no_prefix': [], 'unique_25': ['lib/views:size'], 'unique_19': [], 'unique_25_subdir': [], 'widget_prefix': ['lib/widgets:keys'], 'role_only': [], 'cited': True}`, the source's positive-control value, and its negative control `'cited': False`;
- the lead prints `{'tool': False, 'recording': False, 'rows': 0}` at the planning base, and on the stand-in `{'tool': True, 'recording': True, 'rows': 1, 'name_keys': ['booking', 'booking', 'booking', 'booking', 'booking', 'booking', None, None, None], 'size_constant': 20, 'role_words': ['activity', 'component', 'container', 'controller', 'fragment', 'model', 'page', 'presenter', 'screen', 'test', 'view', 'widget'], 'entry': [{'direct_files': 6, 'directory': 'lib/widgets', 'features': {'booking': 3, 'hotel': 3}, 'triggers': ['keys'], 'unkeyed': 0}], 'forbidden_imports': [], 'reading_role_words': []}`. Its negative control prints `'reading_role_words': ['page']` on the stand-in;
- `python3 tools/skill_payload_budget.py` exits 0 and lists `review-cycle` at 47,640 B at the planning base and 47,761 B on the stand-in.

#### What to do

1. **`tools/layout_census.py`**, a standalone CLI:
   - it reads repository-relative paths on stdin, one per line as `git ls-files` prints them, ignoring blank lines, and prints one JSON object `{"flat": [...]}` sorted by directory. Each entry carries `directory`, `direct_files`, `triggers` (`keys`, `size`, in that order), `features` (key → count) and `unkeyed`. A direct file of a directory is a path whose parent is that directory; the repository root is `.`;
   - it runs no Git and no subprocess, imports nothing from `tools`, `references` or `tests`, and writes nothing. It needs no script-mode `sys.path` preamble for that reason (`CLAUDE.md`, the script-mode rule);
   - **size trigger:** 20 or more direct files and no subdirectory, meaning no tracked path runs through a child directory of it, whatever the names. The 20 is the named constant `SIZE_TRIGGER_FILES`, with a comment citing D5-A (G-371) (`G-372` (8));
   - **keys trigger:** at least two feature keys, each on three or more direct files, whose files together are at least half of the direct files. Name each number as a constant: the three with a comment citing `references/worker-execution-protocol.md` `### Step 3`'s "3+ occurrences", the two as "several", and the half as the `G-372` (5) coordinator default (`G-372` (3) to (6));
   - **`name_key(basename)`:** the stem before the first dot, split at `_`, `-`, case changes and letter/digit boundaries, lowercased. The words of `ROLE_WORDS` are then dropped repeatedly from both ends, and the key is the first non-numeric word left, or `None`. `ROLE_WORDS` holds exactly C-05's twelve words, `screen`, `page`, `view`, `widget`, `component`, `fragment`, `activity`, `controller`, `presenter`, `model`, `container` and `test`, with a comment stating its source, common role suffixes and prefixes (D6-A, `G-372` (7)). The list lives in this file only;
   - below six direct files neither trigger fires. That floor is derived from the two rules, and needs no constant of its own (`G-372` (6)).
2. **`tests/test_layout_census.py`.** Every test builds synthetic path lists in memory and reads no repository. Call the tool in process, so the `tools/*` coverage floor reads the module, and compare exact values with `assertEqual`. Pin each case the source lists, with the expected `directory:triggers` values of `#### Definition of Done`:
   - 100 flat views of ten features (`lib/views:keys+size`), and the same views one directory per feature (none);
   - five views of keys `booking` ×3 and `hotel` ×2, below the floor (none); 19 `booking_step{n}_view.dart` (none); 19 shared widgets, 13 distinct `{name}_widget.dart` plus `app_*` ×3 and `date_*` ×3 (none); 19 `view{n}.dart` (none);
   - 25 uniquely named `{aa..}_view.dart` (`lib/views:size`), 19 of them (none), and the 25 plus `lib/views/shared/divider.dart` (none);
   - six `widget_{booking,hotel}_{card,list,header}.dart` (`lib/widgets:keys`, features `booking` 3 and `hotel` 3);
   - three `booking_*_view.dart` beside `view.dart`, `view.g.dart` and `view.freezed.dart` (none);
   - `name_key` on each of `E-11`'s nine names;
   - one real subprocess that runs the tool by its path in script mode, with the repository root filtered out of `PYTHONPATH`, and reads its JSON.
3. **`references/canonical-layout.md` `## Reading`:** one paragraph before the dependency-direction line. It names `tools/layout_census.py` and the pipe from the census's `git ls-files`, and states both triggers in words: twenty as D5-A, the keys count as `references/worker-execution-protocol.md` `### Step 3`'s, the role words only as "the tool's role words". It judges a listed role directory against the maintainer's rule, else the declared structure, else lists it in the missing declaration's finding (`C-06`). It names no stack, URL or role word. Leave the G-316 sentence to IMPL-2.
4. **`references/canonical-layout.md` `## Recording`:** one sentence before its last: for a listed directory, propose one subdirectory per name key the tool lists, and a grouping by judgment for its unkeyed files, recorded as judgment. Keep G-314's severity sentence and the last sentence as they are.
5. **Size.** Together with IMPL-2's clause the reference may grow by at most 1,070 B, to 3,520 B (deviation 1). Write the paragraph and the sentence short enough that IMPL-2's clause still fits; the trimmed stand-in's paragraph and sentence take about 816 B and its clause 234 B.
6. **`review-cycle/SKILL.md` `## Which tool performs each step of a round`:** one row claiming `<resolved-toolkit>/tools/layout_census.py`, for reading flat role directories in a layout reading or for a writer's new file. Add no other byte.

Reuse:
- a standalone stdlib CLI with no preamble: `grep -L 'from tools\|from references\|import tools' tools/*.py` → hit, several; the source's stand-in `standin2/tools/layout_census.py` (2,922 B, `E-11`) is evidence a writer may read;
- the trimmed reference `plan/standin/references/canonical-layout.md` and the stand-in module `plan/standin/test_layout_census.py`, both evidence;
- the script-mode test with the root filtered from `PYTHONPATH`: `grep -n 'PYTHONPATH' tests/test_pr_export.py` → hit, line 716.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `references/canonical-layout.md`, `review-cycle/SKILL.md`
- New files: `tools/layout_census.py`, `tests/test_layout_census.py`
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints at the round's result commit exactly `{'flat': ['lib/views:keys+size'], 'grouped': [], 'small': [], 'one_feature': [], 'shared': [], 'no_prefix': [], 'unique_25': ['lib/views:size'], 'unique_19': [], 'unique_25_subdir': [], 'widget_prefix': ['lib/widgets:keys'], 'role_only': [], 'cited': True}`, where the planning base prints its emission value. Its negative control prints `'cited': False`.
- [ ] The lead prints at the round's result commit `'tool': True`, `'recording': True`, `'rows': 1`, `'name_keys': ['booking', 'booking', 'booking', 'booking', 'booking', 'booking', None, None, None]`, `'size_constant': 20`, `'role_words': ['activity', 'component', 'container', 'controller', 'fragment', 'model', 'page', 'presenter', 'screen', 'test', 'view', 'widget']`, `'entry': [{'direct_files': 6, 'directory': 'lib/widgets', 'features': {'booking': 3, 'hotel': 3}, 'triggers': ['keys'], 'unkeyed': 0}]`, `'forbidden_imports': []` and `'reading_role_words': []`, where the planning base prints `{'tool': False, 'recording': False, 'rows': 0}`. Its negative control prints `'reading_role_words': ['page']`.
- [ ] `python3 -m unittest tests.test_layout_census` passes, and pins every case of `#### What to do` item 2 by exact value.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 at the round's result commit with `review-cycle` at most 48,000 B, where the planning base reads 47,640 B, and `TARGET_EXEMPTIONS` empty.
- [ ] `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at the round's result commit, and the `CLAUDE.md` context one-liner prints `[]` for `references/canonical-layout.md`.
- [ ] `python3 -m ruff format --check tools/layout_census.py tests/test_layout_census.py`, `python3 -m ruff check tools/layout_census.py tests/test_layout_census.py` and `python3 -m mypy` exit 0, and in the run of record `python3 -m coverage report --include='tools/*' --fail-under=83` exits 0.
- [ ] The whole-tree readers measured to open the card's files pass at the round's result commit:
  - `tests.test_artifact_roots`: `ArtifactRootWriterContractTests`;
  - `tests.test_concurrent_test_run`: `TimingLogTests`;
  - `tests.test_context_budget_rerecord`: `ContextBudgetRerecordTests`;
  - `tests.test_continuous_mode_contract`: `OperatorGateCompositionTests`, `ProgressStatusDisplayTests`, `SkillPointerTests`, `StepOwnershipTests`;
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests`, `LifecycleGlobSelectorSweepTests`, `RoutingPolicyProbeContractTests`, `TestCommandOutputReadingTests`;
  - `tests.test_finding_guard`: `AttemptedCardSubsetHistoryTests`, `FindingGuardTests`;
  - `tests.test_finding_prefix_census`: `FindingPrefixCensusTests`;
  - `tests.test_full_measurements_contract`: `AcceptanceSweepOwnershipTests`, `ExplicitLaunchSelectorTests`, `RoundBoundAmendmentTests`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests`, `MisdeclaredCorpusSweepTests`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests`, `IndependentMeasurementRoutingTests`, `MechanicalTerminalAttestationTests`;
  - `tests.test_guide_me_contract`: `GuideMeContractTests`;
  - `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`, `InstalledToolkitRecipeSweepTests`;
  - `tests.test_lightweight_contract`: `AllowlistContractTests`, `LifecycleFixtureRoleTests`, `LightweightContractTests`, `ProseAssertionSubjectTests`, `RepeatableArtifactTests`, `TriageVerdictDecayContractTests`;
  - `tests.test_probe_runner`: `NodeTestInventoryTests`;
  - `tests.test_project_context_contract`: `LearnProjectFanoutContractTests`;
  - `tests.test_protected_runtime_record`: `ProtectedRuntimeRecordTests`;
  - `tests.test_prototype_delivery_handoff_contract`: `ActiveMergeProjectionContractTests`;
  - `tests.test_report_content_contract_2`: `IterationLedgerContractTests`, `LandedDecisionContractTests`, `ReviewCycleTerminationContractTests`, `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_change_brief_contract`: `HandoverExclusionContractTests`, `ReviewCycleChangeBriefContractTests`, `ReviewCycleRoutingConsumptionTests`, `ReviewCycleSchedulingContractTests`, `SourceAuthoringJudgmentRoutingTests`;
  - `tests.test_review_cycle_phase_contract`: `ContractShapeTests`, `CycleAContinuationDocumentationTests`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`, `JudgmentRoutingContractTests`, `ManagedProbeWorkspaceContractTests`, `RuntimeExecutionContractTests`;
  - `tests.test_skill_behaviour`: `AgentBriefBoundaryTests`, `AgentRecoveryBriefTests`, `ContextCostTests`, `DetachedLaunchBoundaryTests`, `HandoverIntentPrecedenceTests`, `PhaseOrderingInstructionsTests`, `ReMeasurementBranchTests`, `ReMeasurementScopeGuardTests`, `ReadOnlyAgentClassTests`, `ReferenceClassificationPinTests`, `ReviewClusterCoverageTests`, `ReviewCycleSeverityMappingCitationTests`, `RuntimeActionConsumerTests`, `RuntimeExecutionBriefTests`, `StandaloneMandatedGateRuleTests`, `TerminalBlockOperatorRoutingTests`, `UntrustedContentWiringTests`, `WholeBlockReuseBehaviourTests`;
  - `tests.test_skill_payload_budget`: `HeadroomRuleTests`, `SkillDiscoveryCompletenessTests`, `SkillPayloadBudgetTests`, `TargetExemptionTests`;
  - `tests.test_tests_review_contract`: `TestsReviewFlakeLensTests`, `TestsReviewLaneLensTests`;
  - `tests.test_version_consistency`: `VersionConsistencyTests`;
- [ ] The corpus sweeps whose live subject holds the card's files pass at the round's result commit:
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests.test_every_gate_document_states_what_its_coverage_floors_cannot_see`, `CoverageFloorLimitTests.test_no_documented_coverage_floor_includes_a_test_path`, `CoverageFloorLimitTests.test_the_limit_is_stated_outside_the_mirrored_block`;
  - `tests.test_finding_guard`: `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests.test_the_rule_has_exactly_one_home`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`, `LightweightContractTests.test_active_skills_do_not_reference_removed_runtime`, `LightweightContractTests.test_all_literal_markdown_references_exist`, `LightweightContractTests.test_every_reference_citation_inside_a_reference_resolves`, `LightweightContractTests.test_every_reference_is_cited_by_an_active_instruction`, `LightweightContractTests.test_every_skill_has_frontmatter_and_shared_reference_link`, `LightweightContractTests.test_no_skill_commits_through_a_plain_git_commit`, `RepeatableArtifactTests.test_no_active_instruction_mints_a_name_from_its_predecessor`, `RepeatableArtifactTests.test_no_active_instruction_names_a_fixed_output_path`;
  - `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests.test_the_effort_rule_has_exactly_one_home`, `ExecutionPlanTierTests.test_the_uplift_rule_has_exactly_one_home`, `ManagedProbeWorkspaceContractTests.test_active_instructions_expose_no_lower_level_probe_route`, `ManagedProbeWorkspaceContractTests.test_every_documented_managed_route_uses_the_fixed_grammar`, `ManagedProbeWorkspaceContractTests.test_no_active_instruction_contains_an_executable_clone_route`, `RuntimeExecutionContractTests.test_every_admission_mandating_skill_requires_a_launched_sub_agent`;
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- A directory of 19 uniquely named files is not listed and the same directory with a twentieth is listed `size`: the size trigger is "20 or more", never "more than 20".
- A role directory with a per-feature subdirectory holding 25 files is not listed by size at the parent: `unique_25_subdir` prints `[]`, which `neg2subdir` turns into `['lib/views:size']`.
- A stem made only of role words has no key: `view.dart`, `view.g.dart` and `view.freezed.dart` key `None`, so `role_only` prints `[]`, which `neg2roleself` lists.
- Two small name families among 13 distinct names are not listed: the keyed files are 6 of 19, under half, so `shared` prints `[]`, which `neg2share` lists.
- A `widget_`-prefixed name keys on its next word: `widget_booking_card.dart` keys `booking`, which `neg2norole` turns into `widget`.
- An empty stdin prints `{"flat": []}` and exits 0.
- Not testable inside the cycle, and why: whether a reviewer's role judgment of a listed directory and its grouping proposal read well on a real tree (A-01), which is the next whole-tree review's evidence.

#### Test scenarios
- **Unit:** the eleven fixtures of `OP-01`'s reading return exactly its passing values; each of `E-12`'s six mutants, in place of the tool, fails at least one test of the module.
- **Unit:** `name_key` returns `booking` for `widget_booking_card.dart`, `booking_screen.dart`, `ScreenBooking.kt`, `BookingListFragment.kt`, `booking-list.component.ts` and `booking_view_model.dart`, and `None` for `screen.dart`, `view12.dart` and `.gitignore`; an empty `ROLE_WORDS` fails the first.
- **Integration:** the tool, run as a subprocess by its path with the repository root out of `PYTHONPATH`, prints the 25-file fixture's `lib/views` entry; a tool importing `tools.` would exit 1 there.
- **Integration:** `StepOwnershipTests` passes with the row and fails without it, naming `tools/layout_census.py`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2

### IMPL-2: a writer adding a file to a directory the tool lists by either trigger, with the new file included, still uses its card's path and records the tool's line under `## Deviations from plan`, and the two crossings are pinned

**Source:** `docs/audits/operator-findings-20261128-2007-flat-role-directories.md#OP-02`
**Severity/Priority:** low
**Workstream:** A — flat role directories
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6045 tests in 207.3s across 123 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `44ff90e3112716dbcff7aa23617443b71f2a803a` on this host by the 16.12.37 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_project_context_contract` 0.6 s (23 tests), `tests.test_lightweight_contract` 11.8 s (130 tests), `tests.test_skill_behaviour` 10.4 s (293 tests), `tests.test_runtime_execution_contract` 7.8 s (316 tests), `tests.test_falsifiable_card_contract` 4.5 s (210 tests), `tests.test_finding_guard` 39.3 s (178 tests), `tests.test_lifecycle_gate_dispatch` 39.0 s (120 tests); `tests.test_layout_census` unmeasured, new. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

A writer adding a file places it where the host already keeps that role (G-316, `E-06`) and never reorganizes (`E-07`). So view 101 joins a flat directory silently, including the commit whose new file first brings a directory to either trigger (`B-03`, `B-07`). The source keeps G-316's placement and adds one clause: the writer runs the tool with its new file included and records the tool's line for that directory as a deviation, never refusing the card (`C-03`, `G-372` (11)). The writer already reaches the reference through the worker protocol's Step 4 item 1 and convention fit's `## Inputs` (`E-08`), so neither of those files changes. The reference's combined size is bounded by `learn-project`'s budget (deviation 1), and this card is the last to write the reference, so its lead reads the combined figure.

#### Reading at guide time

`docs/audits/operator-findings-20261128-2007-flat-role-directories.md#OP-02` — Read how: `python3 -c "import os,sys,json,subprocess;p='tools/layout_census.py';S=['lib/views/%s_%s_view.dart'%(f,r) for f,r in (('booking','list'),('booking','detail'),('booking','edit'),('hotel','list'),('hotel','detail'))];U=['lib/views/%s%s_view.dart'%(chr(97+i//26),chr(97+i%26)) for i in range(19)];r=lambda P:[d['directory']+':'+'+'.join(d['triggers']) for d in json.loads(subprocess.run([sys.executable,p],input=chr(10).join(P),capture_output=True,text=True,check=True).stdout)['flat']] if os.path.isfile(p) else 'absent';H='Reading';t=open('references/canonical-layout.md',encoding='utf-8').read();s=t.find(chr(10)+'## '+H+chr(10));e=t.find(chr(10)+'## ',s+1);e=len(t) if e<0 else e;print({'keys_without':r(S),'keys_with_new_file':r(S+['lib/views/hotel_edit_view.dart']),'size_without':r(U),'size_with_new_file':r(U+['lib/views/zz_view.dart']),'clause':s>=0 and any('Deviations from plan' in l and 'references/worker-execution-protocol.md' in l and 'either trigger' in l for l in t[s:e].split(chr(10)))})"` — from the toolkit root; the four directory values are exact structural readings of the tool's JSON; proxy: `clause` reads the three strings as substrings of one line between the `## Reading` heading and the next `## ` heading, located with `str.find`; negative control: the same command with `H='The rule'` in place of `H='Reading'` → `'clause': False`, exit 0, at `0b3dd2ea` and on the stand-in (E-11); falsifiability: mutant `neg2nosize` → `'size_with_new_file': []`, mutant `neg2size` → `'size_without': ['lib/views:size']` (E-12); positive control: the stand-in of E-11 → {'keys_without': [], 'keys_with_new_file': ['lib/views:keys'], 'size_without': [], 'size_with_new_file': ['lib/views:size'], 'clause': True}

Value at emission: {'keys_without': 'absent', 'keys_with_new_file': 'absent', 'size_without': 'absent', 'size_with_new_file': 'absent', 'clause': False} at `0b3dd2ea`; after this finding: {'keys_without': [], 'keys_with_new_file': ['lib/views:keys'], 'size_without': [], 'size_with_new_file': ['lib/views:size'], 'clause': True}

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead reads the half the cell does not reach, and the final close runs it too:

`references/canonical-layout.md` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes;print({**{p:len(open(p,'rb').read()) for p in ('references/worker-execution-protocol.md','references/convention-fit.md','references/canonical-layout.md')},'learn_project_bytes':invocation_bytes('learn-project')})"`. It prints the byte counts of `references/worker-execution-protocol.md`, `references/convention-fit.md` and `references/canonical-layout.md`, and `learn-project`'s invocation bytes through `tests.test_skill_behaviour.invocation_bytes`, the reader `LearnProjectFanoutContractTests` compares with 68,000 B. It is an exact structural reading, `len` of each file's bytes and the reader's own integer, so it declares no proxy.

Re-run at the planning base `9f07f7eb`:
- the cell's command prints its emission value, exit 0, and its negative control `'clause': False`;
- on the stand-in `pplan` the cell prints `{'keys_without': [], 'keys_with_new_file': ['lib/views:keys'], 'size_without': [], 'size_with_new_file': ['lib/views:size'], 'clause': True}`, the source's positive-control value, and its negative control `'clause': False`;
- the lead prints `{'references/worker-execution-protocol.md': 28834, 'references/convention-fit.md': 5260, 'references/canonical-layout.md': 2450, 'learn_project_bytes': 66929}` at the planning base and `{'references/worker-execution-protocol.md': 28834, 'references/convention-fit.md': 5260, 'references/canonical-layout.md': 3500, 'learn_project_bytes': 67979}` on the stand-in. On the source's own stand-in the reference reads 3,854 B and `learn-project` 68,333 B (`plan/runs/census-A.log`).

#### What to do

1. **`references/canonical-layout.md` `## Reading`, the G-316 sentence.** Add one clause on the same line: when the tool lists that place by either trigger with the new file included, the writer still uses its card's path, moves nothing, and records the tool's line for that directory under `## Deviations from plan` (`references/worker-execution-protocol.md`). Name `Deviations from plan`, that path and the words `either trigger` on that one line. It never tells the writer to refuse the card or to append silently (`C-03`).
2. **`tests/test_layout_census.py`,** in IMPL-1's module, the two crossings by exact value:
   - five views of keys `booking` ×3 and `hotel` ×2 are not listed, and with `lib/views/hotel_edit_view.dart` added the directory is listed `lib/views:keys`;
   - 19 uniquely named views are not listed, and with `lib/views/zz_view.dart` added the directory is listed `lib/views:size`.
3. **`tools/layout_census.py`** is read with the writer's new file included, as a path in its input. Change it only if a crossing test exposes a defect of IMPL-1's tool, and record that change as a deviation.
4. Keep `references/worker-execution-protocol.md` and `references/convention-fit.md` byte-identical (`G-372` (12)).

Reuse:
- the protocol's existing section: `grep -n 'Deviations from plan' references/worker-execution-protocol.md` → hit, line 322;
- the trimmed stand-in clause in `plan/standin/references/canonical-layout.md`, 234 B, evidence a writer may read.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `references/canonical-layout.md`, `tools/layout_census.py`, `tests/test_layout_census.py`
- Dependencies: none

#### Definition of Done
- [ ] `OP-02`'s reading prints at the round's result commit exactly `{'keys_without': [], 'keys_with_new_file': ['lib/views:keys'], 'size_without': [], 'size_with_new_file': ['lib/views:size'], 'clause': True}`, where the planning base prints its emission value. Its negative control prints `'clause': False`.
- [ ] The lead prints at the round's result commit `'references/worker-execution-protocol.md': 28834` and `'references/convention-fit.md': 5260`, as at the planning base, `'references/canonical-layout.md'` at most 3,520, and `'learn_project_bytes'` below 68,000, where the planning base prints 2,450 and 66,929.
- [ ] `tests.test_project_context_contract.LearnProjectFanoutContractTests.test_frontmatter_description_and_memory_budget_are_unchanged` passes at the round's result commit, and `LEARN_PROJECT_INVOCATION_BUDGET` still reads `68_000`.
- [ ] Between the round's wave base, which `close-round` records as `base`, and its result commit, `git diff --stat <base> <result> -- references/worker-execution-protocol.md references/convention-fit.md tests/test_project_context_contract.py` prints nothing.
- [ ] The line of `## Reading` that names `Deviations from plan`, `references/worker-execution-protocol.md` and `either trigger` is the G-316 sentence's line, the one naming `(G-316)`.
- [ ] `python3 -m unittest tests.test_layout_census` passes with both crossings pinned: each pair of assertions compares the value without and with the new file.
- [ ] The whole-tree readers measured to open the card's files pass at the round's result commit:
  - `tests.test_concurrent_test_run`: `TimingLogTests`;
  - `tests.test_context_budget_rerecord`: `ContextBudgetRerecordTests`;
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests`, `LifecycleGlobSelectorSweepTests`;
  - `tests.test_finding_guard`: `AttemptedCardSubsetHistoryTests`, `FindingGuardTests`;
  - `tests.test_finding_prefix_census`: `FindingPrefixCensusTests`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests`, `MisdeclaredCorpusSweepTests`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests`;
  - `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`, `InstalledToolkitRecipeSweepTests`;
  - `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests`, `LightweightContractTests`, `ProseAssertionSubjectTests`, `RepeatableArtifactTests`;
  - `tests.test_probe_runner`: `NodeTestInventoryTests`;
  - `tests.test_project_context_contract`: `LearnProjectFanoutContractTests`;
  - `tests.test_protected_runtime_record`: `ProtectedRuntimeRecordTests`;
  - `tests.test_report_content_contract_2`: `LandedDecisionContractTests`, `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`, `ManagedProbeWorkspaceContractTests`, `RuntimeExecutionContractTests`;
  - `tests.test_skill_behaviour`: `DetachedLaunchBoundaryTests`, `ReadOnlyAgentClassTests`, `RuntimeActionConsumerTests`, `StandaloneMandatedGateRuleTests`;
  - `tests.test_tests_review_contract`: `TestsReviewFlakeLensTests`, `TestsReviewLaneLensTests`;
  - `tests.test_version_consistency`: `VersionConsistencyTests`;
- [ ] The corpus sweeps whose live subject holds the card's files pass at the round's result commit:
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests.test_every_gate_document_states_what_its_coverage_floors_cannot_see`, `CoverageFloorLimitTests.test_no_documented_coverage_floor_includes_a_test_path`, `CoverageFloorLimitTests.test_the_limit_is_stated_outside_the_mirrored_block`;
  - `tests.test_finding_guard`: `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests.test_the_rule_has_exactly_one_home`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`, `LightweightContractTests.test_every_reference_citation_inside_a_reference_resolves`, `LightweightContractTests.test_every_reference_is_cited_by_an_active_instruction`, `RepeatableArtifactTests.test_no_active_instruction_mints_a_name_from_its_predecessor`, `RepeatableArtifactTests.test_no_active_instruction_names_a_fixed_output_path`;
  - `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests.test_the_effort_rule_has_exactly_one_home`, `ExecutionPlanTierTests.test_the_uplift_rule_has_exactly_one_home`, `ManagedProbeWorkspaceContractTests.test_active_instructions_expose_no_lower_level_probe_route`, `ManagedProbeWorkspaceContractTests.test_every_documented_managed_route_uses_the_fixed_grammar`, `ManagedProbeWorkspaceContractTests.test_no_active_instruction_contains_an_executable_clone_route`;
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- The commit whose new file first brings a directory to a trigger is reported: the reading with the new file lists the directory while the reading without it lists none, for both triggers.
- A writer's new file in a directory the tool does not list owes no deviation: `keys_without` and `size_without` print `[]`.
- Under mutant `neg2nosize` the size crossing is lost (`'size_with_new_file': []`), and under `neg2size` the directory is listed before the crossing (`'size_without': ['lib/views:size']`), so both crossing tests fail on one of them.
- Not testable inside the cycle, and why: whether a real writer's report carries the deviation line, which is the next delivery's evidence after the release.

#### Test scenarios
- **Unit:** the five-view list returns `[]` and the six-view list `['lib/views:keys']`; a tool whose keys trigger needs three features fails the second.
- **Unit:** the 19-view list returns `[]` and the 20-view list `['lib/views:size']`; a tool whose size trigger is "more than 20" fails the second.
- **Integration:** `OP-02`'s reading, run as a subprocess over the tool, prints its passing value, and with `H='The rule'` its `clause` is `False`, so a clause placed outside `## Reading` fails it.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. It runs through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. It is `standard`, and its integrator and fix stages run at that tier. Agent 1 writes IMPL-1, then IMPL-2. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (sequential)
- Relation forced by: extends an artifact a sibling creates — IMPL-2 extends the reference paragraph, the tool and the test module IMPL-1 creates this round, so both cards share Agent 1, IMPL-1 first
- **Agent 1 — Workstream A: flat role directories** — IMPL-1, IMPL-2 — files: `references/canonical-layout.md`, `review-cycle/SKILL.md`, `tools/layout_census.py`, `tests/test_layout_census.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus the tests that read its files. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- Agent 1:
  - after IMPL-1: its cell, the cell's negative control, its lead and the lead's control, each in its own invocation; `python3 -m unittest tests.test_layout_census`; `tests.test_continuous_mode_contract.StepOwnershipTests`; `tests.test_lightweight_contract.ProseAssertionSubjectTests`; `python3 tools/skill_payload_budget.py`; `python3 -m ruff format --check tools/layout_census.py tests/test_layout_census.py`, `python3 -m ruff check tools/layout_census.py tests/test_layout_census.py` and `python3 -m mypy`; then its Definition of Done's readers and sweeps by class or test name;
  - after IMPL-2: its cell and lead with their controls; `python3 -m unittest tests.test_layout_census`; `tests.test_project_context_contract.LearnProjectFanoutContractTests`; `python3 tools/context_budget_rerecord.py check --root .`; `wc -c references/canonical-layout.md`; then its readers and sweeps by name.
- Not in a worker:
  - the whole suite;
  - `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_version_consistency` and `tests.test_project_context_contract`, each whole;
  - `tests.test_wave_driver*`, `tests.test_report_content_contract*`, `tests.test_round_evidence*`, `tests.test_round_close*`, `tests.test_review_cycle_phase_contract*` and `tests.test_delivery_flow_e2e*`, each whole;
  - `python3 tools/context_budget_rerecord.py apply`, in any form;
  - `./install.sh`, any other repository, and any push or remote call.

  The whole-tree gate runs them.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them. If a sandbox cannot run one, it is a pending check, and the final close runs it. Every test and reading builds its path lists in memory or under a temporary directory it deletes.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- Wave 1. The delegated run `c30-fl-w1` is prepared with `--cards IMPL-1,IMPL-2` and closed by `close-round 1 c30-fl-w1 --final`, under the integration owner that `close-round` records. If an integrator stage commits nothing, follow `## Open at planning`. If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- Context re-record. None is owed: on the stand-in `python3 tools/context_budget_rerecord.py check --root .` changes 0 files, `references/canonical-layout.md` is on no family's mandatory path, and `review-cycle` is not the delivery maximum (relation 3). `close-round`'s own `context` step is expected to print `context budget: apply OK; 0 files changed`.
- Whole-tree gate. `close-round`'s `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit. It runs under the host gate lock on a quiet host (`## Open at planning`), with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs the cards' readings in its clean clone:
  - IMPL-1: `OP-01`'s command and its lead;
  - IMPL-2: `OP-02`'s command and its lead.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-fl` and the run directory `records.noindex/c30-fl-w1`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`. The verifier re-runs the six mutants of `E-12` from `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/flat/`, read-only, against both readings and against `tests.test_layout_census` in a scratch clone.
- Release step. Under `G-162` and `G-175` the coordinator releases 16.12.38 once, after every card is verified. `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the release, after `CLAUDE.md`'s readers run.
- Closing outcome, at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261128-2007-flat-role-directories.md` re-runs `OP-01` and `OP-02`'s readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-6.

## Handoff
- Source: `docs/audits/operator-findings-20261128-2007-flat-role-directories.md`
- Scope: `docs/audits/operator-findings-20261128-2007-flat-role-directories.md#OP-01`, `docs/audits/operator-findings-20261128-2007-flat-role-directories.md#OP-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `9f07f7ebbfda1cb0313db93fd0421c264f8c168f`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261128-2007-flat-role-directories-impl-guide-20261128-2010.md`
