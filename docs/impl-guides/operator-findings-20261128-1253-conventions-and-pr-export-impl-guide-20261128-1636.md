# Implementation guide — 16.12.36 conventions and PR export, round 3: `tools/pr_export.py` hands every changed path to Git literally and its no-remote test reads the module's syntax tree under a class name of its own (IV-01, IV-02, IV-04), and `pr-export` reviews exactly `<base>..<branch>` through the branch form `/latest-changes-review` defines, with its start-up heading and push boundary named for what they do (IV-03, IV-05) (target-IV replan of IV-01 to IV-05)

**Toolkit version:** 16.12.35
**Source:** `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1620.md`
**Generated:** 2026-11-28 16:36 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261128-1302.md`
**Acceptance sweep:** none

## Subject history and triage

This is the direct target-IV replan of the Review Cycle `docs/impl-guides/review-cycle-direct-change-20261128-1302.md`, for delivery round 3 of bound 5. It replaces `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302.md` as the cycle's current guide, in the same Goal package. Its one source is the cycle's verification head, `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1620.md`. Its cards source exactly that head's five carried target IVs, emitted by `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md`:
- `IV-01` (💡 low), `IV-02` (⚠️ med.) and `IV-04` (💡 low) → IMPL-1: `tools/pr_export.py` passes `--literal-pathspecs` on its Git calls, its no-remote test reads the module's syntax tree, and the test class holding the text tests takes a name of its own;
- `IV-03` (⚠️ med.) and `IV-05` (💡 low) → IMPL-2: `pr-export/SKILL.md` step 5 reviews exactly `git diff <base>..<branch>`, through `/latest-changes-review <branch>` when `<base>` is `main`'s commit and in the session otherwise, and its first heading and its description say what they do.

The invocation was `/impl-guide docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1620.md low --goal`. The head's own Handoff `Next` is the same command without `--goal`. With `--goal` and a verification report, the skill validates the Goal package and resumes it: the head copies the five identity values byte for byte, and the executable oracle routes its target-IV evidence to the re-plan phase, which is this guide. So it is written as an IV re-plan: it copies the five identity values and the Acceptance sweep row, re-extracts no business criterion, and writes no Goal doc (`## Goal package`).

At the guide base `1c94616cd6a24c9894e4faa452218543bd987f21`, `python3 tools/round_close.py resume --root . --guide docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302.md --verification docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1620.md --ledger docs/cycle-state/review-cycle-direct-change-20261128-1302-ledger-20261128-1337.md` exits 0. It prints:
- `phase` `verify dirty` and `next_action` `target-IV replan required: commit a new guide sourcing this verification head, then prepare its first wave (resume with --guide <it> and this --verification reads its admission); package-preflight is new-package intake only`;
- `next_attempt` 3, `spent_rounds` 2, `round_bound` 5 and `budget_state` `available`;
- `dirty` empty, `repair_selection` empty, and `verified` the first guide's `IMPL-1`, `IMPL-2` and `IMPL-3`;
- `open_target_ivs` exactly the five refs above; `open_historical_ivs` and `open_below_floor_ivs` empty; `outcome_pending` the one root `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md`.

`python3 references/finding_guard.py open --root .` at the guide base reads `open findings: 66 / 1866`. Of this lineage it lists only the five IVs, each `unplanned`. The floor is `low`, so all five clear the severity filter. Each open ref's own finding row was matched case-insensitively against `pathspec`, `literal-pathspecs`, `pr_export`, `pr-export`, `pr export`, `latest-changes-review`, `explicit scope`, `range`, `ProseAssertionSubjectTests`, `class name`, `push`, `single-quoted`, `quote style`, `Open at planning`, `Never publish` and `description` (`plan/open_keyword_match.py`, `plan/runs/open-keyword-match.txt`). Outside the five, one row matches: `docs/audits/outcome-review-operator-findings-20261019-0412-delegation-readiness-and-cost-20261021-0338.md#EFF-05`, on `range` alone, which is that package's outcome row about its own readers. So no card carries an extra recurrence Source.

Triage of the five, Step 1 item 6:
- `IV-02` and `IV-04` end `Reach: none`. Item 6 proposes such an IV `rejected` by default, with its declared trigger as `Revisit when`: for `IV-02` "a later edit adding a remote call in the formatter's own quote style", for `IV-04` "a selector or reader resolving the class by name". That proposal stands for Mateusz. No operator is in this planning conversation, so it is unconfirmed: no row is written, and a target-IV replan cards it instead. `resume` admits a direct-only replan only when its cards source every target IV of its head that no committed decision closed.
- `IV-01`, `IV-03` and `IV-05` are `Reach: reachable`, so none is proposed `rejected`. None is `pipeline`.
- No IV's work landed as a direct commit. Each one's own Read how, re-run at the guide base under its card's `#### Reading at guide time`, prints its value at emission. No `landed` row is proposed.
- `IV-01`, `IV-02` and `IV-04` become IMPL-1, and `IV-03` and `IV-05` IMPL-2. Nothing else enters.

Attempted cycles on the subject. The subject is the five defects of IMPL-3's delivered `tools/pr_export.py`, `tests/test_pr_export.py` and `pr-export/SKILL.md` that the 1510 verification named. An attempted cycle wrote a card for the subject, executed it and recorded an outcome, and the subject still did not close. The lines were derived from the head's lineage and from `git log` over the three files (`1a8fd8af`, `109ed687`, `c80151c5`):

| Earlier cycle that named or touched it | What it changed | Card ref and recorded outcome | Attempted |
|---|---|---|---|
| This cycle's delivery round 1, wave `c30-cp-w1` | `tools/pr_export.py`, `tests/test_pr_export.py`, `pr-export/SKILL.md`, the registration files and the two-pass context re-record, integrated at `109ed68727f9c75bf53603cebcda4d3c08760e4d` | `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302.md#IMPL-3`: `partial` in the 1510 report, on the over-refused `tool` marker alone. That report emitted the five IVs as fresh findings about the card's area. No card was written for any of them in that round, so this subject counts 0 there | 0 |
| This cycle's delivery round 2, wave `c30-cp-r2-w1` | `tools/pr_export.py` (`BRANCH_MARKERS`) and `tests/test_pr_export.py` (one test), in `c80151c5061c21ef87ad48e8561e34c52bfb2230` | The same `#IMPL-3`, repaired for the marker set only: `verified` in the 1620 report, which re-read each of the five IVs at its emission value and carried it. The repair's own subject converged, and no card was written for these five | 0 |

The attempted count is 0, so the non-converging gate does not fire. The paperwork gate reads what each prior cycle changed. Both rounds changed a tool and a test, so no paperwork cycle precedes this round, and the gate does not fire. This round changes a tool, a test and a skill.

This guide proposes nothing `discharged` or `landed`, writes no decision row, and no card waits for an operator decision. The two `rejected` proposals above are for Mateusz's review, and neither blocks this round. `## Open at planning` names one more item for him: IMPL-2's route for the review in step 5, which departs from the head's Recommendation for `IV-03` because the Goal doc's BC-2 holds `latest-changes-review/SKILL.md` unchanged.

The stamp `1636` is this planning run's identity: the run's first artifacts, its two planning clones, date from 16:36 CET on 2026-11-28. The planner wrote this guide off-tree and ran the staged gate, plan admission and resume in a shared clone.

## Planning base and evidence

- **Base.** The guide base is `1c94616cd6a24c9894e4faa452218543bd987f21` on `claude/delivery-overhead-cuts-20261013`, the commit of the cycle's `O(2)` observation. The head was measured at `7f5b3ae277358604f11c69cbb9866cee5bae1e32`. `git diff --stat 7f5b3ae2 1c94616c` names only the head itself and the ledger's two files, so `tools/pr_export.py`, `tests/test_pr_export.py`, `pr-export/SKILL.md` and `latest-changes-review/SKILL.md` are byte-identical to what the head measured.
- **Trees,** `git clone --shared` clones of this repository under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/cp-iv/`:
  - `pclone`, detached at the guide base. It ran every base reading, and the staged gate, plan admission and resume over this guide, staged. It is left in place;
  - `presume`, the guide base plus one planning scratch commit that adds this guide's final bytes alone, so that public `resume` could read its admission from committed bytes;
  - `pplan`, the guide base plus one planning stand-in commit, `7ce23c72f4b08d4b6b4e274cadcf4b14be9b7f05`, that applies `plan/standin_edit.py` (SHA-256 `9dfdf343cfc59988d4c7fe427dbd3d2a6bc156bf81358a135008a2f34c8bfdd7`) and `ruff format`. It carries both cards' bytes in one commit. It stands in for the round's result commit, and it is planning evidence, not a deliverable. A writer may read it and need not follow it.
- **How the readings ran.** `plan/` below is this planner's folder in that `cp-iv/` directory. Every command ran through `/bin/sh` from the tree's root, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`) and `TMUX` and `TMUX_PANE` removed. `plan/extract.py` takes each IV's Read how command from the committed 1510 report into `plan/cmds/`, and the declared controls are the same files with the one substitution each cell names. The leads are `plan/leads/L1.cmd` and `L2.cmd` with their `-neg` controls. Logs: `plan/runs/readings-standin.log`, `plan/runs/leads.log`. Then the seven commands `tools/wave_driver.py`'s `guide_readings` extracts from this guide's final bytes, five source cells and two leads, ran through `/bin/sh -c` in both trees, as `close-round --final` runs them, and printed the values each card records (`plan/runs/guide-readings.log`). Every run exited 0.
- **Readings at the guide base, then on the stand-in** (each card lists its own):
  - `IV-01` prints its emission value, then `[('app/i/page.tsx', 'absolute-path')]`;
  - `IV-02` prints `1 0`, then `1 1`. The single-quoted variant prints `1 1` at both;
  - `IV-03` prints its emission value, then `{'passed': ['<branch>'], 'passes_range': False, 'defines_range': False}`. Its control (`handover/SKILL.md`) prints `{'passed': [], 'passes_range': False, 'defines_range': False}` at both;
  - `IV-04` prints `['tests/test_lightweight_contract.py', 'tests/test_pr_export.py']`, then `['tests/test_lightweight_contract.py']`;
  - `IV-05` prints its emission value, then `{'headings': ['## Start-up', '## Procedure'], 'description_forbids_publish': False, 'procedure_runs_push_on_command': True}`. Its control prints `'description_forbids_publish': False` beside `handover/SKILL.md`'s ten headings at both.
- **Tests on the stand-in.** `python3 -m unittest tests.test_pr_export` runs 20 tests, OK (19 at the base). With the base's `tools/pr_export.py` put back, the same run reads `FAILED (failures=1)` on `test_a_changed_path_with_pathspec_magic_is_read_literally`, the stand-in's new IV-01 test.
- **Budgets,** at the guide base, then on the stand-in:
  - `pr-export/SKILL.md` 2,636 → 2,947 B, `tools/pr_export.py` 14,530 → 14,608 B and `tests/test_pr_export.py` 30,323 → 31,776 B. `latest-changes-review/SKILL.md` is unchanged at 14,431 B.
  - `python3 tools/skill_payload_budget.py` exits 0 at both. Its output differs only in the `pr-export` row (2,636 → 2,947 B) and the total (584,752 → 585,063 B). It warns about `impl-guide` (47,953 B, 47 B under the 48,000 B target) at both, and no card touches `impl-guide/SKILL.md`.
  - The `CLAUDE.md` context one-liner prints `[]` for `pr-export/SKILL.md`, `tools/pr_export.py` and `tests/test_pr_export.py` at both: none of them is on any family's mandatory path, since `pr-export` is unassigned. `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed` at both. **No mandatory-path byte count and no recorded context figure moves.**
- **Routing.** `tests.test_skill_behaviour.RoutingTests` passes on the stand-in with `tests/fixtures/skill-behaviour/routing-briefs.json` unchanged. Recomputed from the test's own matcher over the 62 briefs (`plan/routing.cmd`): `omissions` 0, `false_claims` 0 and `strongest_competitor_ratio` 0.482 at both, the recorded value, against the 0.5 claim threshold. `pr-export`'s own highest ratio on any brief falls from 0.402 to 0.34 with the new description. The 0.495 margin the first guide records was its stand-in's; the delivered fixture records 0.482.
- **Quality on the stand-in.** `python3 -m ruff format --check .` prints `330 files already formatted`, `python3 -m ruff check .` prints `All checks passed!`, and `python3 -m mypy` over its whole configured scope prints `Success: no issues found in 54 source files`. The tool still loads `references/finding_guard.py` by path (lead L1).
- **Census.** Not the full suite. The first guide's planning census (`convpr/plan/census.py`, copied unchanged to `plan/census.py`) ran its 387 candidate classes again on the stand-in, under an audit hook that records every `open` of `tools/pr_export.py`, `tests/test_pr_export.py`, `pr-export/SKILL.md` and `latest-changes-review/SKILL.md`. Those classes are every class that names a Scope path, a Scope skill or an enumerator of skills, tools or documents, which this round's paths share with the first guide's. Batch A ran 259 classes, 2,003 tests; batch B ran 128 classes, 1,509 tests (`plan/runs/census-A.json`, `census-B1.json`, `census-B2.json`). All pass. The 91 declared `corpus-sweep` tests of the modules `GATE_COMMANDS` runs ran the same way (`plan/runs/census-sweeps.json`); all pass, and 38 of them open a Scope file. The readers each card's Definition of Done names are the classes that opened that card's files in these runs.
- **This guide's own gates,** run on its final bytes, staged in `pclone`:
  - `python3 tools/lifecycle_gate_dispatch.py --root . --path docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1636.md --execute` exits 0. It derives the role `guide-goal-plan`, and its lossless check reads `finding guard: ok (1866 findings, 1704 cards, 66 open)`. All seven Markdown readers it selects read `OK` (`plan/runs/gate-2.log`);
  - `round_close.prospective_replan_errors`, which that gate's `test_every_staged_replan_guide_passes_resumes_own_admission` calls, resolves the predecessor to the 1620 head and the cycle's one ledger, runs `resume_machine` with them on this staged guide, and returns `[]`;
  - `python3 tools/round_evidence.py plan-admission --root . --guide <this guide> --wave 1` exits 0 with `{"agents":["Agent 1"],"refusals":[],"schema":"guide-plan-admission-v1","wave":1}`. The form `prepare` uses, with `--cards IMPL-1,IMPL-2 --verification <the 1620 head>`, prints the same, exit 0;
  - public `python3 tools/round_close.py resume --root <pclone> --guide <this guide> --verification <the 1620 head> --ledger docs/cycle-state/review-cycle-direct-change-20261128-1302-ledger-20261128-1337.md` refuses a guide that is only staged, exit 1: `round close blocked: resume/committed-artifact: docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1636.md is unavailable at 1c94616cd6a24c9894e4faa452218543bd987f21`;
  - the same command in a second clone, `cp-iv/presume`, with this guide committed alone on the guide base as a planning scratch commit, exits 0. It prints `phase` `implement`, `next_action` `admitted target-IV replan: first attempt of the new guide`, `next_attempt` 3, `repair_selection` empty, `launch_admitted` false, `spent_rounds` 2 of `round_bound` 5, `budget_state` `available`, `stop_reason` null, `open_target_ivs` empty, and a `guide_chain` that links this guide to the first guide through `source_verification` the 1620 head. That scratch commit is planning evidence, not this guide's commit.
- **Version.** The toolkit reads `16.12.35` from `version.txt` at the guide base, and that is the version recorded above. This package's release is 16.12.36.
- **Whole-tree baseline.** `Ran 6032 tests in 187.3s across 123 modules (0 failed)`: `python3 tools/concurrent_test_run.py` at `c80151c5061c21ef87ad48e8561e34c52bfb2230` on this host, the close of `c30-cp-r2-w1`. `python3 tools/round_evidence.py gate-reuse --root . --measured c80151c5061c21ef87ad48e8561e34c52bfb2230 --head 1c94616cd6a24c9894e4faa452218543bd987f21` exits 1 with `"reusable": false`, naming two changed gate inputs, the ledger and its `open-refs-2.json` evidence (`plan/runs/gate-reuse.txt`). So no run is reused, and the round's own integrated whole-tree run, at its result commit, is its measurement. The round adds at least one test to `tests/test_pr_export.py`.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261128-1300-conventions-and-pr-export.md#G-366` (Mateusz, D2-A): a new skill plus a tool that prepares a clean PR for a company repository and pushes only on command, never with force.
- `#G-367`, the coordinator's thirteen defaults in continuous mode, for Mateusz's review. (10) holds the leak scan to the four ID classes, and (11) has the skill name `/latest-changes-review`, print the push and `gh pr create` without force, and run them only on command.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. Delegated writers run readings with the absolute interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3`. This planning run's environment carries that session id (`CLAUDE_CODE_SESSION_ID`).
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162` and `docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175`: the release authority. This guide plans no release step.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. No card creates a module. Memory was not read: this planning stage's brief forbids `~/.claude*` and the vault, and the cycle coordinator owns memory.

**Deviations from the sources, with reasons:**
1. **`IV-03` is not repaired the way its Recommendation names.** The Recommendation offers two routes: step 5 names a scope `latest-changes-review` defines that equals exactly `<base>..<branch>` for any base, or `latest-changes-review` gains that range form. Neither is available here.
   - The first is unreachable. `latest-changes-review/SKILL.md`'s `### Explicit scope` defines a number N (the last N code-changing commits of the current checkout), `staged`, `unstaged`, a branch name (always `git diff main..{branch}`) and a file path. The export branch is never the checkout (the tool writes it through a temporary index), so N, `staged`, `unstaged` and a path never read it. The branch form reads `main..<branch>`, which equals `<base>..<branch>` only when `<base>` is `main`'s commit.
   - The second is excluded by the Goal doc. BC-2 reads: "None of this cycle's commits changes `references/review-areas.md`, `pragmatic-review/SKILL.md`, `references/pragmatic-review-areas.md`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md` or `latest-changes-review/SKILL.md`." The Goal doc is immutable. On a first planning stand-in that gave `latest-changes-review` that range row, every class of census batch A passed, `ContextCostTests` included (`plan/runs/census-A-v1.log`), so cost is not the reason, BC-2 is.

   So IMPL-2 keeps the requirement and changes the route. The requirement is the operator's rule, B-11, "check the code, the conventions and the full list of changed files", over the exported change set, with `G-367` (11) naming `/latest-changes-review`. Step 5 reviews exactly `git diff <base>..<branch>` for its code and its conventions. When `<base>` and `main` name one commit, it runs `/latest-changes-review <branch>`, whose defined branch form then reads that range. Otherwise the session reviews that same diff itself, with `references/convention-fit.md` for the conventions, and invokes no skill. The review always covers exactly the exported range and never another one. The skill still names `/latest-changes-review`, and it never passes it an argument that skill does not define. `IV-03`'s reading then prints `'passes_range': False`, its `defines_range` stays `False`, and lead L2 reads the route. `## Open at planning` names the route for Mateusz.
2. **`IV-02`'s check is the module's syntax tree, not the argv of every Git call.** The Recommendation offers either. The AST check reads every string constant in `tools/pr_export.py`, so a remote subcommand reaches Git through no path it cannot see, a variable included. It needs no patched `subprocess.run`, so it stays in process. `IV-02`'s own reading is its negative control: inserting a double-quoted `push` call makes the module fail.
3. **Two scoped test modules need no change.** `tests/test_finding_prefix_census.py` names `tools/pr_export.py` (its `FINDING_ID_PATTERN` exclusion and its copy list), and `tests/test_artifact_roots.py` names `pr-export/SKILL.md` (`NON_WRITER_SKILLS`). Step 4's scope floor unions each into its card's Scope. Neither card's change touches what they assert: IMPL-1 changes no `FINDING_ID_PATTERN`, and IMPL-2 adds no `references/artifact-roots.md` citation and no `docs/audits` or `docs/impl-guides` literal. Both pass unchanged on the stand-in.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **Two cards, one agent.** Both cards edit `tests/test_pr_export.py`, so they share Agent 1, IMPL-1 first. IMPL-1 holds the tool and its tests, IMPL-2 the skill text and the two text tests that read it. A partial outcome on one card leaves the other's IVs closable.
2. **The four wave relations, derived:**
   - Relation 1: no card records a measurement over another card's bytes. Lead L2 prints `pr-export/SKILL.md`'s bytes, which only IMPL-2 changes. Every figure is read at the round's result commit.
   - Relation 2: no card extends an artifact another creates this round.
   - Relation 3, derived by running the readers that write the values. On the stand-in, `context_budget_rerecord.py check` prints `0 files changed`, the context one-liner prints `[]` for every changed path, `RoutingTests` passes with the routing fixture unchanged, and `skill_payload_budget.py` exits 0 with `TARGET_EXEMPTIONS` empty. So no recorded value moves.
   - Relation 4: no card removes a file.
3. **No claim conflicts.** IMPL-1 renames the text-test class and rewrites one of its three methods. IMPL-2 edits another method of that class and the skill. IMPL-1's Definition of Done holds at its own end, because the skill text its tests read is still the base's. Every observable holds on the stand-in, where both are applied together.
4. **Tiers.** Both cards are `standard`, so Agent 1 is `standard`, which X-10 sends to Codex Luna. Neither is `high`: no card for these five subjects recorded `failed` or `partial` (IMPL-3's two outcomes were about its marker set), and neither card creates a mechanism another depends on. Neither is `economy`: IMPL-1 writes the test that verifies the no-remote claim, and IMPL-2 edits a skill's procedure and its description, with the routing corpus as a reader. ⚠️ severity selects no tier.
5. **The heading and the description.** `IV-05` asks for a heading named for its role and a description that says what step 6 does. The stand-in uses `## Start-up` and "Pushes or opens a PR only on the operator's explicit command, never with force." A writer may word both differently. The readings key on the absence of `## Open at planning` and of `Never publish`, and on `RoutingTests`.
6. **Scope floor, derived.** The 1510 findings table carries no `Area` column. Each IV's Location cell names `tools/pr_export.py` (`IV-01`), `tests/test_pr_export.py` (`IV-02`, `IV-04`), `pr-export/SKILL.md` (`IV-03`, `IV-05`), `tests/test_lightweight_contract.py` (`IV-04`, the reader whose name collides) and `latest-changes-review/SKILL.md` (`IV-03`). The first three are in the cards' Scope. `tests/test_lightweight_contract.py` is left out: it is the whole-tree reader `IV-04` asks to keep sole owner of its name, so it stays byte-unchanged. `latest-changes-review/SKILL.md` is left out by BC-2 (deviation 1). The tracked `tests/*.py` that name each Scope path were read: `tests/test_finding_prefix_census.py` and `tests/test_artifact_roots.py` join (deviation 3), and no other module names one.
7. **Gate reader.** No Scope names a module that `GATE_COMMANDS` runs as a whole `markdown-*` reader, so no card carries `**Gate reader:**`.
8. **Whole-tree readers, named.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`), and this cycle's own close once failed mypy on a package import of `references.finding_guard`. So each Definition of Done names every reader class the census measured opening its files, the corpus sweeps whose live subject holds them, and `python3 -m mypy` over its whole configured scope.
9. **No release step.** `version.txt`, `CHANGELOG.md` and `CLAUDE.md` stay as they are. The 16.12.36 release is the coordinator's step under G-162 and G-175, after every card is verified.

Source assumptions carried into the cards:
- A-02 of the first guide's source: one squashed commit per build suits the corporate review flow.
- A private copy's `main` is the branch a company PR targets often enough that step 5's branch form is the common route. When it is not, the in-session route still reviews exactly the exported range.

## Open at planning

- The coordinator commits this guide and prepares its wave only with no other wave, close-round or protected owner in flight, and no commit lands between the wave's cut and its close. If a commit changes `tools/pr_export.py`, `tests/test_pr_export.py`, `pr-export/SKILL.md` or `latest-changes-review/SKILL.md` before the wave is prepared, the writer starts from the then-current HEAD and re-runs every reading of its cards before writing.
- This guide's first dispatch is fed by its replan source (`references/execution-cost-controls.md`). Its execution budget names `"feedback"` as `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1620.md`, and `prepare` passes `--verification` with the same path. Its implementation report records `Previous verification-chain head` `none` and that report as its `Verification feedback`.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`. A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from Mateusz, or runs the agent natively at its tier.
- If the integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index --message-file` and records it as a deviation.
- **For Mateusz, not blocking this round: step 5's review route (deviation 1).** BC-2 holds `latest-changes-review/SKILL.md` unchanged, and no scope that skill defines reads `<base>..<branch>` for every base. So step 5 runs `/latest-changes-review <branch>` when `<base>` is `main`'s commit, and reviews the same diff in the session otherwise. If he would rather give `latest-changes-review` a range form, that is a Goal amendment to BC-2 and a later round's card.
- **For Mateusz, not blocking this round: the two `rejected` proposals.** `IV-02` and `IV-04` are `Reach: none`, which Step 1 item 6 proposes `rejected` by default. Unconfirmed, they are carded here. A confirmed rejection before the wave would drop that IV's half of IMPL-1, a narrowing that goes through a decision row and a replan, never through the writer.
- **No writer runs the whole suite or a long module whole.** `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_runtime_execution_contract` and `tests.test_version_consistency` are run by class, never whole. The whole-tree gate runs them.
- At the baseline the whole-tree gate on this host read 187.3 s at 123 modules. A timeout or an error under host load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- There is one closing outcome, for `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md` (`OP-01` to `OP-03`), at the closing verification-chain head. Business-verify then reads the Goal doc's BC-1 to BC-7. BC-3's `grep -c -E "'(push|fetch|pull|remote)'" tools/pr_export.py` still prints `0` on the stand-in. BC-6's count floor of 6,010 holds, since this round adds tests and removes none.
- Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. `cp-iv/` holds this guide's planning evidence, and `convpr/` the first guide's and its source's.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 61 refs `finding_guard.py open` lists at the guide base;
- P1 to P6 of the first guide's source, not promoted (`G-367`);
- any change to `latest-changes-review/SKILL.md`, `tests/test_lightweight_contract.py`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/fixtures/skill-behaviour/context-budget.json`, `CLAUDE.md`, `README.md`, `AGENTS.md`, `review-cycle/SKILL.md`, `version.txt`, `CHANGELOG.md`, the Goal doc or any committed lifecycle artifact;
- pushing, opening a PR or any remote call, by the tool or by a writer.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-01` | `/pr-export` step 2 runs `tools/pr_export.py plan --json`; `plan_export` calls `_added_line_warnings`, which runs `git diff … -- <path>` through `_git`, and `build` calls `_tree_entry`, which runs `git ls-tree … -- <path>` through `_git`. With `--literal-pathspecs` in `_git`, each path reaches Git as itself. IMPL-1, Agent 1 | `IV-01`'s reading; lead L1's `literal_pathspecs`; the new bracketed-path test | Orchestrator integration owner, whose final close runs the readings |
| `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-02` | The whole-tree gate runs `tests.test_pr_export`, whose no-remote test now parses `tools/pr_export.py` and fails on any string constant `push`, `fetch`, `pull` or `remote`. IMPL-1, Agent 1 | `IV-02`'s reading (a double-quoted `push` inserted, the module run); lead L1's `remote_subcommands` | The same |
| `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-03` | An operator runs `/pr-export`; after `build` and the kept list, step 5 reviews exactly `git diff <base>..<branch>`: `/latest-changes-review <branch>` when `<base>` is `main`'s commit, the session itself otherwise. IMPL-2, Agent 1 | `IV-03`'s reading; lead L2; the text test's argument list | The same |
| `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-04` | Selectors and readers that resolve a test class by name: `tests.test_lightweight_contract.ProseAssertionSubjectTests` is again the only class of that name. IMPL-1, Agent 1 | `IV-04`'s reading | The same |
| `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-05` | A session routing a request reads `pr-export`'s `description:`, and an agent running the skill reads its first heading and step 6. IMPL-2, Agent 1 | `IV-05`'s reading; `RoutingTests` | The same |

Every leg is the cards' own bytes and their readers. Two legs are not exercised inside the cycle: a real operator export, and a real `/latest-changes-review` run over an export branch. The readings and tests run on synthetic repositories and on the skill's text only.

## Cards

### IMPL-1: `tools/pr_export.py` hands every changed path to Git literally, its no-remote test reads the module's syntax tree, and the text-test class takes a name of its own

**Source:** `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-01`, `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-02`, `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-04`
**Severity/Priority:** ⚠️ med. (`IV-02`); 💡 low (`IV-01`, `IV-04`)
**Workstream:** A — the PR export repair
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6032 tests in 187.3s across 123 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c80151c5061c21ef87ad48e8561e34c52bfb2230` on this host, the close of `c30-cp-r2-w1`. Two ledger paths changed since, so `gate-reuse` refuses, and the round's own integrated whole-tree run, at its result commit, is its measurement. modules: unmeasured; `tests.test_pr_export` ran 19 tests there, and 20 on the stand-in.

#### Context

The first guide's IMPL-3 (`OP-03`) is cumulatively verified, and the 1620 head carries these three IVs about its delivered files. `_git` (`tools/pr_export.py:66-77`) is the tool's only Git runner. `_added_line_warnings` passes a changed path after `--` to `git diff`, and `_tree_entry` to `git ls-tree`, so a path holding pathspec magic matches other files: a clean `app/[id]/page.tsx` beside a leaking `app/i/page.tsx` gets that file's warning (`IV-01`). The host passes `--literal-pathspecs` for exactly this, at `tools/protected_workspace.py:603`, `tools/worker_terminal_record.py:675` and `references/scratch_workspace.py:2824`. `test_tool_contains_no_remote_mutation_subcommands` (`tests/test_pr_export.py:753-759`) counts single-quoted literals, and `ruff format` writes double quotes, so a real `_git(root, "push", …)` stays green (`IV-02`). Its class takes the name of the whole-tree reader `tests/test_lightweight_contract.py:6453` `ProseAssertionSubjectTests` (`IV-04`).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-01` — From the toolkit root run `python3 -c "import json,os,subprocess as S,sys,tempfile;t=tempfile.mkdtemp();g=lambda *a:S.run(['git','-C',t,*a],capture_output=True,text=True);w=lambda p,s:(os.makedirs(os.path.dirname(os.path.join(t,p)),exist_ok=True),open(os.path.join(t,p),'w').write(s));[g(*a) for a in (('init','-q','-b','main'),('config','user.email','a@example.com'),('config','user.name','a'))];w('README.md','# p'+chr(10));g('add','-A');g('commit','-qm','base');g('switch','-qc','work');w('app/[id]/page.tsx','export const x = 1'+chr(10));w('app/i/page.tsx','// see /Users/someone'+chr(10));g('add','-A');g('commit','-qm','work');r=S.run([sys.executable,'tools/pr_export.py','plan','--root',t,'--base','main','--json'],capture_output=True,text=True);print(sorted((x['path'],x['kind']) for x in json.loads(r.stdout)['warnings']))"`. It builds its own repository under a fresh temporary directory. Exact structural reading: the tool's `--json` `warnings` fields, sorted, with no substring or regular-expression match

Value at emission: `[('app/[id]/page.tsx', 'absolute-path'), ('app/i/page.tsx', 'absolute-path')]`; with `--literal-pathspecs` added to the tool's Git calls it printed `[('app/i/page.tsx', 'absolute-path')]`

`docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-02` — From the toolkit root run `python3 -c "import os,subprocess as S,sys,tarfile,tempfile;d=tempfile.mkdtemp();S.run(['git','archive','-o',os.path.join(d,'t.tar'),'HEAD'],check=True);tarfile.open(os.path.join(d,'t.tar')).extractall(d,filter='tar');p=os.path.join(d,'tools','pr_export.py');s=open(p,encoding='utf-8').read();o='    return plan, new_commit'+chr(10);q=chr(34);open(p,'w',encoding='utf-8').write(s.replace(o,'    _git(root, '+q+'push'+q+', '+q+'origin'+q+', branch, check=False)'+chr(10)+o,1));r=S.run([sys.executable,'-m','unittest','tests.test_pr_export'],cwd=d,capture_output=True,text=True);print(s.count(o),r.returncode)"`. It extracts `git archive HEAD` into a fresh temporary directory, inserts the call once before `return plan, new_commit`, and runs the module there. Exact reading: the count of the anchor line and the unittest exit status

Value at emission: `1 0` (the anchor found once, the module green); the same command inserting a single-quoted `'push'` printed `1 1`

`docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-04` — From the toolkit root run `python3 -c "import ast,glob;print(sorted(f for f in glob.glob('tests/*.py') for n in ast.parse(open(f,encoding='utf-8').read()).body if isinstance(n,ast.ClassDef) and n.name=='ProseAssertionSubjectTests'))"`. Exact structural reading: top-level `ast.ClassDef` names

Value at emission: `['tests/test_lightweight_contract.py', 'tests/test_pr_export.py']`

The lines above are the source cells and their values, verbatim, behind each ref, so `close-round --final` runs each cell's command. This lead reads the half the cells do not reach. It stands on its own line, not in a list, so `wave_driver.guide_readings` carries it and the final close runs it too; the first guide's bulleted leads were not carried (the 1620 head, `### Missed aspects`):

`tools/pr_export.py` — From the repository root run `python3 -c "import ast;f='tools/pr_export.py';t=ast.parse(open(f,encoding='utf-8').read());N=list(ast.walk(t));C=[n.value for n in N if isinstance(n,ast.Constant) and isinstance(n.value,str)];print({'literal_pathspecs':C.count('--literal-pathspecs'),'remote_subcommands':sorted(v for v in C if v in ('push','fetch','pull','remote')),'loads_guard_by_path':any(isinstance(n,ast.Attribute) and n.attr=='spec_from_file_location' for n in N),'imports_references':any(isinstance(n,ast.ImportFrom) and (n.module or '').startswith('references') for n in N)})"`. It parses `tools/pr_export.py` and prints how many string constants equal `--literal-pathspecs`, every string constant equal to `push`, `fetch`, `pull` or `remote`, whether the module calls `spec_from_file_location`, and whether it imports from a `references` package. Exact structural reading over `ast` nodes, with no substring or regular-expression match. Its control is the same command with `tools/report_preflight.py` (`plan/leads/L1-neg.cmd`), which loads `finding_guard` by path the same way and passes no literal pathspec.

Re-run at the guide base `1c94616c`:
- `IV-01` prints `[('app/[id]/page.tsx', 'absolute-path'), ('app/i/page.tsx', 'absolute-path')]`, `IV-02` prints `1 0`, and `IV-04` prints `['tests/test_lightweight_contract.py', 'tests/test_pr_export.py']`, each its value at emission;
- lead L1 prints `{'literal_pathspecs': 0, 'remote_subcommands': [], 'loads_guard_by_path': True, 'imports_references': False}`, and its control the same.

On the stand-in `pplan`: `IV-01` prints `[('app/i/page.tsx', 'absolute-path')]`, `IV-02` prints `1 1`, `IV-04` prints `['tests/test_lightweight_contract.py']`, lead L1 prints `{'literal_pathspecs': 1, 'remote_subcommands': [], 'loads_guard_by_path': True, 'imports_references': False}`, and its control still prints `'literal_pathspecs': 0`.

#### What to do

1. **`tools/pr_export.py`, `_git`:** add `--literal-pathspecs` to the command it builds, before `-C`, as the three host sites do. Every Git call of the tool goes through `_git` (`_index_git` included), so this one change reaches `_added_line_warnings` and `_tree_entry`. None of the tool's calls uses pathspec magic on purpose: `git show <commit>:<path>` takes a revision, not a pathspec, and `update-index` takes paths, so both are unaffected.
   - Keep `build_export`'s last line `    return plan, new_commit` exactly once in the file: `IV-02`'s reading inserts its probe before that anchor and prints `0` for the anchor when it is gone.
   - Keep loading `references/finding_guard.py` by path through `spec_from_file_location`, with its two-line comment. A package import of `references.finding_guard` failed this cycle's mypy once.
2. **`tests/test_pr_export.py`, the pathspec test:** add one test to `PrExportTests`, built on the module's `synthetic_repository()`, with a clean `app/[id]/page.tsx` beside an `app/i/page.tsx` that holds `/Users/someone`. `plan_export` returns exactly one warning, `app/i/page.tsx` line 1 `absolute-path`, compared with `assertEqual`. A `build` of that repository writes each of the two paths with the blob the head holds for it.
3. **`tests/test_pr_export.py`, the no-remote test:** replace the single-quoted count in `test_tool_contains_no_remote_mutation_subcommands` with a walk of `ast.parse` over `tools/pr_export.py` that collects every string constant equal to `push`, `fetch`, `pull` or `remote`, and assert the collection equals `[]`. It reads what the formatter writes in either quote style, and a value bound to a name before it reaches `_git` or `subprocess.run`. It needs no `synthetic_repository()`. It declares a prose subject only if `ProseAssertionSubjectTests` requires one.
4. **`tests/test_pr_export.py`, the class name:** rename `class ProseAssertionSubjectTests` to a name that states what the class tests, the skill and tool text contract of `pr-export`, for example `PrExportSkillAndToolTextTests`. Keep its `@gate_scope(WHOLE_TREE_SCOPE)` and its methods' decorators.
5. Do not change `tests/test_lightweight_contract.py`, `FINDING_ID_PATTERN`, `LEAK_PATTERNS`, `BRANCH_MARKERS` or any refusal. `tests/test_finding_prefix_census.py` is in this card's Scope only because it names `tools/pr_export.py`, and it passes unchanged on the stand-in.

Reuse: `grep -rn 'literal-pathspecs' tools references` → hit, the three host sites above; `grep -n 'def synthetic_repository\|def invoke_build\|def message_file' tests/test_pr_export.py` → hit, the module's helpers; `grep -rln 'ast.parse' tests` → hit, the repository's AST readers.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Run every reading with `/Users/botmateusz/.claude/skills-runtime/bin/python3`.

#### Scope
- Files: `tools/pr_export.py`, `tests/test_pr_export.py`, `tests/test_finding_prefix_census.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `IV-01`'s reading prints exactly `[('app/i/page.tsx', 'absolute-path')]` at the round's result commit, where the guide base prints `[('app/[id]/page.tsx', 'absolute-path'), ('app/i/page.tsx', 'absolute-path')]`.
- [ ] `IV-02`'s reading prints `1 1` at the round's result commit, where the guide base prints `1 0`: the anchor is found once, and inserting a double-quoted `push` call reddens `tests.test_pr_export`. The single-quoted variant also prints `1 1`.
- [ ] `IV-04`'s reading prints exactly `['tests/test_lightweight_contract.py']`, where the guide base prints `['tests/test_lightweight_contract.py', 'tests/test_pr_export.py']`.
- [ ] Lead L1 prints `{'literal_pathspecs': 1, 'remote_subcommands': [], 'loads_guard_by_path': True, 'imports_references': False}`, where the guide base prints `'literal_pathspecs': 0`. Its control prints `'literal_pathspecs': 0`.
- [ ] The new pathspec test fails with the guide base's `tools/pr_export.py` put back and passes with the card's, as the stand-in measured (`FAILED (failures=1)`, then OK).
- [ ] `grep -c -E "'(push|fetch|pull|remote)'" tools/pr_export.py` prints `0`, and the same grep for double-quoted literals prints `0` (BC-3).
- [ ] `python3 -m unittest tests.test_pr_export` passes, with at least 20 tests.
- [ ] `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` over its whole configured scope exit 0.
- [ ] The `tools/*` coverage floor exits 0 on the round's combined dataset, and `python3 -m coverage report --include=tools/pr_export.py` reads at least 83 % there.
- [ ] `tests/test_finding_prefix_census.py` and `tests/test_lightweight_contract.py` are byte-unchanged: `git diff <guide base> <result> -- tests/test_finding_prefix_census.py tests/test_lightweight_contract.py` prints nothing.
- [ ] The whole-tree readers measured to open the card's files pass at the round's result commit, each run by class:
  - `tests.test_codex_native_flow`: `NativeFlowTests`;
  - `tests.test_concurrent_test_run`: `TimingLogTests`;
  - `tests.test_falsifiable_card_contract`: `LifecycleGlobSelectorSweepTests`;
  - `tests.test_finding_guard`: `AttemptedCardSubsetHistoryTests`;
  - `tests.test_finding_prefix_census`: `FindingPrefixCensusTests`;
  - `tests.test_gate_reader_scope_contract`: `MisdeclaredCorpusSweepTests`;
  - `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`;
  - `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests`, `ProseAssertionSubjectTests`;
  - `tests.test_probe_runner`: `InProcessCommandLineTests`, `NodeTestInventoryTests`;
  - `tests.test_protected_runtime_record`: `ProtectedRuntimeRecordTests`;
  - `tests.test_version_consistency`: `VersionConsistencyTests`.
- [ ] The corpus sweeps whose live subject holds the card's files pass at the round's result commit:
  - `tests.test_lightweight_contract`: `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A clean bracketed path beside a leaking sibling gets no warning, and the sibling gets exactly one: the warnings name each kept file whose own added line matched.
- A path starting with `:` reaches Git as a file name under `--literal-pathspecs`, never as pathspec magic: no test is required for it, and the flag covers it with the bracket case.
- A remote subcommand written in double quotes, single quotes or bound to a name first is a string constant in the module's syntax tree, so the no-remote test fails on each.
- The word `push` in a comment or in the module's docstring sentence is no string constant equal to `push`, so the test stays green for it.
- `tests.test_lightweight_contract.ProseAssertionSubjectTests` is the only class of that name in `tests/`, so a selector naming it resolves once.

#### Test scenarios
- **Unit:** the no-remote test returns `[]` for the card's `tools/pr_export.py` and reddens when `IV-02`'s reading inserts `_git(root, "push", "origin", branch, check=False)` before `return plan, new_commit`.
- **Integration:** `plan_export` over the bracketed-path repository returns exactly `[("app/i/page.tsx", 1, "absolute-path")]` as `(path, line, kind)`; with the guide base's tool it returns two warnings, so the test fails.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: `pr-export/SKILL.md` reviews exactly `<base>..<branch>` through a scope `/latest-changes-review` defines, names its start-up heading for its role, and its description says when step 6 pushes

**Source:** `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-03`, `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-05`
**Severity/Priority:** ⚠️ med. (`IV-03`); 💡 low (`IV-05`)
**Workstream:** A — the PR export repair
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6032 tests in 187.3s across 123 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `c80151c5061c21ef87ad48e8561e34c52bfb2230` on this host, the close of `c30-cp-r2-w1`. Two ledger paths changed since, so `gate-reuse` refuses, and the round's own integrated whole-tree run, at its result commit, is its measurement. modules: unmeasured.

#### Context

`pr-export/SKILL.md` step 5 runs `/latest-changes-review <base>..<branch>`, and `latest-changes-review/SKILL.md`'s `### Explicit scope` defines no range (`IV-03`). Its first heading, `## Open at planning`, holds the skill's start-up steps, and its description ends "Never publish changes." while step 6 runs the push and `gh pr create` on the operator's command (`IV-05`). The Goal doc's BC-2 holds `latest-changes-review/SKILL.md` unchanged, so the review's route changes in `pr-export` (`## Triage notes`, deviation 1).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-03` — From the toolkit root run `python3 -c "import re;f='pr-export/SKILL.md';s=open(f,encoding='utf-8').read();a=re.findall('/latest-changes-review ([^ '+chr(96)+']+)',s);l=open('latest-changes-review/SKILL.md',encoding='utf-8').read();k=l[l.index(chr(10)+'### Explicit scope'):l.index(chr(10)+'## PROCEDURE')];rows=[r.split(chr(124))[1].strip() for r in k.split(chr(10)) if r.startswith(chr(124)) and not r.startswith(chr(124)+'-')][1:];print({'passed':a,'passes_range':any('..' in x for x in a),'defines_range':any('..' in x or 'range' in x for x in rows)})"`; proxy: the argument after `/latest-changes-review ` up to a space or backtick, matched by a regular expression, `..` as a substring of it, and `..` or `range` as a substring of the first cell of each row of the table between `### Explicit scope` and `## PROCEDURE`; negative control: the same command with `f='handover/SKILL.md'` -> `{'passed': [], 'passes_range': False, 'defines_range': False}`

Value at emission: `{'passed': ['<base>..<branch>'], 'passes_range': True, 'defines_range': False}`

`docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-05` — From the toolkit root run `python3 -c "f='pr-export/SKILL.md';s=open(f,encoding='utf-8').read();h=[l for l in s.split(chr(10)) if l.startswith('## ')];d=[l for l in s.split(chr(10)) if l.startswith('description:')];print({'headings':h,'description_forbids_publish':any('Never publish' in x for x in d),'procedure_runs_push_on_command':'git push -u origin' in s})"`; proxy: lines starting `## `, `Never publish` as a substring of the `description:` line, and `git push -u origin` as a substring of the file; negative control: the same command with `f='handover/SKILL.md'` -> `'description_forbids_publish': False` beside that skill's own ten headings

Value at emission: `{'headings': ['## Open at planning', '## Procedure'], 'description_forbids_publish': True, 'procedure_runs_push_on_command': True}`

The lines above are the source cells and their values, verbatim, behind each ref, so `close-round --final` runs each cell's command. `IV-03`'s cell prints `'passes_range'` and `'defines_range'`, and this card moves only the first: `defines_range` reads `latest-changes-review/SKILL.md`, which no card changes. This lead reads the route the cell does not reach. It stands on its own line, so `wave_driver.guide_readings` carries it and the final close runs it too:

`pr-export/SKILL.md` — From the repository root run `python3 -c "f='pr-export/SKILL.md';s=open(f,encoding='utf-8').read();i=s.find(chr(10)+'5. ');t=s[i:s.find(chr(10)+'6. ',i)] if i>=0 else '';print({'range':'git diff <base>..<branch>' in t,'main_condition':'main' in t,'branch_form':'/latest-changes-review <branch>' in t,'convention_fit':'references/convention-fit.md' in t,'bytes':len(s.encode('utf-8'))})"`. It slices step 5, from the line starting `5. ` to the line starting `6. `, and prints whether it names `git diff <base>..<branch>`, `main`, `/latest-changes-review <branch>` and `references/convention-fit.md`, and the file's byte count. proxy: the step located by `str.find` on a newline followed by `5. ` and by `6. `, and the four tokens as substrings of it; negative control: the same command with `f='handover/SKILL.md'` (`plan/leads/L2-neg.cmd`), a skill with no such step -> `{'range': False, 'main_condition': False, 'branch_form': False, 'convention_fit': False, 'bytes': 13007}`.

Re-run at the guide base `1c94616c`:
- `IV-03` prints `{'passed': ['<base>..<branch>'], 'passes_range': True, 'defines_range': False}` and `IV-05` prints `{'headings': ['## Open at planning', '## Procedure'], 'description_forbids_publish': True, 'procedure_runs_push_on_command': True}`, each its value at emission. Their controls print `{'passed': [], 'passes_range': False, 'defines_range': False}` and `'description_forbids_publish': False`;
- lead L2 prints `{'range': False, 'main_condition': False, 'branch_form': False, 'convention_fit': False, 'bytes': 2636}`, and its control `{'range': False, 'main_condition': False, 'branch_form': False, 'convention_fit': False, 'bytes': 13007}`.

On the stand-in `pplan`: `IV-03` prints `{'passed': ['<branch>'], 'passes_range': False, 'defines_range': False}`, `IV-05` prints `{'headings': ['## Start-up', '## Procedure'], 'description_forbids_publish': False, 'procedure_runs_push_on_command': True}`, and lead L2 prints `{'range': True, 'main_condition': True, 'branch_form': True, 'convention_fit': True, 'bytes': 2947}`.

#### What to do

1. **`pr-export/SKILL.md` step 5** reviews exactly `git diff <base>..<branch>` for its code and its conventions, the operator's rule B-11:
   - when `<base>` and `main` name the same commit, it runs `/latest-changes-review <branch>`, and says that the branch form reviews `main..<branch>`, which is then that range;
   - otherwise it reviews that diff in this session, with `<resolved-toolkit>/references/convention-fit.md` for the conventions;
   - it passes `/latest-changes-review` no argument but `<branch>`, and invokes no other skill.
   Write those four tokens as they stand here: `git diff <base>..<branch>`, `main`, `/latest-changes-review <branch>` and `references/convention-fit.md`. Lead L2 reads them inside step 5.
2. **`pr-export/SKILL.md` first heading:** rename `## Open at planning` to a heading that states its role, the skill's start-up steps (version display, toolkit resolution, the untrusted-content read). The stand-in uses `## Start-up`.
3. **`pr-export/SKILL.md` description:** replace "Never publish changes." with a sentence saying what step 6 does: it pushes or opens a PR only on the operator's explicit command, never with force (B-10). Keep "No existing skill prepares this export branch", which `test_skill_names_the_user_review_and_publish_boundary` reads.
   - `tests.test_skill_behaviour.RoutingTests` must pass with `tests/fixtures/skill-behaviour/routing-briefs.json` unchanged. If a wording claims a brief or moves a recorded ratio, reword the description. Never edit a brief, a threshold, an allowance or another skill's description.
4. **`tests/test_pr_export.py`, `test_skill_names_the_user_review_and_publish_boundary`** (in the class IMPL-1 renamed): replace the bare `"/latest-changes-review" in skill` check with an exact one, the list of arguments the skill passes `/latest-changes-review` equals `["<branch>"]`, and assert that `## Open at planning` and `Never publish` are absent. Compare with `assertEqual`, as the method does now.
5. Keep the rest of the skill: the version-display citation with its display target, the untrusted-content read before the first read of a changed file, steps 1 to 4 and 6, the closing cut list, and no `references/artifact-roots.md`, `docs/audits` or `docs/impl-guides` literal (`tests/test_artifact_roots.py`). Keep the file under 8,000 B. Do not change `latest-changes-review/SKILL.md` (BC-2) or `tests/test_artifact_roots.py`.

Reuse: `grep -n 'branch name' latest-changes-review/SKILL.md` → hit, the defined branch form `git diff main..{branch}`; `grep -n 'references/convention-fit.md' latest-changes-review/SKILL.md` → hit, the review family's own route to the conventions.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Run every reading with `/Users/botmateusz/.claude/skills-runtime/bin/python3`.

#### Scope
- Files: `pr-export/SKILL.md`, `tests/test_pr_export.py`, `tests/test_artifact_roots.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `IV-03`'s reading prints exactly `{'passed': ['<branch>'], 'passes_range': False, 'defines_range': False}` at the round's result commit, where the guide base prints `{'passed': ['<base>..<branch>'], 'passes_range': True, 'defines_range': False}`. Its control prints `{'passed': [], 'passes_range': False, 'defines_range': False}`.
- [ ] Lead L2 prints `{'range': True, 'main_condition': True, 'branch_form': True, 'convention_fit': True, 'bytes': <b>}` with `<b>` below 8,000, where the guide base prints every boolean `False` and 2,636. Its control prints every boolean `False`.
- [ ] `IV-05`'s reading prints `'description_forbids_publish': False` and `'procedure_runs_push_on_command': True`, and its `headings` list holds `## Procedure` and no `## Open at planning`, where the guide base prints its emission value. Its control prints `'description_forbids_publish': False`.
- [ ] `latest-changes-review/SKILL.md`, `tests/test_artifact_roots.py` and `tests/fixtures/skill-behaviour/routing-briefs.json` are byte-unchanged: `git diff <guide base> <result> -- latest-changes-review/SKILL.md tests/test_artifact_roots.py tests/fixtures/skill-behaviour/routing-briefs.json` prints nothing (BC-2, BC-4).
- [ ] `tests.test_skill_behaviour.RoutingTests` passes, with `omissions` 0 and `false_claims` 0 and the recorded `strongest_competitor_ratio` 0.482.
- [ ] `pr-export/SKILL.md` still cites `references/version-display.md` with its display target and `references/untrusted-content.md` before the first read of a changed file, and names neither `references/artifact-roots.md` nor a `docs/audits` or `docs/impl-guides` literal.
- [ ] `python3 tools/skill_payload_budget.py` exits 0. The `CLAUDE.md` context one-liner prints `[]` for `pr-export/SKILL.md`, and `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, as both did at the guide base: no mandatory-path or context figure moves.
- [ ] `python3 -m unittest tests.test_pr_export` passes.
- [ ] The whole-tree readers measured to open the card's files pass at the round's result commit, each run by class:
  - `tests.test_artifact_roots`: `ArtifactRootWriterContractTests`;
  - `tests.test_concurrent_test_run`: `TimingLogTests`;
  - `tests.test_context_budget_rerecord`: `ContextBudgetRerecordTests`;
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests`, `LifecycleGlobSelectorSweepTests`, `TestCommandOutputReadingTests`;
  - `tests.test_finding_guard`: `FindingGuardTests`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests`, `MisdeclaredCorpusSweepTests`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests`;
  - `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`, `InstalledToolkitRecipeSweepTests`;
  - `tests.test_lightweight_contract`: `AllowlistContractTests`, `DocumentedReportTemplateTests`, `HandoffTemplateContractTests`, `LifecycleFixtureRoleTests`, `LightweightContractTests`, `ObservableProhibitionContractTests`, `ProseAssertionSubjectTests`, `RepeatableArtifactTests`;
  - `tests.test_probe_runner`: `InProcessCommandLineTests`, `NodeTestInventoryTests`;
  - `tests.test_project_context_contract`: `LearnProjectFanoutContractTests`;
  - `tests.test_report_content_contract_2`: `LandedDecisionContractTests`, `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests`;
  - `tests.test_review_cycle_phase_contract`: `CycleAContinuationDocumentationTests`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`, `ManagedProbeWorkspaceContractTests`, `RuntimeExecutionContractTests`;
  - `tests.test_skill_behaviour`: `AgentBriefBoundaryTests`, `AgentRecoveryBriefTests`, `ContextCostTests`, `DetachedLaunchBoundaryTests`, `ExpectedEffectWiringTests`, `HandoffInstructionHomeTests`, `HandoverIntentPrecedenceTests`, `OperatorFindingsEffectsObligationTests`, `ReMeasurementBranchTests`, `ReadOnlyAgentClassTests`, `ReferenceClassificationPinTests`, `ReviewClusterCoverageTests`, `RoutingTests`, `RuntimeActionConsumerTests`, `RuntimeExecutionBriefTests`, `SeverityMappingAccuracyTests`, `SharedRuleWiringTests`, `StandaloneMandatedGateRuleTests`, `TerminalBlockOperatorRoutingTests`, `UntrustedContentWiringTests`;
  - `tests.test_skill_payload_budget`: `HeadroomRuleTests`, `SkillDiscoveryCompletenessTests`, `SkillPayloadBudgetTests`, `TargetExemptionTests`;
  - `tests.test_tests_review_contract`: `TestsReviewFlakeLensTests`, `TestsReviewLaneLensTests`;
  - `tests.test_version_consistency`: `VersionConsistencyTests`.
- [ ] The corpus sweeps whose live subject holds the card's files pass at the round's result commit:
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests.test_every_gate_document_states_what_its_coverage_floors_cannot_see`, `CoverageFloorLimitTests.test_no_documented_coverage_floor_includes_a_test_path`, `CoverageFloorLimitTests.test_the_limit_is_stated_outside_the_mirrored_block`, `TestCommandOutputReadingTests.test_every_skill_suggesting_a_test_command_states_the_reading_rule`, `TestCommandOutputReadingTests.test_the_rule_names_what_to_read_and_forbids_grepping_a_live_pipe`, `TestCommandOutputReadingTests.test_the_rule_sits_in_a_section_that_instructs_running_something`;
  - `tests.test_finding_guard`: `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`, `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`, `FindingGuardTests.test_no_line_a_reader_is_shown_is_quoted`, `FindingGuardTests.test_no_quoted_range_overlaps_or_runs_past_the_document`, `FindingGuardTests.test_no_tracked_lifecycle_artifact_in_this_repository_is_refused`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests.test_the_rule_has_exactly_one_home`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lightweight_contract`: `DocumentedReportTemplateTests.test_dropping_one_expected_effect_row_reddens_every_template`, `DocumentedReportTemplateTests.test_every_documented_report_template_carries_its_own_handoff`, `DocumentedReportTemplateTests.test_every_documented_report_template_passes_the_lossless_check`, `DocumentedReportTemplateTests.test_every_findings_and_effects_table_has_a_separator_row`, `DocumentedReportTemplateTests.test_every_materialized_report_template_is_an_active_artifact`, `DocumentedReportTemplateTests.test_every_template_pairs_each_finding_row_with_an_expected_effect`, `DocumentedReportTemplateTests.test_only_the_guide_template_defines_cards_in_a_report`, `DocumentedReportTemplateTests.test_template_skills_unions_the_emitters_with_the_delivery_chain`, `HandoffTemplateContractTests.test_every_documented_handoff_template_carries_all_five_fields`, `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`, `LightweightContractTests.test_active_skills_do_not_reference_removed_runtime`, `LightweightContractTests.test_all_literal_markdown_references_exist`, `LightweightContractTests.test_every_reference_is_cited_by_an_active_instruction`, `LightweightContractTests.test_every_skill_has_frontmatter_and_shared_reference_link`, `LightweightContractTests.test_no_skill_commits_through_a_plain_git_commit`, `ObservableProhibitionContractTests.test_every_expected_effects_author_reaches_all_four_prohibitions`, `RepeatableArtifactTests.test_no_active_instruction_mints_a_name_from_its_predecessor`, `RepeatableArtifactTests.test_no_active_instruction_names_a_fixed_output_path`;
  - `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests.test_the_effort_rule_has_exactly_one_home`, `ExecutionPlanTierTests.test_the_uplift_rule_has_exactly_one_home`, `ManagedProbeWorkspaceContractTests.test_active_instructions_expose_no_lower_level_probe_route`, `ManagedProbeWorkspaceContractTests.test_every_documented_managed_route_uses_the_fixed_grammar`, `ManagedProbeWorkspaceContractTests.test_no_active_instruction_contains_an_executable_clone_route`, `RuntimeExecutionContractTests.test_every_admission_mandating_skill_requires_a_launched_sub_agent`.
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A `<base>` that is `main`'s commit routes the review through `/latest-changes-review <branch>`, whose `git diff main..<branch>` then equals `git diff <base>..<branch>`.
- A `<base>` that is any other commit, or a copy with no `main`, routes the review to the session over `git diff <base>..<branch>`: the skill never runs `/latest-changes-review <branch>` there, because its range would differ.
- An `--update` build adds commits to the branch, and both routes still read the whole `<base>..<branch>` diff, never only the last commit.
- The description's new sentence claims no routing brief: `RoutingTests` passes with the fixture unchanged.
- Not testable inside the cycle, and why: a real `/latest-changes-review` run over an export branch, and a real operator export. The readings read the skill's text.

#### Test scenarios
- **Unit:** the text test's argument list equals `["<branch>"]` for the card's skill, and equals `["<base>..<branch>"]` for the guide base's, so the test fails there.
- **Integration:** `RoutingTests`, `UntrustedContentWiringTests`, `ArtifactRootWriterContractTests` and `SkillPayloadBudgetTests` pass with the card's description and heading; a description that claimed a brief would fail `RoutingTests` by name.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Goal package

The Goal package is reused, not written. `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-goal.md` (20,427 B, SHA-256 `9ea2ab24f7620a54d2525581eac59e7e170968008fee660cd866c7fa748686e6`) and the parent plan carry the same five values the first guide, both implementation reports and the 1620 head copy byte for byte: Goal doc, First guide, Parent cycle, Severity floor `low` and Start profile `default`, with Round bound 5. The Goal doc's embedded condition is 3,966 characters, SHA-256 `c1c86d50332d13ac564ac777888b38eaac3e6c0b79fc3fcf5bafdad736a16ff9`. The parent `run` keeps driving that condition. It is not re-emitted here, and its `--runtime-profile` suffix stays empty, because the Start profile is `default`.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, round 3 of this cycle; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. Agent 1 runs through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. It is `standard`, and its integrator and fix stages run at that tier. It writes IMPL-1, then IMPL-2. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — IMPL-1 and IMPL-2 both edit `tests/test_pr_export.py`, so they share Agent 1, IMPL-1 first
- **Agent 1 — Workstream A: the PR export repair** — IMPL-1, IMPL-2 — files: `tools/pr_export.py`, `tests/test_pr_export.py`, `tests/test_finding_prefix_census.py`, `pr-export/SKILL.md`, `tests/test_artifact_roots.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus the tests that read its files. Run a test class or method by its full name. Concretely, for Agent 1:
- after IMPL-1: `IV-01`'s, `IV-02`'s and `IV-04`'s cells, lead L1 and its control, each in its own invocation; `python3 -m unittest tests.test_pr_export`; `python3 -m ruff format --check tools/pr_export.py tests/test_pr_export.py`, `python3 -m ruff check tools/pr_export.py tests/test_pr_export.py` and `python3 -m mypy`; then IMPL-1's readers and sweeps by class or test name;
- after IMPL-2: `IV-03`'s and `IV-05`'s cells with their controls, lead L2 and its control; `python3 -m unittest tests.test_pr_export`, `tests.test_skill_behaviour.RoutingTests`, `tests.test_skill_behaviour.UntrustedContentWiringTests` and `tests.test_artifact_roots`; `python3 tools/skill_payload_budget.py` and `python3 tools/context_budget_rerecord.py check --root .`; then IMPL-2's readers and sweeps by class or test name.

Not in a worker: the whole suite; `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract` and `tests.test_version_consistency`, each whole; `tests.test_wave_driver*`, `tests.test_report_content_contract*`, `tests.test_round_evidence*`, `tests.test_round_close*`, `tests.test_review_cycle_phase_contract*` and `tests.test_delivery_flow_e2e*`, each whole; `python3 tools/context_budget_rerecord.py apply` in any form; `./install.sh`, any consumer repository, and any push or remote call. The whole-tree gate runs them.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them. If a sandbox cannot run one, it is a pending check, and the final close runs it. Every test and reading builds its repositories under a temporary directory it deletes.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- Wave 1. The delegated run `c30-cp-iv-w1` is prepared with `--cards IMPL-1,IMPL-2`, `--verification docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1620.md` and `--execution-budget` naming `{"record":"docs/cycle-state/review-cycle-direct-change-20261128-1302-ledger-20261128-1337.md","feedback":"docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1620.md","kind":"planned","cycle":0,"dispatch":"c30-cp-iv-w1"}`. It is closed by `close-round 1 c30-cp-iv-w1 --final`, under the integration owner that `close-round` records. If the integrator stage commits nothing, follow `## Open at planning`. If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- No context re-record. No recorded value moves (`## Triage notes`, choice 2). So the final close's `context` step prints `context budget: apply OK; 0 files changed`, its `commit` step has nothing of its own to land, and one final close suffices. If it prints anything else, that is a deviation, re-recorded by `CLAUDE.md`'s two-pass route before the whole-tree gate.
- Whole-tree gate. The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit. It runs under the host gate lock on a quiet host (`## Open at planning`), with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs the cards' readings in its clean clone:
  - IMPL-1: `IV-01`'s, `IV-02`'s and `IV-04`'s commands and lead L1;
  - IMPL-2: `IV-03`'s and `IV-05`'s commands and lead L2.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with the run directory `records.noindex/c30-cp-iv-w1`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`. Besides the cards' readings, it runs each declared control: `IV-02`'s single-quoted variant, `IV-03`'s and `IV-05`'s `handover/SKILL.md` controls, and the two leads' `-neg` commands from `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/cp-iv/plan/leads/`, read-only, in a scratch clone. It also runs the new pathspec test against the guide base's `tools/pr_export.py`.
- Closing outcome, at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md` re-runs `OP-01` to `OP-03`'s readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-7.

## Handoff
- Source: `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1620.md`
- Scope: `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-01`, `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-02`, `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-03`, `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-04`, `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-verify-report-20261128-1510.md#IV-05`
- State: `planned`
- Evidence: `uncommitted`; planned at `1c94616cd6a24c9894e4faa452218543bd987f21`, where every planning reading ran. Its staged gate, plan admission and resume ran in a shared clone of it with this guide staged (`## Planning base and evidence`)
- Next: `/start-impl docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1636.md`
