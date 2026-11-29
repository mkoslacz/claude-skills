# Implementation guide — 16.12.48 finding class, round 2: `FindingClassDocumentationTests` pins impl-verify's `#### 2g. Finding class` heading as exactly one whole line after `#### 2f.` and before `### Step 3`, and its own negative control renames the heading (target-IV replan of IV-01)

**Toolkit version:** 16.12.47
**Source:** `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md`
**Generated:** 2026-11-29 15:36 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261129-1114.md`
**Acceptance sweep:** none

## Subject history and triage

This is the direct target-IV replan of the Review Cycle `docs/impl-guides/review-cycle-direct-change-20261129-1114.md`, for delivery round 2 of bound 5. It replaces `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114.md` as the cycle's current guide, in the same Goal package. Its one source is the cycle's verification head, `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md`. That head verified the first guide's IMPL-1, IMPL-2 and IMPL-3 and emitted one new target IV, which this guide's one card sources:
- `IV-01` (💡 low, `Class: singular`) → IMPL-1. `FindingClassDocumentationTests.test_conditional_reference_and_reader_locations_are_pinned` in `tests/test_falsifiable_card_contract.py` reads impl-verify's 2g heading as the substring `#### 2g. Finding class`, so the heading renamed `#### 2g. Finding classes` reddens nothing. The card pins the heading as exactly one whole line after `#### 2f.` and before `### Step 3`, the way OP-03's own reading locates it, and gives the test a negative control that renames the heading.

The invocation was `/impl-guide docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md low --goal`. The head's own Handoff `Next` is the same command without `--goal`. With `--goal` and a verification report, the skill validates the Goal package and resumes it: the head copies the five identity values byte for byte, and the executable oracle routes its target-IV evidence to the re-plan phase, which is this guide. So it is written as an IV re-plan. It copies the five identity values and the Acceptance sweep row, re-extracts no business criterion, and writes no Goal doc (`## Goal package`).

At the guide base `a0a03ef3c3a87380c96d75dd192541c815b0816e`, `python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114.md --verification docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md --ledger docs/cycle-state/review-cycle-direct-change-20261129-1114-ledger-20261129-1204.md` exits 0 (`plan/runs/resume-base.json`). It prints:
- `phase` `verify dirty` and `next_action` `target-IV replan required: commit a new guide sourcing this verification head, then prepare its first wave (resume with --guide <it> and this --verification reads its admission); package-preflight is new-package intake only`;
- `next_attempt` 2, `spent_rounds` 1, `round_bound` 5 and `budget_state` `available`;
- `dirty` empty, `repair_selection` empty, and `verified` the first guide's `IMPL-1`, `IMPL-2` and `IMPL-3`;
- `open_target_ivs` exactly `IV-01` above, `open_historical_ivs` and `open_below_floor_ivs` empty, and `outcome_pending` the one root `docs/audits/operator-findings-20261129-1105-finding-class.md`.

`python3 references/finding_guard.py open --root .` at the guide base reads `open findings: 61 / 1896`. Of this lineage it lists only `IV-01`, `unplanned`, `no guide`. The floor is `low`, so `IV-01` clears the severity filter. Each open ref's own finding row was matched case-insensitively against `2g`, `finding class`, `heading pin`, `whole line`, `FindingClassDocumentationTests`, `test_conditional_reference`, `substring`, `renamed heading`, `heading as a`, `impl-verify/SKILL.md` and `falsifiable_card_contract` (`plan/open_keyword_match.py`, `plan/runs/open-keyword-match.txt`). Outside `IV-01`, two rows match one word each, both on other subjects:
- `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-22` on `substring`, about two literal substrings of a `CLAUDE.md` gotcha bullet;
- `docs/impl-guides/merged-review-v5-impl-guide-20260901-1818-verify-report-20260903-2044.md#IV-43` on `whole line`, about a whole-line skip in a tests-review lane reader.

So no card carries an extra recurrence Source.

Triage of `IV-01`, Step 1 item 6:
- `IV-01` declares `Reach: none`, with the trigger "a 2g heading edited to a longer title". Item 6 proposes such an IV `rejected` by default, with that declared trigger as `Revisit when`. That proposal stands for Mateusz. No operator is in this planning conversation, so it is unconfirmed: no row is written, and a target-IV replan cards it instead. `resume` admits a direct-only replan only when its cards source every target IV of its head that no committed decision closed.
- `IV-01` is not `Reach: pipeline`, so no routing row is proposed.
- Its work did not land as a direct commit. Its own Read how, re-run at the guide base under the card's `#### Reading at guide time`, prints its value at emission. No `landed` row is proposed.
- Its class is singular, and that holds at the guide base. An `ast` walk of `FindingClassDocumentationTests` lists every `assertIn`, `assertNotIn` or `assertRegex` whose first argument is a string starting with `#`. It prints exactly `[('test_conditional_reference_and_reader_locations_are_pinned', '#### 2g. Finding class')]` (`plan/heading_pins.cmd`). The class's other `### ` strings only locate sections for `split` and pin nothing. Under `references/finding-class.md`, a card citing a `Class: singular` finding owes no instance list in `#### Scope` and no sweep in its Definition of Done.

Attempted cycles on the subject. The subject is the strength of IMPL-3's one heading pin in `FindingClassDocumentationTests`. The class and the heading entered the tree in this cycle's round 1, so the lineage walk over every lifecycle document finds five artifacts, all of this cycle (`plan/runs/lineage-files.txt`):

| Earlier cycle that named or touched it | What it changed | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| This cycle's delivery round 1, wave `c30-cls-w1` | `references/finding-class.md`, `references/review-lifecycle.md`, `references/worker-execution-protocol.md`, `tools/report_preflight.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_artifact_roots.py`, the six review and verification templates and `CLAUDE.md`, with the two-pass context re-record, integrated at `a152ee265ba529e2f62e2cb99c7e97a0cd2cf7ff` | `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114.md#IMPL-3`, which wrote the 2g heading and its pin: `verified` in the 1515 report. That report emitted `IV-01` as a fresh finding about the card's test. No card was written for this subject in that round, so this subject counts 0 there | 0 |

The attempted count is 0, so the non-converging gate does not fire. The paperwork gate reads what the prior cycle changed. Round 1 changed tools, tests and skills, so no paperwork cycle precedes this round, and that gate does not fire either. This round changes one test module.

This guide proposes nothing `discharged` or `landed`, writes no decision row, and no card waits for an operator decision. The one `rejected` proposal above is for Mateusz's review, and it does not block this round.

The stamp `1536` is this planning run's identity: the run's first artifacts, its planning clone and its folder, date from 15:36 CET on 2026-11-29. The planner wrote this guide off-tree and ran the staged gate, plan admission and resume in shared clones.

## Planning base and evidence

- **Base.** The guide base is `a0a03ef3c3a87380c96d75dd192541c815b0816e` on `claude/delivery-overhead-cuts-20261013`, the commit of the cycle's `O(1)` observation. The head was measured at `a152ee265ba529e2f62e2cb99c7e97a0cd2cf7ff`. `git diff --name-only a152ee26 a0a03ef3` names only the head itself, the ledger and the ledger's `open-refs-1.json` evidence, so `tests/test_falsifiable_card_contract.py` and `impl-verify/SKILL.md` are byte-identical to what the head measured.
- **Trees,** `git clone --shared` clones of this repository under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/cls-iv/`:
  - `pclone`, detached at the guide base. It ran every base reading, and the staged gate, plan admission and resume over this guide, staged. It is left in place;
  - `presume`, the guide base plus one planning scratch commit that adds this guide's final bytes alone, so that public `resume` could read its admission from committed bytes;
  - `pplan`, the guide base plus one planning stand-in commit, `c445c30525408321d4d175f95c5ee82288bd134c`, that applies `plan/standin_edit.py` (SHA-256 `6cddd73deefcf21539f6884c1e781c0e2a9aea1b9e9830d999bacbf95d248ed2`) and `ruff format`. It stands in for the round's result commit. It is planning evidence, not a deliverable: a writer may read it and need not follow it.
- **How the readings ran.** `plan/` below is this planner's folder in that `cls-iv/` directory. Every command ran through `/bin/sh -c` from the tree's root, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`) and `TMUX` and `TMUX_PANE` removed. `plan/extract.py` takes `IV-01`'s Read how command from the head as committed at the guide base into `plan/cmds/iv01.sh` (SHA-256 `00ce18381d84cc09caa57eba74ae06acda2f6f2e2ada0fef9acf35a1dd19b325`), and its declared control, `#### 2h. Finding class` in place of `#### 2g. Finding classes`, into `plan/cmds/iv01-neg.sh`. The lead is `plan/leads/L1.cmd` (SHA-256 `1bf724cf4ed73206623360300709a02f74b86256e88a849f4d20086b13fe1a15`) with its control `plan/leads/L1-neg.cmd`. Logs are under `plan/runs/`. Then the two commands `tools/wave_driver.py`'s `guide_readings` extracts from this guide's final bytes, the source cell and the lead, ran through `/bin/sh -c` in both trees, as `close-round --final` runs them, and printed the values the card records (`plan/runs/guide-readings.log`). Every reading exited 0.
- **Readings at the guide base, then on the stand-in** (the card lists them with its targets):
  - `IV-01`'s cell prints `Ran 1 test`, `OK`, `exit=0`, then `FAILED (failures=1)`, `exit=1`. Its control prints `FAILED (failures=1)`, `exit=1` at both;
  - lead L1 prints `{'renamed': 0, 'deepened': 0, 'before_2f': 0, 'duplicated': 0}`, then `{'renamed': 1, 'deepened': 1, 'before_2f': 1, 'duplicated': 1}`. Its control prints every key `unapplied` at both;
  - `python3 -m unittest tests.test_falsifiable_card_contract.FindingClassDocumentationTests` on the unmodified tree prints `Ran 1 test`, `OK` at both;
  - the heading moved after `### Step 3` makes that class exit 1 at both trees (`plan/after_step3.cmd`), because Step 2's slice already ends there. So no lead key reads it;
  - with the stand-in's check reduced to a substring test of the heading, `impl-verify/SKILL.md` unchanged, the class exits 1 on its own negative control, `AssertionError: 0 != 1` (`plan/weaken_control.cmd`).
- **Tests on the stand-in.** `python3 -m unittest tests.test_falsifiable_card_contract` runs 225 tests, `OK (skipped=6)`, at both trees.
- **Budgets,** at the guide base, then on the stand-in. `tests/test_falsifiable_card_contract.py` grows 340,295 → 341,551 B, and `impl-verify/SKILL.md` stays 47,205 B. `python3 tools/skill_payload_budget.py` exits 0 at both, with byte-identical output. It warns about `impl-guide` (47,953 B, 47 B under the 48,000 B target) at both, and no card touches `impl-guide/SKILL.md`. The `CLAUDE.md` context one-liner prints `[]` for `tests/test_falsifiable_card_contract.py` at both: no family reads it on a mandatory path. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at both. **No mandatory-path byte count and no recorded context figure moves.**
- **Quality on the stand-in.** `python3 -m ruff format --check .` prints `333 files already formatted`, `python3 -m ruff check .` prints `All checks passed!`, and `python3 -m mypy` prints `Success: no issues found in 55 source files`. Its configured `files` are `tools`, `references` and `tools/codex`, so it does not read the test module.
- **Census.** Not the full suite. `plan/classmap_seeded.py` (SHA-256 `0466746f2e3d3b2e6c46dd1d72cdd31edaa81778df6c433775ad5c5c4c4e15fa`), the earlier finding-class planner's class map with this card's seeds, walked every tracked `tests/*.py` with `ast`. Its seeds are the module's own name and every way a test enumerates test modules: `glob("test`, `"tests").glob`, `"tests").rglob`, `tracked_records("tests`, `getsource` and the `tests/*.py`, `tests/test*.py` and `tests/test_*.py` patterns. It named 26 classes in 14 modules. `plan/census.py` (SHA-256 `21d086f664f418f0523a6d9f9b204bcb9bd2d13db4b9321b7269c9cf5d69689d`) ran them on the stand-in under an audit hook that records every `open` of `tests/test_falsifiable_card_contract.py`. A read made by a child process is not observed. Three batches ran:
  - batch A, the light classes plus the generic test-module readers the conventions-and-pr-export planner measured, 23 ids and 186 tests;
  - batch B, the seven heavier classes, 268 tests;
  - batch C, 26 further classes of the wider seed map that read tracked files, 276 tests.

  All pass (`plan/runs/census-A.json`, SHA-256 `c8e74094d83c988550942ef5767867bf69036998746fabe6c67543516d3c59c2`, `census-B.json`, `census-C.json`). Ten ids opened the file, all in batch A, and the card names each by the class whose test opened it. The 91 declared `corpus-sweep` tests of the modules `GATE_COMMANDS` runs ran the same way (`plan/runs/corpus-sweep-ids.txt`, `plan/runs/census-sweeps.json`, SHA-256 `0e404a29715d7785ba54302006abec21ddf79ca4d406a127ab7f9a8d2caf4d58`). All pass, and exactly one opens the file. The named readers, run together by class, pass at both trees: `Ran 121 tests`, `OK` (`plan/runs/base-readers.log`, `plan/runs/standin-readers.log`).
- **This guide's own gates,** run on its final bytes, staged in `pclone`:
  - `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md --execute` exits 0 (`plan/runs/gate-3.log`). It derives the role `guide-goal-plan`, its lossless check reads `finding guard: ok (1896 findings, 1710 cards, 61 open)`, and all seven Markdown readers it selects read `OK`. Its first run refused an earlier draft (`plan/runs/gate-1.log`): that draft's step 1 put the skill file's path after the verb "replace" in one clause, so `RequiredModificationPathTests` read it as a change obligation outside the card's Scope. Step 1 now names the file in a clause of its own, and the card still changes only the test module;
  - `round_close.prospective_replan_errors`, which that gate's `test_every_staged_replan_guide_passes_resumes_own_admission` calls, resolves the predecessor to the 1515 head and the cycle's one ledger, runs `resume_machine` with them on this staged guide, and returns `[]`;
  - `python3 tools/round_evidence.py plan-admission --root . --guide <this guide> --wave 1` exits 0 with `{"agents":["Agent 1"],"refusals":[],"schema":"guide-plan-admission-v1","wave":1}`. The form `prepare` uses, with `--cards IMPL-1 --verification <the 1515 head>`, prints the same, exit 0;
  - public `python3 tools/round_close.py resume --root <pclone> --guide <this guide> --verification <the 1515 head> --ledger docs/cycle-state/review-cycle-direct-change-20261129-1114-ledger-20261129-1204.md` refuses a guide that is only staged, exit 1: `round close blocked: resume/committed-artifact: docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md is unavailable at a0a03ef3c3a87380c96d75dd192541c815b0816e`;
  - the same command in `presume`, with this guide committed alone on the guide base as a planning scratch commit, exits 0. It prints `phase` `implement`, `next_action` `admitted target-IV replan: first attempt of the new guide`, `next_attempt` 2, `repair_selection` empty, `launch_admitted` false, `spent_rounds` 1 of `round_bound` 5, `budget_state` `available`, `stop_reason` null and `open_target_ivs` empty, and its `guide_chain` links this guide to the first guide through `source_verification`, the 1515 head. That scratch commit is planning evidence, not this guide's commit.
- **Version.** The toolkit reads `16.12.47` from `version.txt` at the guide base, and that is the version recorded above. This package's release is 16.12.48.
- **Whole-tree baseline.** `Ran 6118 tests in 297.2s across 124 modules (0 failed)`: `python3 tools/concurrent_test_run.py` at `61518a83b4d3111247b1a06198debf99fe904648` on this host, the close of `c30-cls-w1` and the first implementation report's `Final tests:`. The 1515 verifier's own run at `a152ee265ba529e2f62e2cb99c7e97a0cd2cf7ff` read `Ran 6119 tests in 215.0s across 124 modules (0 failed)`; the one more test is `a152ee26`'s own. `python3 tools/round_evidence.py gate-reuse --root . --measured <each> --head a0a03ef3c3a87380c96d75dd192541c815b0816e` exits 1 with `"reusable": false` for both runs. From `61518a83` it names three changed gate inputs, the ledger, its `open-refs-1.json` evidence and `tests/test_runtime_execution_contract.py`. From `a152ee26` it names the ledger and its evidence (`plan/runs/gate-reuse-61518a83.txt`, `plan/runs/gate-reuse-a152ee26.txt`). So no run is reused, and the round's own integrated whole-tree run, at its result commit, is its measurement. The card removes no test, so that count is at least 6,119.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261129-1048-fix-classes-not-instances.md#G-391` (Mateusz, "D8-C, potem A, potem B"): the class contract built into the review, impl-guide, start-impl and impl-verify skills.
- `docs/audits/operator-decisions-20261129-1113-finding-class.md#G-392`, the coordinator's promotion defaults in continuous mode, for Mateusz's review. Its (3) puts an `IV-` row's class clause before `Reach:`, which `IV-01` follows.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. Delegated writers run readings with the absolute interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3`. This planning run's environment carries that session id (`CLAUDE_CODE_SESSION_ID`).
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162` and `docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175`: the release authority. This guide plans no release step.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. No card creates a module. Memory was not read: this planning stage's brief forbids `~/.claude*` and the vault, and the cycle coordinator owns memory.

**Deviations from the sources, with reasons.** Neither narrows a requirement:
1. **The test carries its own negative control.** `IV-01`'s Recommendation asks for the whole-line pin, so that "a renamed heading reddens it". The card also puts a control inside the test: the same check, applied to an in-memory copy of the live text with the heading renamed `#### 2g. Finding classes`, must refuse it. The pin's own falsifiability then runs in every whole-tree gate, not only at a verification. It adds a reading of the same requirement.
2. **Lead L1 reads three shapes the cell does not.** `IV-01`'s cell renames the heading. "Exactly one `#### 2g. Finding class` line between `#### 2f.` and `### Step 3`" also refuses the heading at another level, its block moved before `#### 2f.`, and a second heading line. L1 reads all four. A heading moved after `### Step 3` is refused at the guide base already, so no key reads it (`## Planning base and evidence`).

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **One card, one agent, one wave.** One finding about one test, in one file.
2. **The four wave relations, derived:**
   - Relations 1, 2 and 4: one card measures no sibling's bytes, extends no sibling's artifact, and removes nothing.
   - Relation 3, derived by running the readers that write the values. On the stand-in, `context_budget_rerecord.py check` prints `0 files changed`, the context one-liner prints `[]` for the changed file, and `skill_payload_budget.py` prints byte-identical output with `TARGET_EXEMPTIONS` empty. `git grep test_falsifiable_card_contract -- tests/fixtures .plumbrule` prints nothing, so no recorded value binds the module's bytes. No recorded value moves.
3. **No claim conflicts.** One card.
4. **Tier.** `standard`, so Agent 1 is `standard`, which X-10 sends to Codex Luna. The card guards the verification skill's 2g instruction, so it is verification-related and stays at `standard`, not `economy`. It is not `high`: no card on this subject recorded `failed` or `partial` (IMPL-3 is `verified`), and it creates no mechanism another card depends on. ⚠️ severity selects no tier.
5. **The check's shape.** The stand-in adds a module-level function returning a defect list and compares it with `assertEqual`. A writer may shape the check differently. The readings key on the exit status of the named class, never on the stand-in's words.
6. **Scope floor, derived.** `IV-01`'s findings table carries no `Area` column. Its Location cell names `tests/test_falsifiable_card_contract.py` (`FindingClassDocumentationTests`), which is the card's Scope. The tracked `tests/*.py` that name that path were read. `tests/test_round_evidence.py` names it in `ReceiptRoleCensusTests`' expected classification of other test ids. `tests/test_runtime_execution_contract.py` uses it as a synthetic Area path in `SourceFindingScopeFloorTests`. `tests/test_lifecycle_gate_dispatch.py` and `tools/gate_depth.py` name the module only. None of them asserts the module's bytes, and each passes on the stand-in unchanged, so none joins the Scope. `impl-verify/SKILL.md` is the test's subject, read and never changed: the card keeps the heading the test pins.
7. **Gate reader.** The Scope names `tests/test_falsifiable_card_contract.py`, which `GATE_COMMANDS` runs whole as the falsifiability reader. So the card carries `**Gate reader:**` with that module.
8. **Whole-tree readers, named.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So the Definition of Done names every reader class the census measured opening the card's file, the corpus sweep whose live subject holds it, and `ProseAssertionSubjectTests`, which reads every tracked test module for an undeclared prose-presence assertion.
9. **No release step.** `version.txt`, `CHANGELOG.md` and `CLAUDE.md` stay as they are. The 16.12.48 release is the coordinator's step under G-162 and G-175, after every card is verified.

Source assumptions carried into the card:
- The singular class holds: `FindingClassDocumentationTests` has one heading pin (`## Subject history and triage`).
- A writer may word the check differently from the stand-in. The readings key on exit statuses and on the one class name.

## Open at planning

- The coordinator commits this guide and prepares its wave only with no other wave, close-round or protected owner in flight, and no commit lands between the wave's cut and its close. If a commit changes `tests/test_falsifiable_card_contract.py` or `impl-verify/SKILL.md` before the wave is prepared, the writer starts from the then-current HEAD and re-runs every reading of the card before writing.
- This guide's first dispatch is fed by its replan source (`references/execution-cost-controls.md`). Its execution budget names `"feedback"` as `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md`, and `prepare` passes `--verification` with the same path. Its implementation report records `Previous verification-chain head` `none` and that report as its `Verification feedback`.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from Mateusz, or runs the agent natively at its tier.
- If the integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index --message-file` and records it as a deviation.
- **For Mateusz, not blocking this round: the `rejected` proposal.** `IV-01` is `Reach: none`, which Step 1 item 6 proposes `rejected` by default. Unconfirmed, it is carded here. A confirmed rejection before the wave would drop the round's only card, which goes through a decision row and a new admission, never through the writer.
- **No class rows are owed.** `IV-01` declares `Class: singular`, so the implementation report owes no `## Class sweeps` row for IMPL-1 and the verification owes no `## Class negative controls` row: `class_sweep_errors` reads only cards whose source declares a non-singular class. Every `IV-nn` the verifier emits still declares its class before `Reach:`.
- **No writer runs the whole suite or a long module whole.** `tests.test_lightweight_contract`, `tests.test_version_consistency`, `tests.test_round_evidence` and `tests.test_runtime_execution_contract` run by class, never whole. The whole-tree gate runs them.
- At the baseline the whole-tree gate on this host read 297.2 s and 215.0 s at 124 modules. A timeout or an error under host load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- There is one closing outcome, for `docs/audits/operator-findings-20261129-1105-finding-class.md` (`OP-01` to `OP-03`), at the closing verification-chain head. Business-verify then reads the Goal doc's BC-1 to BC-7. BC-5 holds, since no card touches `impl-guide/SKILL.md`, `start-impl/SKILL.md` or `review-cycle/SKILL.md` and no `ceiling_bytes` moves. BC-6's count floor of 6,098 holds, since this round removes no test.
- Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. `cls-iv/` holds this guide's planning evidence, and `cls/` the first guide's and its source's.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 60 refs `finding_guard.py open` lists at the guide base;
- P1 to P3 of the first guide's source, not promoted (`G-392` (14));
- any change to `impl-verify/SKILL.md`, `references/finding-class.md`, `tools/report_preflight.py`, `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `version.txt`, `CHANGELOG.md`, the Goal doc or any committed lifecycle artifact;
- the other assertions of the same test method, which stay as they are;
- the 1515 head's suggested `CLAUDE.md` update, a `## Conventions` note on whole-line heading pins, which no card applies.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md#IV-01` | The whole-tree gate, `python3 tools/concurrent_test_run.py`, runs `tests.test_falsifiable_card_contract`. Its `FindingClassDocumentationTests` reads `impl-verify/SKILL.md` and now refuses a 2g heading that is not exactly one whole line after `#### 2f.` and before `### Step 3`. IMPL-1, Agent 1 | `IV-01`'s reading; lead L1; the test's own negative control | Orchestrator integration owner, whose final close runs the readings and the whole-tree gate |

Every leg is the card's own bytes and the gate that runs them. The staged falsifiability gate does not run this class: it is declared `whole-tree`, and `LIFECYCLE_GATE_SCOPE=staged-artifact` leaves it out. No leg is left unexercised inside the cycle.

## Cards

### IMPL-1: `FindingClassDocumentationTests` pins impl-verify's `#### 2g. Finding class` heading as exactly one whole line after `#### 2f.` and before `### Step 3`, and its negative control renames the heading

**Source:** `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md#IV-01`
**Severity/Priority:** 💡 low
**Workstream:** A — the 2g heading pin
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 6118 tests in 297.2s across 124 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `61518a83b4d3111247b1a06198debf99fe904648` on this host, the close of `c30-cls-w1`. The 1515 verifier read 6,119 tests at `a152ee26`, and `gate-reuse` refuses both runs at the guide base, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: unmeasured; `tests.test_falsifiable_card_contract` ran 225 tests, `OK (skipped=6)`, at the guide base and on the stand-in.

#### Context

IMPL-3 of the first guide added `#### 2g. Finding class` to `impl-verify/SKILL.md` `### Step 2` and pinned it in `FindingClassDocumentationTests.test_conditional_reference_and_reader_locations_are_pinned`. The pin is `self.assertIn("#### 2g. Finding class", step_two)`, where `step_two` is the text between the first `### Step 2:` and the first `### Step 3:`. A substring check accepts any longer line that contains it. So the 1515 verifier's falsifiability sample `V-12`, the heading renamed `#### 2g. Finding classes`, reddened nothing: run-probes `batch-2` measured `V-12x` `mismatch` with an empty set difference. OP-03's own reading locates the heading with `t.find(N+H+N)`, a whole line, and prints `'cited': False` for that tree. The pin is the class's only heading pin (`## Subject history and triage`). The class is declared `whole-tree`, and its method declares a `prose-contract` assertion subject. The source is `Class: singular`, so the card lists no instances and runs no sweep (`references/finding-class.md`).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md#IV-01` — From the toolkit root, in a fresh disposable clone the command creates: `d=$(mktemp -d) && git clone -q --shared . "$d/r" && cd "$d/r" && python3 -c "import pathlib;p=pathlib.Path('impl-verify/SKILL.md');t=p.read_text(encoding='utf-8');p.write_text(t.replace(chr(10)+'#### 2g. Finding class'+chr(10),chr(10)+'#### 2g. Finding classes'+chr(10),1),encoding='utf-8')" && python3 -m unittest tests.test_falsifiable_card_contract.FindingClassDocumentationTests; echo "exit=$?"`

Value at emission: `Ran 1 test` `OK`, `exit=0` at `a152ee265ba529e2f62e2cb99c7e97a0cd2cf7ff` (the renamed heading is not detected); the same command with `#### 2h. Finding class` in place of `#### 2g. Finding classes` prints `FAILED (failures=1)`, `exit=1`; target: `exit=1` for the renamed heading

The two lines above are the source cell and its value, verbatim, behind the ref, so `close-round --final` runs the cell's command. This lead reads the shapes the cell does not reach. It stands on its own line, not in a list, so `wave_driver.guide_readings` carries it and the final close runs it too:

`tests/test_falsifiable_card_contract.py` — From the repository root run `python3 -c "import subprocess as S,sys,tempfile,pathlib;T=tempfile.TemporaryDirectory();r=pathlib.Path(T.name)/'r';S.run(['git','clone','-q','--shared','.',str(r)],check=True);p=r/'impl-verify/SKILL.md';t=p.read_text(encoding='utf-8');N=chr(10);H='#### 2g. Finding class';L=t.split(N);g=L.index(H) if H in L else -1;f=next((i for i,x in enumerate(L) if x.startswith('#### 2f. ')),-1);B=L[:f]+L[g:g+3]+L[f:g]+L[g+3:] if 0<=f<g else L;run=lambda v:(p.write_text(v,encoding='utf-8'),S.run([sys.executable,'-m','unittest','tests.test_falsifiable_card_contract.FindingClassDocumentationTests'],cwd=r,capture_output=True).returncode)[1];b=run(t);V={'renamed':t.replace(N+H+N,N+H+'es'+N,1),'deepened':t.replace(N+H+N,N+'#'+H+N,1),'before_2f':N.join(B),'duplicated':t.replace(N+H+N,N+H+N+H+N,1)};R={k:('baseline-red' if b else run(v) if v!=t else 'unapplied') for k,v in V.items()};p.write_text(t,encoding='utf-8');T.cleanup();print(R)"`. It clones the tree into a temporary directory it deletes and runs `python3 -m unittest tests.test_falsifiable_card_contract.FindingClassDocumentationTests` there, first on the unmodified `impl-verify/SKILL.md`. Then it runs the class once on each of four mutations of that file: the heading renamed `#### 2g. Finding classes`, the heading deepened to `##### 2g. Finding class`, the heading's three-line block moved before `#### 2f.`, and a second `#### 2g. Finding class` line under the first. It prints each mutation's exit status. A mutation that changes no byte prints `unapplied`, and every key prints `baseline-red` when the unmodified run fails, so a test that cannot pass never reads as a refusal. Exact reading: the unittest exit statuses of one named class, with no substring or regular-expression match reading a value; the heading line occurs once in the file at the guide base, so each first-occurrence `replace` edits that line. Its control is the same command with `H='#### 2g. Finding classes'`, a heading the file does not carry (`plan/leads/L1-neg.cmd`): every key prints `unapplied`.

Re-run at the guide base `a0a03ef3`:
- `IV-01`'s cell prints `Ran 1 test`, `OK`, `exit=0`, its value at emission, and its control prints `FAILED (failures=1)`, `exit=1`;
- lead L1 prints `{'renamed': 0, 'deepened': 0, 'before_2f': 0, 'duplicated': 0}`, and its control `{'renamed': 'unapplied', 'deepened': 'unapplied', 'before_2f': 'unapplied', 'duplicated': 'unapplied'}`;
- `python3 -m unittest tests.test_falsifiable_card_contract.FindingClassDocumentationTests` prints `Ran 1 test`, `OK`.

On the stand-in `pplan`: `IV-01`'s cell prints `FAILED (failures=1)`, `exit=1`, its target, and its control `exit=1`; lead L1 prints `{'renamed': 1, 'deepened': 1, 'before_2f': 1, 'duplicated': 1}`, and its control still prints every key `unapplied`; the class alone prints `Ran 1 test`, `OK`.

#### What to do

1. **`tests/test_falsifiable_card_contract.py`, `FindingClassDocumentationTests.test_conditional_reference_and_reader_locations_are_pinned`:** replace the substring pin `self.assertIn("#### 2g. Finding class", step_two)` with a whole-line check. The check reads the impl-verify skill text the method already loads, line by line, and accepts exactly one line equal to `#### 2g. Finding class` among the lines after the one line that starts `#### 2f. ` and before the one line that starts `### Step 3`. A missing, renamed, deepened, moved or repeated heading is a defect the check reports. Compare the check's result with `assertEqual`, a defect list or the matching line's index, not with `assertIn`.
2. **The negative control, in the same class:** apply the same check to an in-memory copy of the live text whose heading line is renamed `#### 2g. Finding classes`. Assert that the copy differs from the live text and that the check refuses it, so a check that cannot refuse the renamed copy fails its own test.
3. Keep the class name `FindingClassDocumentationTests`, since `IV-01`'s reading and lead L1 run the class by that name; renamed, both would print `1` for an import error. Keep its `@gate_scope(WHOLE_TREE_SCOPE)`. A method that reads the file and asserts with `assertIn`, `assertNotIn` or `assertRegex` on a literal declares `@assertion_subject(PROSE_CONTRACT_SUBJECT)`, as the existing method does (`ProseAssertionSubjectTests`). A method that compares with `assertEqual` needs no declaration.
4. Leave every other assertion of the method as it is: the `## Expected effects` sentence, the worker Step 2 citation, the Step 2 citation of `references/finding-class.md`, the 48,000 B bound on `impl-verify/SKILL.md` and the five `CLAUDE.md` names. Edit no other file.

Reuse: `grep -n 'def section_outside_fences\|def fenced_line_indices' tests/test_falsifiable_card_contract.py` → hits, the module's fence-aware helpers, if the check should skip fenced lines; OP-03's reading in the first guide's IMPL-3, which bounds the heading by newlines, is the shape the check copies.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Run every reading with `/Users/botmateusz/.claude/skills-runtime/bin` first on `PATH`, so each `python3` the readings start is that interpreter.

#### Scope
- Files: `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `IV-01`'s reading prints `FAILED` and `exit=1` at the round's result commit, where the guide base prints `Ran 1 test`, `OK` and `exit=0`. Its declared control, `#### 2h. Finding class` in place of `#### 2g. Finding classes`, prints `exit=1` at both.
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract.FindingClassDocumentationTests` passes on the unmodified result commit, so the reading's `exit=1` comes from the renamed heading and never from a test that cannot pass.
- [ ] Lead L1 prints exactly `{'renamed': 1, 'deepened': 1, 'before_2f': 1, 'duplicated': 1}` at the round's result commit, where the guide base prints `{'renamed': 0, 'deepened': 0, 'before_2f': 0, 'duplicated': 0}`. Its control prints every key `unapplied`.
- [ ] The test's own negative control is live: with the check reduced to a substring test of the heading, and `impl-verify/SKILL.md` unchanged, the class fails on the unmodified tree, as the stand-in measured (`AssertionError: 0 != 1`).
- [ ] The method keeps every assertion step 4 lists, and `git diff <guide base> <result> -- impl-verify/SKILL.md` prints nothing.
- [ ] `python3 -m unittest tests.test_falsifiable_card_contract` passes whole at the round's result commit, with no test removed (225 tests, `OK (skipped=6)`, at the guide base).
- [ ] `python3 -m ruff format --check tests/test_falsifiable_card_contract.py` and `python3 -m ruff check tests/test_falsifiable_card_contract.py` exit 0.
- [ ] No recorded figure moves: `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at the round's result commit, as at the guide base, and the `CLAUDE.md` context one-liner prints `[]` for `tests/test_falsifiable_card_contract.py`.
- [ ] The whole-tree readers measured to open the card's file pass at the round's result commit, each run by class:
  - `tests.test_concurrent_test_run`: `TimingLogTests`;
  - `tests.test_falsifiable_card_contract`: `FindingClassDocumentationTests`, `LifecycleGlobSelectorSweepTests`;
  - `tests.test_gate_reader_scope_contract`: `MisdeclaredCorpusSweepTests`;
  - `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`;
  - `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests`, `ProseAssertionSubjectTests`;
  - `tests.test_probe_runner`: `InProcessCommandLineTests`, `NodeTestInventoryTests`;
  - `tests.test_round_evidence`: `ReceiptRoleCensusTests`;
  - `tests.test_version_consistency`: `VersionConsistencyTests`.
- [ ] The corpus sweeps whose live subject holds the card's file pass at the round's result commit:
  - `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A heading renamed to a longer title is refused: L1's `renamed` prints `1`, and `IV-01`'s reading `exit=1`.
- A heading at another level that still holds the old substring, `##### 2g. Finding class`, is refused: `deepened` prints `1`.
- The 2g block moved before `#### 2f.` is refused although it stays inside Step 2: `before_2f` prints `1`.
- A second `#### 2g. Finding class` line is refused: `duplicated` prints `1`.
- A heading moved after `### Step 3` is refused before and after the change: the class exits 1 for it at both trees (`plan/after_step3.cmd`).
- The unmodified heading passes: the class prints `OK` at the result commit.

#### Test scenarios
- **Unit:** the check returns no defect for the live `impl-verify/SKILL.md` and a defect for an in-memory copy whose heading reads `#### 2g. Finding classes`. With the check reduced to a substring test, the copy passes the check and the test fails on its negative control.
- **Integration:** in a disposable clone, `tests.test_falsifiable_card_contract.FindingClassDocumentationTests` exits 1 for `IV-01`'s rename and for each of L1's three other mutations of `impl-verify/SKILL.md`, and 0 for the unmodified file.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Goal package

The Goal package is reused, not written. `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-goal.md` (20,365 B, SHA-256 `0ea8533a025f10bc3580ddd896a0ba269be43b03959595596d2ebaeb54f7363f`) and the parent plan carry the same five values that the first guide, the implementation report and the 1515 head copy byte for byte: Goal doc, First guide, Parent cycle, Severity floor `low` and Start profile `default`, with Round bound 5. The Goal doc's embedded condition is 3,953 characters, SHA-256 `f14ff44e2d87e25c0c4c511ef43351983b1ab59335d8065d1138a608c26d7588`, the same bytes as the parent plan's. The parent `run` keeps driving that condition. It is not re-emitted here, and its `--runtime-profile` suffix stays empty, because the Start profile is `default`.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, round 2 of this cycle; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. Agent 1 runs through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. It is `standard`, and its integrator and fix stages run at that tier. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: the 2g heading pin** — IMPL-1 — files: `tests/test_falsifiable_card_contract.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 1 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are the card's own readings plus the tests that read its file. Run a test class or method by its full name. Concretely, for Agent 1:
- `IV-01`'s cell and its control, then lead L1 and its control, each in its own invocation;
- `python3 -m unittest tests.test_falsifiable_card_contract.FindingClassDocumentationTests`, then `python3 -m unittest tests.test_falsifiable_card_contract` whole, a few seconds;
- `python3 -m ruff format --check tests/test_falsifiable_card_contract.py` and `python3 -m ruff check tests/test_falsifiable_card_contract.py`;
- `python3 tools/context_budget_rerecord.py check --root .`;
- then the card's readers and its corpus sweep, by class or test name.

Not in a worker: the whole suite; `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract` and `tests.test_version_consistency`, each whole; `tests.test_wave_driver*`, `tests.test_report_content_contract*`, `tests.test_round_evidence*`, `tests.test_round_close*`, `tests.test_review_cycle_phase_contract*` and `tests.test_delivery_flow_e2e*`, each whole; `python3 tools/context_budget_rerecord.py apply` in any form; `./install.sh`, any other repository, and any push or remote call. The whole-tree gate runs them.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them. If a sandbox cannot run one, it is a pending check, and the final close runs it. Lead L1 builds its clone under a temporary directory it deletes; `IV-01`'s cell creates its own disposable clone under `mktemp -d`.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- Wave 1. The delegated run `c30-cls-iv-w1` is prepared with `--cards IMPL-1`, `--verification docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md` and `--execution-budget` naming `{"record":"docs/cycle-state/review-cycle-direct-change-20261129-1114-ledger-20261129-1204.md","feedback":"docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md","kind":"planned","cycle":0,"dispatch":"c30-cls-iv-w1"}`. It is closed by `close-round 1 c30-cls-iv-w1 --final`, under the integration owner that `close-round` records. If the integrator stage commits nothing, follow `## Open at planning`. If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- No context re-record. No recorded value moves (`## Triage notes`, choice 2). So the final close's `context` step prints `context budget: apply OK; 0 files changed`, its `commit` step has nothing of its own to land, and one final close suffices. If it prints anything else, that is a deviation, re-recorded by `CLAUDE.md`'s two-pass route before the whole-tree gate.
- Whole-tree gate. The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit. It runs under the host gate lock on a quiet host (`## Open at planning`), with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs IMPL-1's two readings in its clean clone: `IV-01`'s command and lead L1.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with the run directory `records.noindex/c30-cls-iv-w1`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`. Besides the card's two readings, it runs each declared control: `IV-01`'s `#### 2h. Finding class` variant and lead L1's control from `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/cls-iv/plan/leads/L1-neg.cmd`, read-only, in a scratch clone. It also runs the class on the unmodified result commit, and with the check reduced to a substring test.
- Closing outcome, at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261129-1105-finding-class.md` re-runs `OP-01` to `OP-03`'s readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-7.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md`
- Scope: `docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1114-verify-report-20261129-1515.md#IV-01`
- State: `planned`
- Evidence: `uncommitted`; planned at `a0a03ef3c3a87380c96d75dd192541c815b0816e`, where every planning reading ran. Its staged gate, plan admission and resume ran in a shared clone of it with this guide staged, and `resume` admitted it from a scratch commit in a second clone (`## Planning base and evidence`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261129-1105-finding-class-impl-guide-20261129-1536.md`
