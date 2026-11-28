# Implementation guide — 16.12.36: convention fit up front and a clean PR export — the writer reads convention fit before it writes (OP-01), `impl-verify` reads readability per card as convention fit's check 4 (OP-02), both with one two-pass context re-record, and a `pr-export` skill with its `tools/pr_export.py` (OP-03)

**Toolkit version:** 16.12.35
**Source:** `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md`
**Generated:** 2026-11-28 13:02 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261128-1302.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the conventions-up-front and clean PR export package from one root, `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md`. Its three findings become three cards:
- `OP-01` → IMPL-1: one conditional sentence in `### Step 4: Implement` item 1 of `references/worker-execution-protocol.md`, the file whose exact bytes `full-prefix` sends to every writer, and one clause in convention fit's opening that names the writer as a reader of the card subject (`G-367` (1)).
- `OP-02` → IMPL-2: convention fit gains check 4, **Readability**, with its exemptions and the three-site count of the worker protocol's `### Step 3`. Its `## Checks` preamble reaches every literal the subject adds, its opening says "the four checks", and its `## Recording` duplication bullet covers areas 1, 3 and 9. `impl-verify` 2f becomes "every check of `references/convention-fit.md`" (−40 B) (`G-367` (3), (4)).
- `OP-03` → IMPL-3: the `pr-export` skill and `tools/pr_export.py`, with `plan` and `build` and `--json`, the cut derived from the toolkit's readers, the leak scan, a local clean branch written through a temporary index, `--update` as a fast-forward, and every registration the live readers require (`G-366`, `G-367` (5) to (12)).

IMPL-1 and IMPL-2 together move three recorded context figures and IMPL-3 moves the fixture's installed-skill count. The integration owner re-records all of them once, in the two-pass route, after the wave (`G-367` (2), `## Execution plan`).

The decisions are recorded in `docs/audits/operator-decisions-20261128-1300-conventions-and-pr-export.md`. `G-365` (D1-A) and `G-366` (D2-A) are Mateusz's answers. `G-367` is the coordinator's thirteen promotion defaults in continuous mode, for his review. The floor is `low`. All three findings are medium, so all three clear it, and the source's own Handoff names this invocation.

The package stamp `1302` is this planning run's identity: the run started at 13:02 CET on 2026-11-28. The coordinator writes the parent cycle plan under the same stamp, `docs/impl-guides/review-cycle-direct-change-20261128-1302.md`, after this guide. The planner wrote this guide and its Goal doc off-tree and ran the staged gate and plan admission in a shared clone.

`python3 references/finding_guard.py open --root .` at the planning base lists 63 open refs of 1,859 findings. `OP-01` to `OP-03` are among them, all `unplanned`. Each open ref's own finding row was matched against the subjects' keywords: `convention fit`, `convention-fit`, `readab`, `magic`, `intent-reveal`, `inline literal`, `unnamed`, `worker protocol`, `worker-execution-protocol`, `pull request`, `pr export`, `pr-export`, `pr_export`, `corporate`, `company repo`, `force-push`, `branch name`, `leak` and `clean branch` (`plan/lineage.py`). Four rows match. Three are this source's own. The fourth, `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14`, is a temporary file leaked by an atomic write in `tools/probe_runner.py`, not a PR leak. So no card carries an extra recurrence Source.

Before each finding became a card, its subject's lineage was walked through every finding row in `docs/audits/` and `docs/impl-guides/` with the same keywords (`plan/runs/lineage.txt`). The nearest lineage is convention fit itself. `docs/audits/operator-findings-20261115-1059-convention-fit.md#OP-06` created it for `impl-verify` 2f, and `#OP-02` named "No magic values" in the `CLAUDE.md` template. `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md` `OP-01` to `OP-04` carried it into the reviews. `docs/audits/operator-findings-20261126-2225-canonical-layout.md` `OP-01` to `OP-04` added the layout rule, and its `G-315` chose a planner clause and no worker-protocol clause for that rule. `docs/audits/pragmatic-review-report-v105.md#CR-03` made convention fit read a UI literal a token already holds, closed `landed` by `docs/audits/operator-decisions-20261125-1436-v105-cr01-cr03-landed.md`. Every one of them is closed, and the cards that carried them were verified. The convergence gate:
- **`OP-01`, the writer reads convention fit before writing.** No earlier finding names the writer as convention fit's reader. Canonical layout's `G-315` decided a different rule's placement. Attempted count 0.
- **`OP-02`, readability per card.** `v105 CR-03` reached the held literal and landed as a direct commit, with no card, so it counts zero. No earlier finding names an unheld literal, a name's intent or a three-site repeat per card. Attempted count 0.
- **`OP-03`, the clean PR export.** No earlier finding names it (`E-13`). Attempted count 0.

Neither arm fires. The paperwork gate does not fire either: every earlier cycle on convention fit changed a reference or a skill and converged.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. No card waits for an operator decision. Three consequences go to the coordinator (`## Open at planning`): `review-cycle/SKILL.md` leaves 329 B under its payload target after this round, the routing corpus's strongest non-allowed competitor reads 0.495 on the stand-in against the 0.5 claim threshold, and the release's `./install.sh` links the 31st skill.

Each card's Definition of Done ends in its observable: the source's reading of its finding, and a lead that reads the half of the requirement that reading does not reach.

## Planning base and evidence

- **Base.** The planning base is `d9984a99300a07e58af04ae21680da0bfc641ff3`, the commit of `G-365`..`G-367`. The source was measured at `41700d8c`. `git diff --stat 41700d8c d9984a99` names only `CHANGELOG.md`, `CLAUDE.md`, `docs/current-state-history.md`, `version.txt` and this package's two reports (`E-22`). None is a file a card changes or a reading reads, apart from `CLAUDE.md`'s `- Version:` line, which IMPL-3 does not touch. Every source reading and budget re-run at the planning base prints the source's own values.
- **Trees,** all `git clone --shared` clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/convpr/`:
  - `pbase`, at the planning base.
  - `pplan2`, the faithful stand-in, built on the planning base. `7749a9a0` carries all three cards' bytes in one commit: the source's draft edits for `OP-01` and `OP-02` as `measure/standin_edit.py` (SHA-256 `877fdf1f5c97c06fbfb874e22bc2bad14ef70000b33259488e8e06b0dc8770b0`) writes them, the source's `measure/pr_export_standin.py` (`5e5b4ced…`) as `tools/pr_export.py`, and this planner's stand-in skill and registration (`plan/standin/pr-export/SKILL.md`, then the fixes the census below found). `273fc8d2` and `6cde2014` are the two re-record passes (below).
  - `pplan3`, at `7749a9a0`, where the readers that stay red until the re-record were run.
  - `pplan`, the planner's first stand-in. Its census batch B ran there, on the same bytes as `pplan2` except two lines of `references/convention-fit.md` (deviation 6).
  - `pclone`, at the planning base, ran the staged gate and plan admission over this guide and its Goal doc, staged. It is left in place.

  The stand-ins are planning evidence, not deliverables. A writer may read them and need not follow them. The stand-in tool is not production code (`E-20`), and its owner mapping for two roots is wrong (deviation 3).
- **How the readings ran.** `plan/` below is this planner's folder in that `convpr/` directory, and `measure/` the source author's. Every command runs through `/bin/sh -c` from the tree's root, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`). `plan/readings.py` (SHA-256 `5166cd8f12eb81ccc693b8e1b6ad640e3fb4b234d977db0efce7eeb5955b1f24`) extracts each `Read how` command from the committed source report at the planning base and applies exactly the substitutions its negative controls declare. Its log is `plan/runs/readings-1.jsonl` (`782e6f2b75b241da84b44205234669522b176d065fa91f1022b194ea0f5755fd`). `OP-03`'s two stand-in controls ran with `measure/neg_handlist.py` (`a65084fa…`) and `measure/neg_nomarker.py` (`155d9fd0…`) in place of the tool (`plan/runs/op03-negs.jsonl`). The leads are `plan/leads/L1.cmd` to `L4.cmd` with their `-neg` controls, logged in `plan/runs/leads-3.log` (`6b03cfeca41c781f5ea7b71f0aeb2f9f9a6037b0063c977bd450dcb4b037e17f`), their final form; `leads-1.log` and `leads-2.log` hold earlier drafts. Every run exited 0.
- **Readings at the planning base and on the stand-in** (each card lists its own):
  - `OP-01` prints `False`, then `True`. Its negative control prints `False` at both;
  - `OP-02` prints `{'checks': ['Conventions.', 'Existing code.', 'Existing mechanism.'], '2f_cites_file': True, '2f_enumerates_three': True}`, then `{'checks': ['Conventions.', 'Existing code.', 'Existing mechanism.', 'Readability.'], '2f_cites_file': True, '2f_enumerates_three': False}`. Its negative control prints `'checks': []` at both;
  - `OP-03` prints the source's emission value, then its positive-control value, byte for byte. With `neg_handlist.py` it prints `kept` and `branch_tree` without `docs/audits/security-audit-2025.md`, and with `neg_nomarker.py` `'marker_refused': False`.
- **Budgets,** at the planning base, then on the stand-in `pplan2`:
  - `references/worker-execution-protocol.md` 28,673 → 28,834 B, `references/convention-fit.md` 4,286 → 5,220 B, `impl-verify/SKILL.md` 46,642 → 46,602 B, `review-cycle/SKILL.md` 47,555 → 47,671 B, and the new `pr-export/SKILL.md` 2,221 B. `python3 tools/skill_payload_budget.py` exits 0 at both, with `TARGET_BYTES` 48,000 and `TARGET_EXEMPTIONS` empty. It warns about `impl-guide` (47,953 B, 47 B under the target) at both. No card touches `impl-guide/SKILL.md`.
  - Invocations: `start-impl` 239,269 → 239,430 B, `impl-verify` 239,991 → 239,951 B, `review-cycle` 226,163 → 226,279 B. The delivery ceiling is 264,000 B. The `CLAUDE.md` context one-liner prints `[]` for `references/convention-fit.md` and `pr-export/SKILL.md` at both: neither is on a mandatory path.
  - `python3 tools/context_budget_rerecord.py check --root .` on the card commit `7749a9a0` exits 1 naming exactly `delivery.measured_max_bytes: recorded 239991, live 239951`, `delivery: receipt does not equal live maximum`, `mandated_delivery_round.mandatory_path_bytes: recorded 878110, live 878231` and `mandated_delivery_round.distinct_bytes: recorded 432302, live 432423`. These are the source's figures (`E-23`). `review-cycle`'s +116 B moves none, because `review-cycle` is neither the delivery maximum nor in the mandated chain.
- **The context re-record route, measured on the stand-in** (`plan/runs/rerecord-route.log`). With the card commit `7749a9a0` checked out:
  - a plain `python3 tools/context_budget_rerecord.py apply --root .`, which is what `close-round`'s `context` step runs, exits 2 and writes nothing: `measured_at_commit does not name the current HEAD; refusing to move measured_max_bytes while leaving that provenance line stale (IV-02) — advance it to the wave head first`. The delivery maximum moves, so the close stops at `close:context`, as the 16.12.26 and 16.12.27 rounds did;
  - `apply --advance-provenance` prints `context budget: interim outputs written; provenance is not verified`. It writes `CLAUDE.md` (+1/−1, the delivery figure), `tests/fixtures/skill-behaviour/context-budget.json` (+8/−8) and `tests/test_skill_behaviour.py` (+3/−3). After that commit (`273fc8d2`), the same command prints `context budget: provenance verified; 1 files changed`, the fixture +2/−2. That pass writes `measured_at_commit` naming `273fc8d2` and **31 installed skills**, so it is also `OP-03`'s provenance re-record. After that commit (`6cde2014`), a third pass prints `context budget: provenance verified; 0 files changed`;
  - then `check` prints `context budget: check OK; 0 files changed` and plain `apply` prints `context budget: apply OK; 0 files changed`. Two output commits land.
- **Readers that are red until the re-record.** On the card commit `7749a9a0`, `ContextCostTests`, `PerFileClaimInContextBudgetTests`, `ContextBudgetRerecordTests`, `VersionConsistencyTests`, `RoutingTests`, `UntrustedContentWiringTests`, `tests.test_artifact_roots`, `tests.test_finding_prefix_census`, `StepOwnershipTests` and `tests.test_skill_payload_budget` ran 173 tests and reported `FAILED (failures=24, errors=1)` (`plan/runs/red-before-rerecord.log`): four tests of `tests.test_skill_behaviour.ContextCostTests` (seven failing subtests) and seventeen of `tests.test_context_budget_rerecord.ContextBudgetRerecordTests` (sixteen failing, one erroring). `test_apply_on_unchanged_tree_writes_nothing` runs `apply` on the live tree, so on a stale tree it can write the fixture. On the re-record commit `6cde2014` the same 173 tests pass (`plan/runs/green-after-rerecord.log`). IMPL-3's bytes alone redden none of them: on `pplan`, which carried a re-record of `OP-01` and `OP-02` before the skill was added, `ContextCostTests` passed.
- **Census.** Not the full suite. `plan/classmap.py` (`caff08502ac4e1bfca2aaf127db2a697d4386293c5c253cff396ceaf71e3df8c`) walked every tracked `tests/*.py` with `ast` for definitions that name a Scope path, a Scope skill or an enumerator of skills, tools or documents, transitively and across `from tests.x import y`. `plan/census.py` (`b838444e08a5a8af685091f16af56c4799578d961b32af5858f09a02422fd0d9`) ran the candidates under an audit hook that records every `open` of a Scope file, clearing every `functools` cache between classes. A read made by a child process is not observed.
  - The first run, on `pplan` before the registration fixes, failed exactly the readers the deviations below answer: `ArtifactRootWriterContractTests`, `StepOwnershipTests`' two tests, `FindingPrefixCensusTests`, `RoutingTests`' three known-limit subtests, its false-claim and measured-block tests, and `UntrustedContentWiringTests.test_no_installed_skill_currently_escapes_the_obligation` (`plan/runs/census-A.log`).
  - After the fixes, the 259 candidate classes of the modules that run in at most 12 s ran 2,003 tests on `pplan2` (`plan/runs/census-A3.json`), and the 128 of the modules that run in 12 to 40 s ran 1,509 tests on `pplan` (`plan/runs/census-B2.json`). All pass. Classes of modules slower than 40 s were left to the whole-tree gate.
  - All 91 declared `corpus-sweep` tests of the eleven modules `GATE_COMMANDS` runs pass on `pplan2`, and 44 of them open a Scope file (`plan/runs/census-sweeps.json`).
  - The readers each card's Definition of Done names are the classes that opened that card's files in these runs.
- **Routing, measured on the stand-in.** The first stand-in description claimed `I have a bunch of problems to fix…` at 1.0 (`own`, `and`) and the Review Cycle checkout brief at 0.731 (`checkout`, `cycle`, `then`). The reworded one claims no brief at or above 0.25. A new description moves every token's document frequency, so three `known_limit` ratios moved: `toolkit-help`'s 0.086 → 0.083, `operator-brief`'s 0.207 → 0.205 and `pragmatic-review`'s 0.043 → 0.040, each with the same winner. The strongest non-allowed competitor moved 0.482 → 0.495, `brain-memory` on the `progress-status` brief `How many cards are done out of the total and which wave are we in`. `omissions` and `false_claims` stay 0.
- **Version.** The toolkit read `16.12.35` from `version.txt` at the start of this run, and that is the version recorded above. The coordinator's brief names this package's release as 16.12.36.
- **Whole-tree baseline.** `Ran 6010 tests in 192.5s across 122 modules (0 failed)`: `python3 tools/concurrent_test_run.py`, the 16.12.35 release gate at `41700d8cf03fa4bea433b129d0ec62fa397a1ae9` on this host. `python3 tools/round_evidence.py gate-reuse --root . --measured 41700d8c… --head d9984a99…` exits 1, naming six changed gate inputs, among them `CLAUDE.md` (`plan/runs/gate-reuse.txt`). So no run is reused, and the round's own integrated whole-tree run, at its result commit, is its measurement. Collection alone, `unittest` discovery with nothing run, finds 6,018 tests in 122 modules at the planning base. On this host `tests.test_brain_memory_contract` runs 63 of its 71, so the planning base is expected to run 6,010. IMPL-3 adds `tests/test_pr_export.py`, so the round's count rises by that module's tests.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261128-1300-conventions-and-pr-export.md#G-365` (D1-A): close both convention gaps, the writer up front and readability per card in `impl-verify`.
- `#G-366` (D2-A): a new skill plus a tool that prepares a clean PR for a company repository and pushes only on command, never with force.
- `#G-367`, the coordinator's thirteen defaults in continuous mode, for Mateusz's review, as the source's `G-DECISION` row lists them, with P1 to P6 not promoted.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. Delegated writers now run the skills-runtime venv interpreter (v110, v111).
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. IMPL-3 creates the one new module, `tools/pr_export.py`, and its Context says why no existing tool suffices. Its path follows `references/canonical-layout.md`: `CLAUDE.md`'s structure keeps CLIs in `tools/`, skills in `<name>/SKILL.md` and tests in `tests/`.

**Deviations from the source, with reasons.** Each one is a place a live reader requires that the source's Area cell does not name. None narrows a requirement:
1. **`review-cycle/SKILL.md` gains one step-table row.** `tests.test_continuous_mode_contract.StepOwnershipTests.test_every_shipped_tool_is_claimed_by_a_step` requires every `tools/*.py` to be claimed by a row of `## Which tool performs each step of a round`. The stand-in row, `| export product changes onto a clean local PR branch | `<resolved-toolkit>/tools/pr_export.py`, via `/pr-export` |`, is +116 B and sits above the operator act "push a branch or publish anything", which it leaves an operator act.
2. **`AGENTS.md`'s `## Skills` table gains the skill.** `tests.test_version_consistency.VersionConsistencyTests.test_every_discovered_skill_is_named_in_each_documents_inventory_region` reads `README.md`'s and `AGENTS.md`'s `## Skills` and `CLAUDE.md`'s `## Skill map`. The stale "29-skill" lines stay out of scope, as the source says.
3. **The owners of two uncoded roots.** `C-05` binds each of `docs/learnings/`, `docs/context/`, `docs/specs/` and `docs/handover/` to its owner's text. Measured at the planning base, `grep -c` finds `docs/learnings/` 3 times in `session-learnings/SKILL.md` and `docs/specs/` once in `operator-brief/SKILL.md`, but `docs/context/` 0 times in `session-wrap-up/SKILL.md` and `docs/handover/` 0 times in `handover/SKILL.md`, the stand-in's owners. `docs/context/` is written by `learn-project/SKILL.md` (lines 57, 245 and 298–323), and the only tracked text naming `docs/handover/` is `tools/terminal_recovery.py:451`. IMPL-3 binds those two roots to those two files, so the owner test the source asks for can exist.
4. **Two test modules join IMPL-3's Scope.** `tests/test_artifact_roots.py`'s `ArtifactRootWriterContractTests` classifies every installed skill as a lifecycle writer or not, and `pr-export` writes no lifecycle artifact, so it joins `NON_WRITER_SKILLS`. `tests/test_finding_prefix_census.py` refuses any `(?:A|B|C|D…)` alternation holding `CR` that differs from the guard's eleven finding classes. `G-367` (10) and `C-06` choose exactly four, so the tool's scan is declared as an exclusion of the other seven, `CONV`, `LCR`, `LEG`, `PR`, `PROD`, `UX` and `VAULT`. The census's own scratch run copies the excluded files, so `tools/pr_export.py` joins its copy list too. Hiding the alternation from the census instead is refused.
5. **`tests/fixtures/skill-behaviour/routing-briefs.json` joins IMPL-3's Scope.** The new description moves three recorded `known_limit` ratios and the `measured` block (`## Planning base and evidence`). They are re-derived from a live measurement. No brief string, threshold or other skill's description changes.
6. **The source's stand-in file differs from its own edit script.** `measure/standin/references/convention-fit.md` (5,227 B) still reads "the three checks" and "A duplication the citing skill already records". `measure/standin_edit.py` writes "the four checks" and "A miss the citing skill already records" (5,220 B, `E-23`). `pplan2` uses the script's output, which the source's requested outcome describes. IMPL-2's lead reads "the four checks" and fails on the stale file.
7. **The second commit is two commits.** `OP-01` and `OP-02` owe the re-record "in a second commit". The delivery maximum moves, so close-round's plain `apply` refuses (IV-02), and the two-pass route lands two output commits (`## Planning base and evidence`). It is the route `G-367` (2) names and `CLAUDE.md`'s "keep each mandatory-path file byte-neutral" note describes.
8. **Leads beside the source's readings.** IMPL-1's lead reads the convention-fit opening and the protocol's bytes. IMPL-2's reads check 4's exemptions, its three-site count, the opening's "four checks", the recording's areas and `impl-verify`'s bytes. IMPL-3's read the registration and the script-mode start. They add readings and change no source value.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **Two agents in one wave.** IMPL-1 and IMPL-2 both edit `references/convention-fit.md`, so they share Agent 1, IMPL-1 first. IMPL-3's files are disjoint from theirs, so Agent 2 runs it beside them.
2. **The four wave relations, derived:**
   - Relation 1: no card records a measurement over another card's bytes. IMPL-1's lead prints the protocol's bytes, which only IMPL-1 changes, and IMPL-2's lead prints `impl-verify/SKILL.md`'s, which only IMPL-2 changes. IMPL-3's routing figures read `description:` frontmatter, which neither sibling edits. Every figure is read at the round's result commit.
   - Relation 2: no card extends an artifact another creates this round.
   - Relation 3, derived by running the readers that write the values. On the stand-in's card commit, `context_budget_rerecord.py check` names the three delivery figures IMPL-1 and IMPL-2 move, and the re-record's second pass writes the skill count IMPL-3 moves. Under `impl-guide/SKILL.md` Step 4 the context-budget re-record is the integration writer's step, so it orders no card. The routing fixture's values move only with IMPL-3's description. `skill_payload_budget.py` exits 0 with `TARGET_EXEMPTIONS` empty. `tests/test_artifact_roots.py`'s legacy-literal fingerprints cover none of the changed lines: the stand-in passes with `impl-verify/SKILL.md`'s and `review-cycle/SKILL.md`'s fingerprints unchanged.
   - Relation 4: no card removes anything.
3. **No claim conflicts.** IMPL-1 claims the writer's sentence and the opening clause. IMPL-2 claims check 4, the preamble, the recording and 2f. IMPL-3 claims the skill, the tool and the registration. Every observable holds on the stand-in, where all three are applied together.
4. **Tiers.** All three cards are `standard`, so both agents are `standard`, which X-10 sends to Codex Luna. None is `high`: no card on these subjects recorded `failed` or `partial`, and no card creates a mechanism another card depends on. `tools/pr_export.py` is a standalone CLI. None is `economy`: IMPL-2 edits verification text, which never goes below `standard`, and IMPL-1 shares its agent. IMPL-3 writes a tool with tests and seven registrations. ⚠️ severity selects no tier.
5. **One card for `OP-03`.** The tool, its tests, the skill and the registrations are one requirement. They share no file with the other cards and are verified together by the source's reading. Splitting them would order a registration card after the tool for no shared file.
6. **The two-pass re-record (`G-367` (2)).** No writer runs the re-record. The integration owner's two-pass route lands it after the wave, once for all three cards (deviation 7).
7. **Scope floor, derived.** Each Area cell's tracked paths are covered or named:
   - `OP-01`'s Area names `references/worker-execution-protocol.md` and `references/convention-fit.md` (IMPL-1), and `tests/fixtures/skill-behaviour/context-budget.json`. `OP-02`'s names `references/convention-fit.md`, `impl-verify/SKILL.md` (IMPL-2) and the same fixture. The fixture is left out of both with its reason: it is the integration owner's re-record output, which `round_evidence.context_rerecord_targets()` admits to the integration boundary with `tests/test_skill_behaviour.py` and `CLAUDE.md`. It is never a card's, because a delegated writer never commits and the re-record measures committed bytes.
   - `OP-03`'s names `pr-export/SKILL.md`, `pr-export/references`, `tools/pr_export.py`, `tests/test_pr_export.py`, `tests/fixtures/skill-behaviour/families.json`, `CLAUDE.md` and `README.md` (IMPL-3), and the context fixture, left out for the same reason. Deviations 1, 2, 4 and 5 add `review-cycle/SKILL.md`, `AGENTS.md`, `tests/test_artifact_roots.py`, `tests/test_finding_prefix_census.py` and `tests/fixtures/skill-behaviour/routing-briefs.json`.
   - The tracked `tests/*.py` that name each Scope path were read. Apart from the two modules above, every reader passes on the stand-in with no test edited, so no other test module joins a Scope.
8. **Gate reader.** No Scope names a module that `GATE_COMMANDS` runs as a whole `markdown-*` reader, so no card carries `**Gate reader:**`.
9. **Whole-tree readers, named.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So each Definition of Done names every reader class the census measured opening its files, and the corpus sweeps whose live subject holds them. IMPL-3's new test module is read by `ProseAssertionSubjectTests`, so its tests compare exact values and declare a prose subject only where the text is the subject (`CLAUDE.md`, gotcha "A behavioural test that reads fixture text is still checked as prose").
10. **Self-application.** This cycle's target is the toolkit. The installed skills resolve to the primary checkout, so no closing re-audit is owed. The first writer brief that carries IMPL-1's sentence is the next round's, after this release is installed.

Source assumptions carried into the cards:
- A-01: a writer that reads the protocol's conditional sentence opens convention fit before writing new code. It is not measured here (P6, not promoted).
- A-02: one squashed commit per build suits the corporate review flow.
- A writer may word every line differently from the stand-in. Each reading and lead keys on a heading pair, a path, a bold check label, an exemption token, a JSON key, an exit status or a byte count, never on the stand-in's sentences.

## Open at planning

- The coordinator writes the parent cycle plan `docs/impl-guides/review-cycle-direct-change-20261128-1302.md` and this package's live ledger after this guide (`round_close.py ledger-init`). Neither exists at the planning base.
- The coordinator commits this package and prepares its wave only with no other wave, close-round or protected owner in flight, and no commit lands between the wave's cut and its close, except the integration owner's two re-record commits.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`, and this planning run's environment carries that session id (`CLAUDE_CODE_SESSION_ID`). A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act, or runs the agents natively at their tier.
- **No writer runs the re-record or its red readers.** Once IMPL-1's sentence or IMPL-2's 2f edit is in Agent 1's tree, `tests.test_skill_behaviour.ContextCostTests` and `tests.test_context_budget_rerecord.ContextBudgetRerecordTests` fail, and `test_apply_on_unchanged_tree_writes_nothing` can write `tests/fixtures/skill-behaviour/context-budget.json` in the worktree. If a run leaves that path modified, restore it with `git checkout -- tests/fixtures/skill-behaviour/context-budget.json` before the next commit, and record it as a deviation. The final gate runs both after the re-record.
- **`review-cycle/SKILL.md`'s payload headroom.** After this round it leaves about 329 B under the 48,000 B target, below the 500 B warning floor, so `skill_payload_budget.py` warns and exits 0, as it already does for `impl-guide`. The next card that grows `review-cycle/SKILL.md` needs a byte-neutral trim beside it or Mateusz's decision on the target. This round needs neither.
- **The routing margin.** On the stand-in, the strongest non-allowed competitor is `brain-memory` at 0.495 of the `progress-status` winner, against the 0.5 claim threshold. IMPL-3's wording can push it over. The repair is in `pr-export`'s own `description:`, never a brief, an allowance or the threshold.
- **Activation.** The release's `./install.sh` in the primary checkout links `pr-export` as the 31st skill. That is the release step, not a card's.
- If an integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
- At the baseline the slowest modules of the whole-tree gate on this host were `tests.test_terminal_owner` (172.9 s), `tests.test_round_close_outcome_recovery_2` (163.7 s) and `tests.test_wave_driver_2` (157.0 s), at `jobs` 18. They run against the 1,800 s module bound. A timeout or error under load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the one 16.12.36 release step (`G-162`, `G-175`), after every card is verified and `CLAUDE.md`'s readers run.
- Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. Its `convpr/` folder holds this guide's planning evidence and the source's.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 60 refs `finding_guard.py open` lists at the planning base;
- P1 to P6, not promoted (`G-367`): a wider ID scan, Linux and Windows home paths, a `CLAUDE.md`/`AGENTS.md` warning, per-commit history, log and consumer-copy detection, and a behavioural readability acceptance;
- pushing, opening a PR or any remote call by the tool, and rewriting any existing history;
- `references/review-areas.md`, `pragmatic-review`'s checks, a new IV Type, a per-language style list, `start-impl/SKILL.md`, the generated brief tail in `tools/wave_driver.py`, any family ceiling and the payload target;
- the stale "29-skill" lines in `CLAUDE.md` `## Purpose` and `AGENTS.md`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-01` | `wave_driver.py prepare` renders every writer brief from `tools/context_packet.py full-prefix`, whose first bytes are `references/worker-execution-protocol.md`. A writer reads Step 4 item 1, which sends it to `references/convention-fit.md` when its card adds code, before it writes. The card's verifier runs the same checks in `impl-verify` 2f. IMPL-1, Agent 1 | `OP-01`'s reading over `full-prefix`'s stdout; IMPL-1's lead | Orchestrator integration owner, whose re-record lands `mandated_delivery_round` |
| `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-02` | A fresh `/impl-verify` reads 2f for each attempted card that adds code, then every check of `references/convention-fit.md`, check 4 included, and records each miss as an `IV-nn` of Type `Convention fit` on the card's `**Convention fit:**` line. The reviews that cite convention fit reach check 4 through the same file. IMPL-2, Agent 1 | `OP-02`'s reading; IMPL-2's lead | Orchestrator integration owner, whose re-record lands `delivery.measured_max_bytes` |
| `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-03` | An operator runs `/pr-export`. The skill runs `tools/pr_export.py plan --json`, prints cut, kept and warnings, asks for the branch name and message, runs `build`, prints the kept list and `git diff --stat`, names `/latest-changes-review`, and prints the push and `gh pr create` commands. The tool reads the toolkit's readers, writes one branch through a temporary index and touches nothing else. IMPL-3, Agent 2 | `OP-03`'s reading; IMPL-3's two leads; `tests/test_pr_export.py` | Orchestrator integration owner, whose re-record lands the 31-skill provenance |

The production callers of `OP-01` and `OP-02` are instruction text a session reads, and the cards' readings read that text and the brief prefix. A real writer reading the sentence, and a real verifier raising a readability `IV-nn`, are P6 and not exercised inside the cycle. `OP-03`'s tool runs inside the cycle on synthetic repositories only: no test or reading opens a consumer repository.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A read-only export CLI that derives the toolkit-owned path set from the readers that own each root, imports what code owns and binds each uncoded root to its owner's text by a test | IMPL-3 | `tools/pr_export.py`, `tests/test_pr_export.py` | IMPL-3 (`pr-export/SKILL.md`) |

**Note:** IMPL-3 creates the tool and its skill in one agent, the tool first.

## Cards

### IMPL-1: the worker protocol's Step 4 item 1 sends a writer to `references/convention-fit.md` before it writes a card's new code, and convention fit's opening names the writer

**Source:** `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — convention fit up front and per card
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6010 tests in 192.5s across 122 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `41700d8cf03fa4bea433b129d0ec62fa397a1ae9` on this host by the 16.12.35 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_skill_behaviour` 9.4 s (293 tests), `tests.test_lightweight_contract` 11.5 s (130 tests), `tests.test_runtime_execution_contract` 7.2 s (316 tests), `tests.test_falsifiable_card_contract` 4.3 s (210 tests), `tests.test_finding_guard` 36.5 s (178 tests), `tests.test_context_budget_rerecord` 26.9 s (28 tests), `tests.test_codex_runtime` 8.6 s (23 tests), `tests.test_protected_runtime_record` 9.5 s (79 tests), `tests.test_full_measurements_contract` 0.6 s (17 tests), `tests.test_tests_review_contract` 0.6 s (83 tests), `tests.test_report_content_contract_2` 17.1 s (113 tests), `tests.test_lifecycle_gate_dispatch` 36.4 s (120 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Every writer brief starts with `references/worker-execution-protocol.md`'s exact bytes, through `tools/context_packet.py full-prefix`, the sequential fallback included (`E-14`). Neither that protocol nor `start-impl/SKILL.md` names convention fit (`E-10`: `grep -c` prints `0` and `0`). So a writer learns the host's naming, reuse and mechanism rules only from a verifier's `IV-nn`, a full repair round later. The source asks for one conditional sentence in Step 4 item 1, read only when the card adds code, and one clause in convention fit's opening that names the writer as a reader of the card subject. The writer records nothing: the verifier's `**Convention fit:**` line stays the record. `start-impl/SKILL.md` stays unchanged, because it sits 451 B under the payload target and the orchestrator writes no code (`G-367` (1)).

#### Reading at guide time

`docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-01` — Read how: `python3 -c "import subprocess as S;t=S.run(['python3','tools/context_packet.py','full-prefix','--toolkit-root','.'],capture_output=True,text=True,check=True).stdout;s=t.index(chr(10)+'### Step 4: Implement');e=t.index(chr(10)+'### Step 5: ',s);print(any('references/convention-fit.md' in l for l in t[s:e].split(chr(10))))"` — from the toolkit root; proxy: the Step 4 section between `### Step 4: Implement` and `### Step 5: `, located with `str.index` in the prefix's stdout, and the reference path as a substring of its lines; negative control: the same command with `### Step 5: ` and `### Step 6: ` in place of the two headings → False, exit 0, at `41700d8c` and on the stand-in (E-23); positive control: the stand-in → True

Value at emission: `False` at `41700d8c` (E-14); after this finding: True

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead reads the half the cell does not reach, and the final close runs it too:

`references/convention-fit.md` — From the repository root run `python3 -c "p='references/convention-fit.md';c=open(p,encoding='utf-8').read();o=c[:c.index(chr(10)+'## ')].lower();print('writer' in o,len(open('references/worker-execution-protocol.md','rb').read()))"`. It prints whether convention fit's opening, the text before its first `## ` heading, names a writer, and the protocol's byte count. proxy: the lowercase token `writer` as a substring of the opening located with `str.index`, and `len` of the file's bytes; negative control: the same command with `p='references/canonical-layout.md'` (`plan/leads/L1-neg.cmd`), a reference whose opening names no writer → `False 28834` on the stand-in and `False 28673` at the planning base.

Re-run at the planning base `d9984a99`:
- the cell's command prints `False`, exit 0, and its negative control `False`;
- on the stand-in `pplan2` (`6cde2014`) the cell prints `True`, the source's positive-control value, and its negative control `False`;
- the lead prints `False 28673` at the planning base and `True 28834` on the stand-in.

#### What to do

1. **`references/worker-execution-protocol.md`, `### Step 4: Implement` item 1.** Add one conditional sentence to item 1: when the card adds code, read `references/convention-fit.md` before writing it and hold that code to its checks; the card's verifier runs the same checks. Name the reference by that exact path inside Step 4, so `full-prefix`'s Step 4 section carries it. Write it as a condition of item 1, never as a new numbered item or a new section, and add no other byte to the protocol.
2. **`references/convention-fit.md`, its opening paragraph.** Name the writer as a reader of the card subject: the subject "one attempted card's new code" is the code a writer applies the checks to before writing. Keep every other subject and the rest of the opening; IMPL-2 rewrites "the three checks" in the same paragraph afterwards.
3. Change no byte of `start-impl/SKILL.md`, `tools/wave_driver.py` or `tools/context_packet.py`. The sentence reaches every writer through the existing prefix.

Reuse:
- the prefix that carries it: `grep -n 'worker-execution-protocol' tools/context_packet.py` → hit, line 32;
- the source's stand-in sentence and clause, `measure/standin_edit.py`, +161 B and +51 B. It is evidence a writer may read.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Do not run `tests.test_context_budget_rerecord` or `tests.test_skill_behaviour.ContextCostTests` once the sentence is in the tree: tests of both are red until the integration owner's re-record, and one can write the fixture (`## Open at planning`).

#### Scope
- Files: `references/worker-execution-protocol.md`, `references/convention-fit.md`
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints `True` at the round's result commit, where the planning base prints `False`. Its negative control prints `False`.
- [ ] The lead prints `True <b>`, with `b` the protocol's byte count at the result commit, where the planning base prints `False 28673`. Its negative control prints `False <b>`.
- [ ] Step 4 item 1 carries the sentence as a condition of the item: the numbered lines of `full-prefix`'s Step 4 section, up to `### Step 5: `, read `1` to `12` at the round's result commit as at the planning base, and no new `### ` or `## ` heading appears in the protocol.
- [ ] Between the round's wave base, which `close-round` records as `base`, and its result commit, `git diff --stat <base> <result> -- start-impl/SKILL.md tools/wave_driver.py tools/context_packet.py` prints nothing.
- [ ] `references/convention-fit.md` stays on no mandatory path: the `CLAUDE.md` context one-liner prints `[]` for it at the round's result commit.
- [ ] The whole-tree readers measured to open the card's files pass at the round's result commit:
  - `tests.test_codex_native_flow`: `NativeFlowTests`;
  - `tests.test_codex_runtime`: `RuntimeSelectionTests`;
  - `tests.test_codex_thread`: `BufferedWireTests`, `CodexThreadTests`, `DirectWriterLaunchTests`;
  - `tests.test_context_budget_rerecord`: `ContextBudgetRerecordTests` (after the integration owner's re-record);
  - `tests.test_context_packet`: `LosslessContextPacketTests`;
  - `tests.test_falsifiable_card_contract`: `CardWalkEvidenceGroupTests`, `CoverageFloorLimitTests`, `MandatoryCardWalkTests`, `ProbeConditionedWalkTests`, `ProbePlanCostAndPilotTests`;
  - `tests.test_finding_guard`: `FindingGuardTests`;
  - `tests.test_full_measurements_contract`: `AcceptanceSweepOwnershipTests`;
  - `tests.test_gate_depth`: `AdmittedGateDepthTests`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests`, `IndependentMeasurementRoutingTests`;
  - `tests.test_inner_redispatch`: `HuntBriefLaunchTests`, `InnerRedispatchTests`;
  - `tests.test_launch_outcome_routes`: `LaunchOutcomeRouteTests`;
  - `tests.test_launch_preconditions`: `ManagedCodexLauncherTests`;
  - `tests.test_lifecycle_gate_dispatch`: `InstalledToolkitRecipeSweepTests`;
  - `tests.test_lightweight_contract`: `GateRepetitionBoundTests`, `LightweightContractTests`, `ObservableProhibitionContractTests`, `RepeatableArtifactTests`, `RestartedAgentReadsItsWorktreeTests`, `WholeTreeOncePerRoundTests`;
  - `tests.test_protected_codex_flow`: `ProtectedDispatchFlowTests`;
  - `tests.test_protected_gate_evidence`: `SameHeadGateEvidenceTests`;
  - `tests.test_protected_runtime_record`: `ProtectedRuntimeRecordTests`;
  - `tests.test_report_content_contract_2`: `LandedDecisionContractTests`, `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests`;
  - `tests.test_review_cycle_phase_contract`: `ContractShapeTests`;
  - `tests.test_round_close_outcome_recovery_3`: `PartialSourceRecoveryTests`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`, `HarnessConstraintInstructionTests`, `ManagedProbeWorkspaceContractTests`, `RuntimeExecutionContractTests`;
  - `tests.test_skill_behaviour`: `AgentRecoveryBriefTests`, `BehaviouralRulePlacementTests`, `ContextCostTests` (after the integration owner's re-record), `DetachedLaunchBoundaryTests`, `ReadOnlyAgentClassTests`, `RequiredEvidenceTests`, `RuntimeActionConsumerTests`, `StableWorkerProtocolTests`, `StandaloneMandatedGateRuleTests`;
  - `tests.test_terminal_bootstrap_sandbox`: `TerminalBootstrapSandboxTests`;
  - `tests.test_tests_review_contract`: `TestsReviewDurationLensTests`, `TestsReviewFlakeLensTests`, `TestsReviewHostReproducibilityLensTests`, `TestsReviewLaneLensTests`;
  - `tests.test_wave_driver_routes`: `WaveDriverRouteTests`;
  - `tests.test_worker_terminal_record`: `BackgroundLaunchExclusionTests`, `WaveGateRecordTests`;
  - `tests.test_workflow_codex_reports`: `ThreadListingTests`;
- [ ] The corpus sweeps whose live subject holds the card's files pass at the round's result commit:
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests.test_every_gate_document_states_what_its_coverage_floors_cannot_see`, `CoverageFloorLimitTests.test_no_documented_coverage_floor_includes_a_test_path`, `CoverageFloorLimitTests.test_the_limit_is_stated_outside_the_mirrored_block`;
  - `tests.test_finding_guard`: `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`, `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`, `FindingGuardTests.test_no_line_a_reader_is_shown_is_quoted`, `FindingGuardTests.test_no_quoted_range_overlaps_or_runs_past_the_document`, `FindingGuardTests.test_no_tracked_lifecycle_artifact_in_this_repository_is_refused`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests.test_the_rule_has_exactly_one_home`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lightweight_contract`: `LightweightContractTests.test_every_reference_citation_inside_a_reference_resolves`, `LightweightContractTests.test_every_reference_is_cited_by_an_active_instruction`, `ObservableProhibitionContractTests.test_every_expected_effects_author_reaches_all_four_prohibitions`, `RepeatableArtifactTests.test_no_active_instruction_mints_a_name_from_its_predecessor`, `RepeatableArtifactTests.test_no_active_instruction_names_a_fixed_output_path`;
  - `tests.test_report_content_contract_3`: `ImplementationAuthorshipBindingTests.test_a_binary_document_under_docs_does_not_break_the_authorship_sweep`;
  - `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests.test_the_effort_rule_has_exactly_one_home`, `ExecutionPlanTierTests.test_the_uplift_rule_has_exactly_one_home`, `ManagedProbeWorkspaceContractTests.test_active_instructions_expose_no_lower_level_probe_route`, `ManagedProbeWorkspaceContractTests.test_every_documented_managed_route_uses_the_fixed_grammar`, `ManagedProbeWorkspaceContractTests.test_no_active_instruction_contains_an_executable_clone_route`;
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- A writer whose card adds no code reads no new instruction: the sentence opens with its condition, and the stand-in's Step 4 lines before and after the sentence are byte-identical to the planning base's.
- The sentence reaches the sequential fallback too: `full-prefix` is the only source of the protocol's bytes in a brief, so the OP-01 reading over its stdout reads what every writer receives.
- Not testable inside the cycle, and why: whether a writer actually opens convention fit before writing is A-01, measured only by later verifications (P6, not promoted).

#### Test scenarios
- **Unit:** the source's reading prints `True` over `full-prefix`'s stdout; with the Step 5 and Step 6 headings in place of Step 4 and Step 5 it prints `False`, so a sentence placed in Step 5 would fail it.
- **Integration:** the readers above pass with IMPL-2's bytes in the same tree, and after the integration owner's re-record `ContextCostTests` passes, which fails if the recorded `mandated_delivery_round` figures do not match the live chain.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2

### IMPL-2: convention fit gains check 4, Readability, its preamble reaches every literal the subject adds, and `impl-verify` 2f runs every check of the file

**Source:** `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — convention fit up front and per card
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6010 tests in 192.5s across 122 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `41700d8cf03fa4bea433b129d0ec62fa397a1ae9` on this host by the 16.12.35 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_skill_behaviour` 9.4 s (293 tests), `tests.test_lightweight_contract` 11.5 s (130 tests), `tests.test_runtime_execution_contract` 7.2 s (316 tests), `tests.test_falsifiable_card_contract` 4.3 s (210 tests), `tests.test_finding_guard` 36.5 s (178 tests), `tests.test_context_budget_rerecord` 26.9 s (28 tests), `tests.test_artifact_roots` 1.2 s (3 tests), `tests.test_skill_payload_budget` 0.3 s (31 tests), `tests.test_project_context_contract` 0.5 s (23 tests), `tests.test_report_content_contract_2` 17.1 s (113 tests), `tests.test_lifecycle_gate_dispatch` 36.4 s (120 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Per card, `impl-verify` 2f enumerates convention fit's three checks (`E-11`). They reach a literal only when an existing token or constant already holds its value (`E-08`). Intent-revealing names, a new unnamed magic value and a value repeated without being shared are judged only by whole-tree review prose, areas 1, 3 and 9 of `references/review-areas.md` (`E-09`). So a card can ship `if attempts > 5`, `def handle(data2)` or `0.23` typed in three new modules, and it verifies clean. `impl-verify` is the delivery maximum at 239,991 B. The floor `ceiling ≥ max × 1.10` under the 264,000 B ceiling admits at most 240,000 B, so its path can grow by 9 B (`E-15`). The source puts the check in convention fit, which is on no mandatory path (+883 B), and shortens 2f so it reaches every check (−40 B) (`C-03`, `G-367` (3)).

#### Reading at guide time

`docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-02` — Read how: `python3 -c "import re;c=open('references/convention-fit.md',encoding='utf-8').read();k=c[c.index(chr(10)+'## Checks'):c.index(chr(10)+'## Recording')];v=open('impl-verify/SKILL.md',encoding='utf-8').read();f=v[v.index(chr(10)+'#### 2f. Convention fit'):v.index(chr(10)+'### Step 3: ')];print({'checks':re.findall(r'(?m)^[0-9]+[.] [*][*]([^*]+)[*][*]',k),'2f_cites_file':'references/convention-fit.md' in f,'2f_enumerates_three':'declared libraries' in f})"` — from the toolkit root; proxy: the `## Checks` section up to `## Recording` and the 2f section up to `### Step 3: `, located with `str.index`, the numbered labels read by a regular expression over line starts, and the two 2f values as substrings; negative control: the same command reading `## Inputs` up to `## Checks` → `checks` [], at `41700d8c` and on the stand-in (E-23); positive control: the stand-in → {'checks': ['Conventions.', 'Existing code.', 'Existing mechanism.', 'Readability.'], '2f_cites_file': True, '2f_enumerates_three': False}

Value at emission: {'checks': ['Conventions.', 'Existing code.', 'Existing mechanism.'], '2f_cites_file': True, '2f_enumerates_three': True} at `41700d8c`; after this finding: {'checks': ['Conventions.', 'Existing code.', 'Existing mechanism.', 'Readability.'], '2f_cites_file': True, '2f_enumerates_three': False}

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead reads the half the cell does not reach, and the final close runs it too:

`references/convention-fit.md` — From the repository root run `python3 -c "p='references/convention-fit.md';c=open(p,encoding='utf-8').read();b=chr(96);i=c.find(chr(10)+'4. ');k=c[i:c.find(chr(10)+'## ',i)] if i>=0 else '';r=c[c.find(chr(10)+'## Recording'):c.find(chr(10)+'## Measured cases')];print({'opening_four':'the four checks' in c[:c.index(chr(10)+'## ')],'exempt':all(b+t+b in k for t in ('0','1','-1')),'three_sites':'three or more' in k,'step3':'### Step 3' in k,'recording_areas':'1, 3 or 9' in r,'impl_verify_bytes':len(open('impl-verify/SKILL.md','rb').read())})"`. It prints whether the opening says "the four checks", whether check 4 exempts `0`, `1` and `-1`, names three or more sites and cites `### Step 3`, whether `## Recording` names areas 1, 3 and 9, and `impl-verify/SKILL.md`'s byte count. proxy: check 4 located as the text from the first line starting `4. ` up to the next `## ` heading with `str.find`, `## Recording` located up to `## Measured cases`, the three exempt numbers as code spans built with `chr(96)`, and the other tokens as substrings; negative control: the same command with `p='references/canonical-layout.md'` (`plan/leads/L2-neg.cmd`), a reference with no check 4 and no `## Recording` → every boolean `False`, with `impl-verify`'s live byte count.

Re-run at the planning base `d9984a99`:
- the cell's command prints `{'checks': ['Conventions.', 'Existing code.', 'Existing mechanism.'], '2f_cites_file': True, '2f_enumerates_three': True}`, exit 0, and its negative control `{'checks': [], '2f_cites_file': True, '2f_enumerates_three': True}`;
- on the stand-in `pplan2` the cell prints `{'checks': ['Conventions.', 'Existing code.', 'Existing mechanism.', 'Readability.'], '2f_cites_file': True, '2f_enumerates_three': False}`, the source's positive-control value, and its negative control `{'checks': [], '2f_cites_file': True, '2f_enumerates_three': False}`;
- the lead prints `{'opening_four': False, 'exempt': False, 'three_sites': False, 'step3': False, 'recording_areas': False, 'impl_verify_bytes': 46642}` at the planning base and every boolean `True` with `'impl_verify_bytes': 46602` on the stand-in. Its negative control prints every boolean `False` at both.

#### What to do

1. **Check 4, `**Readability.**`,** numbered after check 3 in `## Checks`, with the bold label `Readability.`:
   - each new name states its role in the domain, never its type, its position or a private abbreviation, so a newcomer reading the call site understands it without opening the definition;
   - a new literal whose meaning its site does not state, such as a threshold, a limit, a duration, an identifier or a status string, gets a name: a constant, an enum case or a named argument;
   - one value with one meaning at three or more sites, in the subject or across the subject and the host, is one shared constant. Cite the count of `references/worker-execution-protocol.md` `### Step 3` rather than stating a rule of your own (`C-04`);
   - not a miss: `0`, `1`, `-1`, an empty string or collection, a literal at a site that names it (a keyword argument, a constant's definition, an enum case), a test's own input or expected value, and copy the repository's localisation owns. Write the three numbers as code spans, `` `0` ``, `` `1` `` and `` `-1` ``.
2. **The `## Checks` preamble** reaches every inline literal the subject adds: the held spacing, size, font size or colour stays, and every other value check 4 reads joins it.
3. **The opening** says "the four checks" where it says "the three checks", in the same paragraph IMPL-1 edits.
4. **`## Recording`:** the duplication bullet covers any miss the citing skill already records, `impl-verify` 3a or a review's area 1, 3 or 9, which stays that finding and this check cites it. Keep "`pragmatic-review` keeps checks 2 and 3 only" byte for byte, and keep the per-card bullet: each miss is still an `IV-nn` with Type `Convention fit` on the card's existing `**Convention fit:**` line.
5. **`impl-verify/SKILL.md` `#### 2f. Convention fit`:** "conventions, existing code and declared libraries, per `references/convention-fit.md`" becomes "every check of `references/convention-fit.md`". The line keeps "When an attempted card adds code:" and "each miss an `IV-nn` naming the card", and the file shrinks (the stand-in: −40 B).
6. Change no byte of `references/review-areas.md`, `pragmatic-review/SKILL.md`, `references/pragmatic-review-areas.md`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md` or `latest-changes-review/SKILL.md`. They reach check 4 through convention fit.

Reuse:
- the count check 4 cites: `grep -n '3+ occurrences' references/worker-execution-protocol.md` → hit, `### Step 3: Choose the fix level`;
- the measured cases table stays as it is; the source's stand-in, `measure/standin_edit.py`, carries every step at +883 B and −40 B. It is evidence a writer may read.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Do not run `tests.test_context_budget_rerecord` or `tests.test_skill_behaviour.ContextCostTests`: with 2f shorter, tests of both are red until the integration owner's re-record (`## Open at planning`).

#### Scope
- Files: `references/convention-fit.md`, `impl-verify/SKILL.md`
- Dependencies: none

#### Definition of Done
- [ ] `OP-02`'s reading prints `{'checks': ['Conventions.', 'Existing code.', 'Existing mechanism.', 'Readability.'], '2f_cites_file': True, '2f_enumerates_three': False}` at the round's result commit, where the planning base prints `{'checks': ['Conventions.', 'Existing code.', 'Existing mechanism.'], '2f_cites_file': True, '2f_enumerates_three': True}`. Its negative control prints `'checks': []`.
- [ ] The lead prints `'opening_four'`, `'exempt'`, `'three_sites'`, `'step3'` and `'recording_areas'` all `True` and `'impl_verify_bytes'` below 46,642, where the planning base prints every boolean `False` and 46,642. Its negative control prints every boolean `False`.
- [ ] Check 4 carries each of the four parts `#### What to do` step 1 names: the name rule, the unnamed-literal rule, the three-site rule citing `### Step 3`, and all seven exemptions.
- [ ] `grep -c 'keeps checks 2 and 3 only' references/convention-fit.md` prints `1`, and ``grep -c 'Type `Convention fit`' references/convention-fit.md`` prints `1`, at the round's result commit, as at the planning base.
- [ ] `impl-verify/SKILL.md` is at most 48,000 B, and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] Between the round's wave base and its result commit, `git diff --stat <base> <result> -- references/review-areas.md pragmatic-review/SKILL.md references/pragmatic-review-areas.md extended-code-review/SKILL.md redo-code-review/SKILL.md latest-changes-review/SKILL.md` prints nothing.
- [ ] After the integration owner's re-record, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and the recorded `delivery.measured_max_bytes` equals `impl-verify`'s live invocation bytes.
- [ ] The whole-tree readers measured to open the card's files pass at the round's result commit:
  - `tests.test_artifact_roots`: `ArtifactRootWriterContractTests`;
  - `tests.test_codex_native_flow`: `NativeFlowTests`;
  - `tests.test_context_budget_rerecord`: `ContextBudgetRerecordTests` (after the integration owner's re-record);
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests`, `FalsifiabilitySampleGroupingTests`, `IncompletePredictionRuleTests`, `IvReachDeclaresItselfTests`, `ProbeConditionedWalkTests`, `ProbePlanCostAndPilotTests`, `TestCommandOutputReadingTests`, `VerificationSamplesForFalsifiabilityTests`;
  - `tests.test_finding_guard`: `FindingGuardTests`;
  - `tests.test_full_measurements_contract`: `AcceptanceSweepOwnershipTests`, `FullGateRecordContractTests`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests`, `IndependentMeasurementRoutingTests`;
  - `tests.test_lifecycle_gate_dispatch`: `InstalledToolkitRecipeSweepTests`;
  - `tests.test_lightweight_contract`: `AllowlistContractTests`, `DocumentedReportTemplateTests`, `DocumentedTemplateTests`, `GatedCommitContractTests`, `HandoffTemplateContractTests`, `LightweightContractTests`, `ObservableProhibitionContractTests`, `RepeatableArtifactTests`, `VerifierAdmissionContractTests`;
  - `tests.test_naming_ceiling_contract`: `NamingCeilingDocumentationTests`;
  - `tests.test_project_context_contract`: `LearnProjectFanoutContractTests`;
  - `tests.test_report_content_contract`: `ClosingReadingReuseBindingTests`, `ProbeResultsTableInImplementationReportsTests`;
  - `tests.test_report_content_contract_2`: `CanonicalProbePayloadEvidenceTests`, `CostVectorPredicateTests`, `CycleCostAndProjectionTests`, `LandedDecisionContractTests`, `ReportCellReaderIntegrationTests`, `RoutingEvidenceContractTests`, `SubjectRecurrenceContractTests`;
  - `tests.test_report_preflight`: `PreAdmissionPublicationTests`;
  - `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests`;
  - `tests.test_review_cycle_phase_contract`: `CycleAContinuationDocumentationTests`;
  - `tests.test_runtime_execution_contract`: `DirectProtectedAdmissionRecordTests`, `ExecutionPlanTierTests`, `HarnessConstraintInstructionTests`, `IntegrationCaptureOrderingContractTests`, `ManagedProbeWorkspaceContractTests`, `ProbeResultsReportTests`, `ProtectedLaunchDocumentationTests`, `RuntimeExecutionContractTests`;
  - `tests.test_skill_behaviour`: `AgentBriefBoundaryTests`, `AgentRecoveryBriefTests`, `ContextCostTests` (after the integration owner's re-record), `DetachedLaunchBoundaryTests`, `DowngradeVocabularyTests`, `ExpectedEffectWiringTests`, `HandoffInstructionHomeTests`, `HandoverIntentPrecedenceTests`, `ImplVerifyExpectedEffectReadHowContractTests`, `ImplVerifyInvocationContractTests`, `OperatorFindingsEffectsObligationTests`, `ProbeResultsTemplateTests`, `ReMeasurementBranchTests`, `ReMeasurementScopeGuardTests`, `ReadOnlyAgentClassTests`, `ReferenceClassificationPinTests`, `RequiredEvidenceTests`, `RequirementMeaningCasesTests`, `ReviewClusterCoverageTests`, `RoutingTests`, `RuntimeActionConsumerTests`, `RuntimeExecutionBriefTests`, `SeverityMappingAccuracyTests`, `SharedRuleWiringTests`, `StandaloneMandatedGateRuleTests`, `TerminalBlockOperatorRoutingTests`, `UntrustedContentWiringTests`, `VerificationMechanismObligationsTests`, `WholeBlockReuseBehaviourTests`;
  - `tests.test_skill_payload_budget`: `HeadroomRuleTests`, `SkillDiscoveryCompletenessTests`, `SkillPayloadBudgetTests`, `TargetExemptionTests`;
  - `tests.test_tests_review_contract`: `TestsReviewFlakeLensTests`, `TestsReviewLaneLensTests`;
- [ ] The corpus sweeps whose live subject holds the card's files pass at the round's result commit:
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests.test_every_gate_document_states_what_its_coverage_floors_cannot_see`, `CoverageFloorLimitTests.test_no_documented_coverage_floor_includes_a_test_path`, `CoverageFloorLimitTests.test_the_limit_is_stated_outside_the_mirrored_block`, `TestCommandOutputReadingTests.test_every_skill_suggesting_a_test_command_states_the_reading_rule`, `TestCommandOutputReadingTests.test_the_rule_names_what_to_read_and_forbids_grepping_a_live_pipe`, `TestCommandOutputReadingTests.test_the_rule_sits_in_a_section_that_instructs_running_something`;
  - `tests.test_finding_guard`: `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`, `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`, `FindingGuardTests.test_no_line_a_reader_is_shown_is_quoted`, `FindingGuardTests.test_no_quoted_range_overlaps_or_runs_past_the_document`, `FindingGuardTests.test_no_tracked_lifecycle_artifact_in_this_repository_is_refused`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests.test_the_rule_has_exactly_one_home`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lightweight_contract`: `LightweightContractTests.test_active_skills_do_not_reference_removed_runtime`, `LightweightContractTests.test_all_literal_markdown_references_exist`, `LightweightContractTests.test_every_reference_citation_inside_a_reference_resolves`, `LightweightContractTests.test_every_reference_is_cited_by_an_active_instruction`, `LightweightContractTests.test_every_skill_has_frontmatter_and_shared_reference_link`, `LightweightContractTests.test_no_skill_commits_through_a_plain_git_commit`, `DocumentedReportTemplateTests.test_dropping_one_expected_effect_row_reddens_every_template`, `DocumentedReportTemplateTests.test_every_documented_report_template_carries_its_own_handoff`, `DocumentedReportTemplateTests.test_every_documented_report_template_passes_the_lossless_check`, `DocumentedReportTemplateTests.test_every_findings_and_effects_table_has_a_separator_row`, `DocumentedReportTemplateTests.test_every_materialized_report_template_is_an_active_artifact`, `DocumentedReportTemplateTests.test_every_template_pairs_each_finding_row_with_an_expected_effect`, `DocumentedReportTemplateTests.test_only_the_guide_template_defines_cards_in_a_report`, `DocumentedReportTemplateTests.test_template_skills_unions_the_emitters_with_the_delivery_chain`, `ObservableProhibitionContractTests.test_every_expected_effects_author_reaches_all_four_prohibitions`, `HandoffTemplateContractTests.test_every_documented_handoff_template_carries_all_five_fields`, `RepeatableArtifactTests.test_no_active_instruction_mints_a_name_from_its_predecessor`, `RepeatableArtifactTests.test_no_active_instruction_names_a_fixed_output_path`;
  - `tests.test_report_content_contract`: `ProbeResultsTableInImplementationReportsTests.test_no_post_rule_report_claims_a_probe_without_the_mandated_table`;
  - `tests.test_report_content_contract_2`: `CanonicalProbePayloadEvidenceTests.test_every_git_derived_post_rule_probe_row_replays_at_its_report_commit`;
  - `tests.test_report_content_contract_3`: `ProducedReportSectionContractTests.test_each_role_has_a_nonvacuous_clean_post_rule_corpus`;
  - `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `RuntimeExecutionContractTests.test_every_admission_mandating_skill_requires_a_launched_sub_agent`, `ExecutionPlanTierTests.test_the_effort_rule_has_exactly_one_home`, `ExecutionPlanTierTests.test_the_uplift_rule_has_exactly_one_home`, `ManagedProbeWorkspaceContractTests.test_active_instructions_expose_no_lower_level_probe_route`, `ManagedProbeWorkspaceContractTests.test_every_documented_managed_route_uses_the_fixed_grammar`, `ManagedProbeWorkspaceContractTests.test_no_active_instruction_contains_an_executable_clone_route`, `ProbeResultsReportTests.test_a_probe_table_written_since_head_carries_the_documented_columns`;
- [ ] Existing tests pass.
- [ ] Local gate block passes.

#### Edge cases
- A test's own expected value is not a miss: check 4's exemption list names it, so a verifier applying check 4 to a card's test file raises nothing for `assertEqual(total([2, 3]), 5)`.
- `0`, `1` and `-1` are not misses, and `5` in `if attempts > 5` is one: the lead's `'exempt'` reads the three exempt numbers as code spans inside check 4.
- A value at exactly two sites is not check 4's miss, and at three it is: the three-site rule cites `### Step 3`, whose two-occurrence line warns and whose three-occurrence line extracts.
- A readability miss a review already records under area 1, 3 or 9 stays that review's finding: `## Recording` names those three areas.
- Not testable inside the cycle, and why: whether a verifier raises a readability `IV-nn` on a real card is P6, measured only by the first verification after the release whose card adds code.

#### Test scenarios
- **Unit:** the source's reading lists four labels ending in `Readability.`; read from `## Inputs` to `## Checks` it lists none, so a check 4 written outside `## Checks` would fail it.
- **Unit:** the lead's `'recording_areas'` is `False` on a recording bullet that still names only area 3, so the duplication rule's widening is read, not assumed.
- **Integration:** after the re-record, `ContextCostTests.test_the_recorded_family_maximum_matches_a_live_remeasure` passes for `delivery`, which fails if 2f grew instead of shrinking or if the re-record did not land.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-3: `pr-export` and `tools/pr_export.py` export a private copy's product changes onto one clean local branch for a company PR — the cut derived from the toolkit's readers, the leak scan, the refusals, `--update`, and every registration the live readers require

**Source:** `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-03`
**Severity/Priority:** medium
**Workstream:** B — clean PR export
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6010 tests in 192.5s across 122 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `41700d8cf03fa4bea433b129d0ec62fa397a1ae9` on this host by the 16.12.35 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_skill_behaviour` 9.4 s (293 tests), `tests.test_version_consistency` 0.4 s (32 tests), `tests.test_artifact_roots` 1.2 s (3 tests), `tests.test_finding_prefix_census` 2.2 s (1 tests), `tests.test_continuous_mode_contract` 0.7 s (56 tests), `tests.test_skill_payload_budget` 0.3 s (31 tests), `tests.test_lightweight_contract` 11.5 s (130 tests), `tests.test_runtime_execution_contract` 7.2 s (316 tests), `tests.test_falsifiable_card_contract` 4.3 s (210 tests), `tests.test_finding_guard` 36.5 s (178 tests), `tests.test_review_cycle_change_brief_contract` 0.6 s (42 tests), `tests.test_goal_loop_contract` 1.0 s (29 tests), `tests.test_gate_reader_scope_contract` 2.4 s (23 tests), `tests.test_tests_review_contract` 0.6 s (83 tests); `tests.test_pr_export` unmeasured, new. Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Before a PR to a company repository, the operator's rule cuts Plumbrule reports, cycle state, handovers and private links and keeps product documentation and tests. No skill or tool does it, so it is done by hand (`E-02`, `E-13`). A hand cut either leaks a lifecycle report or a `/Users/…` path, or drops a product document that happens to sit in `docs/audits/`. No existing tool suffices: `handover` parks WIP and pushes on request but cuts nothing, and no tool or skill exports a branch for a PR (`E-13`). The toolkit's readers already own most of the roots: `references/finding_guard.py:89-95` (`TOOLKIT_ROOT`, `BARE_ARTIFACT_ROOTS`) and its `_classify_lifecycle`, `tools/round_evidence.py:121-126` (`LIFECYCLE_ROOTS`) and `tools/evidence_retention.py:32` (`WORK_ROOT`) (`E-17`..`E-19`). Four roots have no code constant (`C-05`). The source's stand-in shows the reading discriminates (`E-20`), and it is evidence only. Registration is wider than the source's Area cell: the census found five more places live readers require (`## Triage notes`, deviations 1 to 5).

#### Reading at guide time

`docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-03` — Read how: `python3 -c "import json,os,subprocess as S,tempfile;N=chr(10);B=chr(124);T=os.path.isfile('tools/pr_export.py');t=tempfile.mkdtemp();u=tempfile.mkdtemp();g=lambda *a:S.run(['git','-C',t,*a],capture_output=True,text=True);w=lambda p,s:(os.makedirs(os.path.dirname(os.path.join(t,p)) or t,exist_ok=True),open(os.path.join(t,p),'w',encoding='utf-8').write(s));r=lambda *a:B+B.join(a)+B+N;H=r(' ID ',' Severity ',' Area ',' Finding ')+r('---','---','---','---');E=r(' Finding ',' Observable ',' Read how ',' Value at emission ')+r('---','---','---','---');Q=lambda s:'## Findings'+N+H+r(' OP-01 ',' low ',' a ',' b ')+N+'## Expected effects'+N+E+r(' docs/audits/operator-findings-'+s+'.md#OP-01 ',' o ',' true ',' v ')+N+'## Handoff'+N+'- Source: x'+N+'- Scope: OP-01'+N+'- State: reviewed'+N+'- Evidence: x'+N+'- Next: x'+N;F={'docs/audits/operator-findings-20260101-1200-x.md':Q('20260101-1200-x'),'docs/impl-guides/operator-findings-20260101-1200-x-impl-guide-20260101-1200.md':'### IMPL-1: do it'+N+'**Source:** docs/audits/operator-findings-20260101-1200-x.md#OP-01'+N,'docs/plumbrule/audits/operator-findings-20260102-1200-y.md':Q('20260102-1200-y'),'docs/cycle-state/x-ledger-20260101-1200.md':'# ledger'+N,'docs/learnings/x.md':'# l'+N,'docs/context/x.md':'# c'+N,'docs/specs/x-20260101-1200.md':'# s'+N,'docs/handover/x.md':'# h'+N,'.plumbrule/full-gate-boundary.json':'{}'+N,'docs/audits/security-audit-2025.md':'# Security audit 2025'+N+N+'Rotate the signing keys yearly.'+N,'src/app.py':'def total(items):'+N+'    # measured in /Users/someone/work, see OP-07'+N+'    return sum(items)'+N,'src/clean.py':'def double(value):'+N+'    return value + value'+N};[g(*a) for a in (('init','-q','-b','main'),('config','user.email','a@example.com'),('config','user.name','a'))];w('README.md','# product'+N);w('src/old.py','LIMIT = 1'+N);g('add','-A');g('commit','-qm','base');g('switch','-qc','work');[w(p,s) for p,s in F.items()];g('rm','-q','src/old.py');g('add','-A');g('commit','-qm','work on OP-01');h0=g('rev-parse','HEAD').stdout;s0=g('status','--porcelain').stdout;open(os.path.join(u,'ok'),'w').write('Add order totals'+N);open(os.path.join(u,'bad'),'w').write('Fix OP-01 from /Users/someone'+N);P=lambda *a:S.run(['python3','tools/pr_export.py',*a,'--root',t,'--base','main'],capture_output=True,text=True) if T else None;p=P('plan','--json');J=json.loads(p.stdout) if p and p.returncode==0 else {};b1=P('build','--branch','claude/totals','--message-file',os.path.join(u,'ok'));b2=P('build','--branch','feature/totals','--message-file',os.path.join(u,'bad'));b3=P('build','--branch','feature/totals','--message-file',os.path.join(u,'ok'));print({'tool':T,'cut':sorted(x['path'] for x in J.get('cut',[])),'kept':sorted(x['path'] for x in J.get('kept',[])),'warnings':sorted({(x['path'],x['kind']) for x in J.get('warnings',[])}),'marker_refused':bool(b1) and b1.returncode!=0 and g('rev-parse','--verify','-q','refs/heads/claude/totals').returncode!=0,'leaky_message_refused':bool(b2) and b2.returncode!=0 and b3.returncode==0,'branch_tree':sorted(g('ls-tree','-r','--name-only','feature/totals').stdout.split()),'branch_message':g('log','-1','--format=%B','feature/totals').stdout.strip(),'source_untouched':g('rev-parse','HEAD').stdout==h0 and g('status','--porcelain').stdout==s0 and g('branch','--show-current').stdout.strip()=='work'})"` — from the toolkit root; exact reading: the tool's `--json` keys, exit statuses and `git ls-tree` names, with no substring or regular-expression match. Negative controls run on the stand-in clone (E-20). `neg_handlist.py`, which cuts all of `docs/` by a hand list → `kept` and `branch_tree` without `docs/audits/security-audit-2025.md`. `neg_nomarker.py`, with no marker check → `marker_refused` False. The head without the tool → the emission value. Positive control: the stand-in → {'tool': True, 'cut': ['.plumbrule/full-gate-boundary.json', 'docs/audits/operator-findings-20260101-1200-x.md', 'docs/context/x.md', 'docs/cycle-state/x-ledger-20260101-1200.md', 'docs/handover/x.md', 'docs/impl-guides/operator-findings-20260101-1200-x-impl-guide-20260101-1200.md', 'docs/learnings/x.md', 'docs/plumbrule/audits/operator-findings-20260102-1200-y.md', 'docs/specs/x-20260101-1200.md'], 'kept': ['docs/audits/security-audit-2025.md', 'src/app.py', 'src/clean.py', 'src/old.py'], 'warnings': [('src/app.py', 'absolute-path'), ('src/app.py', 'finding-id')], 'marker_refused': True, 'leaky_message_refused': True, 'branch_tree': ['README.md', 'docs/audits/security-audit-2025.md', 'src/app.py', 'src/clean.py'], 'branch_message': 'Add order totals', 'source_untouched': True}

Value at emission: {'tool': False, 'cut': [], 'kept': [], 'warnings': [], 'marker_refused': False, 'leaky_message_refused': False, 'branch_tree': [], 'branch_message': '', 'source_untouched': True} at `41700d8c`; after this finding: {'tool': True, 'cut': ['.plumbrule/full-gate-boundary.json', 'docs/audits/operator-findings-20260101-1200-x.md', 'docs/context/x.md', 'docs/cycle-state/x-ledger-20260101-1200.md', 'docs/handover/x.md', 'docs/impl-guides/operator-findings-20260101-1200-x-impl-guide-20260101-1200.md', 'docs/learnings/x.md', 'docs/plumbrule/audits/operator-findings-20260102-1200-y.md', 'docs/specs/x-20260101-1200.md'], 'kept': ['docs/audits/security-audit-2025.md', 'src/app.py', 'src/clean.py', 'src/old.py'], 'warnings': [('src/app.py', 'absolute-path'), ('src/app.py', 'finding-id')], 'marker_refused': True, 'leaky_message_refused': True, 'branch_tree': ['README.md', 'docs/audits/security-audit-2025.md', 'src/app.py', 'src/clean.py'], 'branch_message': 'Add order totals', 'source_untouched': True}

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. Its negative controls are the two stand-in substitutes and the head without the tool, as the cell declares. These leads read the halves the cell does not reach, and the final close runs them too:

- `pr-export/SKILL.md` — From the repository root run `python3 -c "import json,os,glob;s=lambda f,h:(lambda t:t[t.find(h):t.find(chr(10)+'## ',t.find(h)+1)] if h in t else '')(open(f,encoding='utf-8').read());n='pr-export';print({'link':os.readlink(n+'/references') if os.path.islink(n+'/references') else None,'skills':len(glob.glob('*/SKILL.md')),'unassigned':n in json.load(open('tests/fixtures/skill-behaviour/families.json',encoding='utf-8'))['unassigned'],'maps':[n in s(f,h) for f,h in (('CLAUDE.md','## Skill map'),('README.md','## Skills'),('AGENTS.md','## Skills'))],'count':'31 discovered skills' in open('CLAUDE.md',encoding='utf-8').read(),'step_row':'tools/pr_export.py' in s('review-cycle/SKILL.md','## Which tool performs each step of a round')})"`. It prints the skill's `references` link target, the installed-skill count, whether the families fixture lists the skill as unassigned, whether `CLAUDE.md`'s `## Skill map`, `README.md`'s `## Skills` and `AGENTS.md`'s `## Skills` regions name it, whether `CLAUDE.md` says "31 discovered skills", and whether `review-cycle/SKILL.md`'s step table claims the tool. proxy: each region located from its heading to the next `## ` with `str.find`, and the skill name, the count phrase and the tool path as substrings; negative control: the same command with `n='handover'` (`plan/leads/L3-neg.cmd`), an installed skill in the memory family → `'unassigned': False`.
- `tools/pr_export.py` — From the repository root run `python3 -c "import os,subprocess as S,sys,tempfile;t=os.path.abspath('tools/pr_export.py');e={k:v for k,v in os.environ.items() if k!='PYTHONPATH'};r=S.run([sys.executable,t,'plan','--help'],cwd=tempfile.mkdtemp(),env=e,capture_output=True,text=True) if os.path.isfile(t) else None;print(r.returncode if r else None,'--json' in (r.stdout if r else ''),'--base' in (r.stdout if r else ''))"`. It starts the tool by its absolute path as a script, from a fresh temporary directory, with `PYTHONPATH` removed, and prints the exit status of `plan --help` and whether the help names `--json` and `--base`. proxy: `--json` and `--base` as substrings of the help text; negative control: the same command with `tools/report_kit.py`, a tool with no `plan` subcommand (`plan/leads/L4-neg.cmd`) → `1 False False`.

Re-run at the planning base `d9984a99`:
- the cell's command prints `{'tool': False, 'cut': [], 'kept': [], 'warnings': [], 'marker_refused': False, 'leaky_message_refused': False, 'branch_tree': [], 'branch_message': '', 'source_untouched': True}`, exit 0;
- on the stand-in `pplan2` the cell prints the source's positive-control value byte for byte, with `neg_handlist.py` it drops `docs/audits/security-audit-2025.md` from `kept` and `branch_tree`, and with `neg_nomarker.py` it prints `'marker_refused': False`;
- lead L3 prints `{'link': None, 'skills': 30, 'unassigned': False, 'maps': [False, False, False], 'count': False, 'step_row': False}` at the planning base and `{'link': '../references', 'skills': 31, 'unassigned': True, 'maps': [True, True, True], 'count': True, 'step_row': True}` on the stand-in. Its negative control prints `'unassigned': False` at both;
- lead L4 prints `None False False` at the planning base and `0 True True` on the stand-in. Its negative control prints `1 False False` at both.

#### What to do

1. **`tools/pr_export.py`**, a CLI with `plan` and `build`, each taking `--root`, `--base`, `--head` (default `HEAD`) and `--json`:
   - the module-level `if __package__ in {None, ""}: sys.path.insert(0, str(Path(__file__).resolve().parents[1]))` preamble its siblings carry, because it imports `references.` and `tools.` (`CLAUDE.md`, the script-mode rule);
   - **changed paths:** every path `git diff --name-status --no-renames` names between `--base` and `--head`, deletions included;
   - **cut,** each with its reason, derived from readers and never from a hand list:
     - everything under `finding_guard.TOOLKIT_ROOT`;
     - every prefix of `round_evidence.LIFECYCLE_ROOTS` that is not in `finding_guard.BARE_ARTIFACT_ROOTS` (today `docs/cycle-state/`);
     - the top directory of `evidence_retention.WORK_ROOT` (today `.plumbrule/`);
     - a `.md` file under `finding_guard.BARE_ARTIFACT_ROOTS` whose committed blob, at the head or at the base for a deletion, `finding_guard._classify_lifecycle` reads as any role but `unknown`. Read it as committed history, as `tools/inner_redispatch.py:1086` does. A blob it cannot parse is cut and also listed in the warnings;
     - `docs/learnings/`, `docs/context/`, `docs/specs/` and `docs/handover/`, each named once beside the one tracked file whose text names it: `session-learnings/SKILL.md`, `learn-project/SKILL.md`, `operator-brief/SKILL.md` and `tools/terminal_recovery.py` (deviation 3);
   - **kept:** every other changed path, deletions included, each with its status;
   - **warnings:** each added line of a kept, non-deleted file that matches `/Users/`, `claude.ai/code/session_`, `.plumbrule/tmp.noindex` or a `CR`, `IV`, `OP` or `EFF` ID, with its path, its line number in the head file and its kind, `absolute-path`, `session-link`, `evidence-path` or `finding-id`. One warning per kind per line;
   - `--json` prints one object with `cut`, `kept` and `warnings` lists whose entries carry `path`, and `kind` for a warning. Without `--json`, print the three lists for a person. `plan` writes nothing;
   - **`build --branch NAME --message-file F`** exits 2 and writes nothing when the name carries a tool marker, `codex`, `claude`, `chatgpt` or `openclaw`, as a case-insensitive substring; when `NAME` exists and `--update` is absent; when the message matches a leak pattern; or when `--base` is not an ancestor of `--head`. It names every refusal that applies. Otherwise it reads the base tree into a temporary index (`GIT_INDEX_FILE`), applies the kept changes with each file's mode and blob from the head, writes the tree, `git commit-tree`s it on the base with the message file, and creates `NAME` with `git branch` and no `-f`;
   - **`build --update`** requires `NAME` to exist with the base as its ancestor, writes one commit of the base tree plus the kept changes whose only parent is `NAME`'s tip, and moves `NAME` with `git update-ref` against that old tip, so the move is a fast-forward and a concurrent move refuses;
   - it touches no checkout, no index of the repository, no working tree, no current branch and no remote. It runs no `push`, `fetch`, `pull` or `remote` subcommand;
   - the leak scan reads exactly the four ID classes `G-367` (10) chooses. Declare the subset where `tests/test_finding_prefix_census.py` can read it (step 4), never by hiding the alternation from the census.
2. **`tests/test_pr_export.py`.** Every test builds its own synthetic repository under a temporary directory it deletes, and none reads another repository or this one's history. Cover each claim of `#### Definition of Done`, every refusal and `--update`, in process so the `tools/*` coverage floor reads the module. One test runs the tool as a real subprocess by its path, with the repository root filtered out of `PYTHONPATH` (`CLAUDE.md`, the script-mode rule). One test reads each of the four owner files for its root, so renaming a root in its owner reddens it. Compare exact values with `assertEqual`; declare `@assertion_subject(PROSE_CONTRACT_SUBJECT)` only where text is the subject (`ProseAssertionSubjectTests`).
3. **`pr-export/SKILL.md`** and the symlink `pr-export/references -> ../references`:
   - frontmatter `name: pr-export` and a `description:` that claims no existing routing brief (step 5 and `## Open at planning`, the routing margin);
   - **Version display:** cites `references/version-display.md` with display target: the first line of the printed summary;
   - cites `references/untrusted-content.md` on its mandatory path, before the first read of a changed file, a commit message or a branch name it did not author;
   - the procedure: resolve the toolkit; run `plan` and print cut, kept and warnings in full; ask the operator for the branch name and the message; run `build`; print the full kept list and `git diff --stat <base>..<branch>`; name `/latest-changes-review` over that range for the code and its conventions, invoking no other skill; print the exact `git push -u origin <branch>` and `gh pr create` commands, and run them only on the operator's explicit command, never with force. A rejected push stops;
   - it names the cut roots it lists by their paths, and it names neither `references/artifact-roots.md` nor a `docs/audits` or `docs/impl-guides` literal. Citing the first would make it a lifecycle writer, and the second would owe a legacy fingerprint (`tests/test_artifact_roots.py`);
   - under 8,000 B, far inside the 48,000 B target.
4. **Registration:**
   - `tests/fixtures/skill-behaviour/families.json`: `pr-export` under `unassigned`, with a non-empty reason;
   - `CLAUDE.md`: one `## Skill map` row in the `unassigned` group, and "30 discovered skills" → "31 discovered skills". Touch no other line;
   - `README.md` `## Skills` and `AGENTS.md` `## Skills`: one entry each, in the `unassigned` group (deviation 2);
   - `review-cycle/SKILL.md` `## Which tool performs each step of a round`: one row claiming `<resolved-toolkit>/tools/pr_export.py`, placed before the operator act "push a branch or publish anything", which stays an operator act (deviation 1);
   - `tests/test_artifact_roots.py`: `"pr-export/SKILL.md"` in `NON_WRITER_SKILLS`;
   - `tests/test_finding_prefix_census.py`: an exclusion for the tool's scan naming the seven classes it leaves out, `CONV`, `LCR`, `LEG`, `PR`, `PROD`, `UX` and `VAULT`, with its reason citing `G-367` (10), and the tool's path in `_copy_sources` so the census's scratch run sees the excluded file.
5. **`tests/fixtures/skill-behaviour/routing-briefs.json`:** re-derive the recorded `known_limit` ratios and the `measured` block from a live run of the matcher over the 31-skill corpus. Change no brief string, no `claim_threshold`, no other skill's `description:`, and add no allowance naming `pr-export`. If the description claims a brief, reword the description.
6. The context fixture's "31 installed skills" is the integration owner's re-record, never this card's (`## Execution plan`).

Reuse:
- the root owners: `grep -n 'TOOLKIT_ROOT\|BARE_ARTIFACT_ROOTS' references/finding_guard.py` → hit, lines 89-94; `grep -n 'LIFECYCLE_ROOTS = ' tools/round_evidence.py` → hit, line 121; `grep -n '^WORK_ROOT' tools/evidence_retention.py` → hit, line 32; `grep -n '_classify_lifecycle(path, text, committed=True)' tools/inner_redispatch.py` → hit, line 1086;
- the script-mode preamble: `grep -ln '__package__ in {None, ""}' tools/*.py` → hit, its siblings;
- an unassigned skill's registration: `session-learnings` in `tests/fixtures/skill-behaviour/families.json`, `CLAUDE.md`, `README.md` and `AGENTS.md`;
- the source's stand-in `measure/pr_export_standin.py` (6,322 B) and this planner's `plan/standin/pr-export/SKILL.md` are evidence a writer may read. The stand-in tool's `SKILL_OWNED_ROOTS` names two wrong owners (deviation 3), and it has no `--update`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `CLAUDE.md`, `README.md`, `AGENTS.md`, `review-cycle/SKILL.md`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/test_artifact_roots.py`, `tests/test_finding_prefix_census.py`
- New files: `pr-export/SKILL.md`, `pr-export/references`, `tools/pr_export.py`, `tests/test_pr_export.py`
- Dependencies: none

#### Definition of Done
- [ ] `OP-03`'s reading prints at the round's result commit exactly `{'tool': True, 'cut': ['.plumbrule/full-gate-boundary.json', 'docs/audits/operator-findings-20260101-1200-x.md', 'docs/context/x.md', 'docs/cycle-state/x-ledger-20260101-1200.md', 'docs/handover/x.md', 'docs/impl-guides/operator-findings-20260101-1200-x-impl-guide-20260101-1200.md', 'docs/learnings/x.md', 'docs/plumbrule/audits/operator-findings-20260102-1200-y.md', 'docs/specs/x-20260101-1200.md'], 'kept': ['docs/audits/security-audit-2025.md', 'src/app.py', 'src/clean.py', 'src/old.py'], 'warnings': [('src/app.py', 'absolute-path'), ('src/app.py', 'finding-id')], 'marker_refused': True, 'leaky_message_refused': True, 'branch_tree': ['README.md', 'docs/audits/security-audit-2025.md', 'src/app.py', 'src/clean.py'], 'branch_message': 'Add order totals', 'source_untouched': True}`, where the planning base prints the emission value with `'tool': False`.
- [ ] Lead L3 prints `{'link': '../references', 'skills': 31, 'unassigned': True, 'maps': [True, True, True], 'count': True, 'step_row': True}`, where the planning base prints `{'link': None, 'skills': 30, 'unassigned': False, 'maps': [False, False, False], 'count': False, 'step_row': False}`. Its negative control prints `'unassigned': False`.
- [ ] Lead L4 prints `0 True True`, where the planning base prints `None False False`. Its negative control prints `1 False False`.
- [ ] The warning count, exact, in `tests/test_pr_export.py`: one added line holding both `/Users/a` and `OP-07` gives two warnings, one per kind; two kept files with one leak each give one warning each; one line holding `/Users/a` twice gives one; a leak in a cut file, in a deleted kept file, or in an unchanged context line gives none.
- [ ] `plan` writes nothing: `git for-each-ref`, `git status --porcelain`, the index file's bytes and the current branch are identical before and after it, in a test.
- [ ] `build` refuses with exit 2, and creates no branch, for each of: a tool marker in the name in any case (`Claude/x` included); an existing branch without `--update`; a message holding a leak; a base that is not an ancestor of the head. One test gives two refusals at once and reads both named.
- [ ] A successful `build` leaves the head, the index file's bytes, `git status --porcelain` and the current branch unchanged, and writes exactly one new branch whose tree is the base tree plus the kept changes, an executable kept file keeping mode `100755`.
- [ ] `build --update` writes one commit whose only parent is the branch's previous tip, the previous tip is an ancestor of the new one, and `--update` on a missing branch refuses with exit 2.
- [ ] Under the legacy roots, a lifecycle-shaped `.md` file is cut and a product document is kept, and a lifecycle-shaped file the classifier cannot parse is cut and listed in the warnings, in tests.
- [ ] Each of the four uncoded roots is named once in `tools/pr_export.py`, and a test reads its owner file, `session-learnings/SKILL.md`, `learn-project/SKILL.md`, `operator-brief/SKILL.md` or `tools/terminal_recovery.py`, for that prefix.
- [ ] `grep -c -E "'(push|fetch|pull|remote)'" tools/pr_export.py` prints `0`.
- [ ] No test of `tests/test_pr_export.py` reads a path outside its own temporary repository and this toolkit's tracked files: every repository it runs Git in is one it built.
- [ ] `pr-export/SKILL.md` is under 8,000 B and cites `references/version-display.md` with its display target and `references/untrusted-content.md` on its mandatory path. It names neither `references/artifact-roots.md` nor a `docs/audits` or `docs/impl-guides` literal.
- [ ] The routing fixture is re-derived, not edited to pass: `git diff <base> <result> -- tests/fixtures/skill-behaviour/routing-briefs.json` changes no `brief` string and no `claim_threshold`, and adds no `allowances` entry naming `pr-export`, and `RoutingTests` passes with `omissions` 0 and `false_claims` 0.
- [ ] The `tools/*` coverage floor exits 0 on the round's combined dataset, and `python3 -m coverage report --include=tools/pr_export.py` reads at least 83 % there.
- [ ] `python3 -m ruff format --check .`, `python3 -m ruff check .` and `python3 -m mypy` exit 0 with the new module.
- [ ] After the integration owner's re-record, the context fixture's `measured_at_commit` records 31 installed skills.
- [ ] The whole-tree readers measured to open the card's files pass at the round's result commit, with `tests.test_pr_export` and `ProseAssertionSubjectTests` over it:
  - `tests.test_artifact_roots`: `ArtifactRootWriterContractTests`;
  - `tests.test_binding_behaviour_claim_contract`: `BindingBehaviourClaimTests`;
  - `tests.test_codex_native_flow`: `NativeFlowTests`;
  - `tests.test_concurrent_test_run`: `TimingLogTests`;
  - `tests.test_context_budget_rerecord`: `ContextBudgetRerecordTests`;
  - `tests.test_continuous_mode_contract`: `OperatorGateCompositionTests`, `ProgressStatusDisplayTests`, `SkillPointerTests`, `StepOwnershipTests`;
  - `tests.test_dependency_contract`: `InstallInstructionTests`;
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests`, `LifecycleGlobSelectorSweepTests`, `RoutingPolicyProbeContractTests`, `TestCommandOutputReadingTests`;
  - `tests.test_finding_guard`: `AttemptedCardSubsetHistoryTests`, `FindingGuardTests`, `GateScopeDeclarationTests`;
  - `tests.test_finding_prefix_census`: `FindingPrefixCensusTests`;
  - `tests.test_full_measurements_contract`: `AcceptanceSweepOwnershipTests`, `ExplicitLaunchSelectorTests`, `RoundBoundAmendmentTests`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests`, `MisdeclaredCorpusSweepTests`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests`, `IndependentMeasurementRoutingTests`, `MechanicalTerminalAttestationTests`;
  - `tests.test_guide_me_contract`: `GuideMeContractTests`;
  - `tests.test_lifecycle_gate_dispatch`: `CycleStateHookTests`, `InstalledToolkitRecipeSweepTests`;
  - `tests.test_lightweight_contract`: `AllowlistContractTests`, `ContextBudgetGrowLiteralAuditTests`, `DocumentedReportTemplateTests`, `HandoffTemplateContractTests`, `LifecycleFixtureRoleTests`, `LightweightContractTests`, `ObservableProhibitionContractTests`, `ProseAssertionSubjectTests`, `RepeatableArtifactTests`, `ReportStagingBulletTests`, `TriageVerdictDecayContractTests`;
  - `tests.test_memory_curate_terminal_gate`: `VaultResolutionPointerTests`;
  - `tests.test_operator_intake_research_contract`: `OperatorIntakeResearchContractTests`;
  - `tests.test_probe_runner`: `InProcessCommandLineTests`, `NodeTestInventoryTests`;
  - `tests.test_project_context_contract`: `LearnProjectFanoutContractTests`;
  - `tests.test_protected_runtime_record`: `ProtectedRuntimeRecordTests`;
  - `tests.test_prototype_delivery_handoff_contract`: `ActiveMergeProjectionContractTests`;
  - `tests.test_report_content_contract_2`: `IterationLedgerContractTests`, `LandedDecisionContractTests`, `ReviewCycleTerminationContractTests`, `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_change_brief_contract`: `HandoverExclusionContractTests`, `ReviewCycleChangeBriefContractTests`, `ReviewCycleRoutingConsumptionTests`, `ReviewCycleSchedulingContractTests`, `SourceAuthoringJudgmentRoutingTests`;
  - `tests.test_review_cycle_phase_contract`: `ContractShapeTests`, `CycleAContinuationDocumentationTests`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`, `JudgmentRoutingContractTests`, `ManagedProbeWorkspaceContractTests`, `RuntimeExecutionContractTests`, `TaskClassRoutingPolicyTests`;
  - `tests.test_skill_behaviour`: `AgentBriefBoundaryTests`, `AgentRecoveryBriefTests`, `ByteLiteralCaseTests`, `ContextBudgetGotchaTests`, `ContextCostTests`, `DetachedLaunchBoundaryTests`, `ExpectedEffectWiringTests`, `HandoffInstructionHomeTests`, `HandoverIntentPrecedenceTests`, `NamingCellGotchaTests`, `OperatorFindingsEffectsObligationTests`, `PhaseOrderingInstructionsTests`, `ReMeasurementBranchTests`, `ReMeasurementScopeGuardTests`, `ReadOnlyAgentClassTests`, `ReferenceClassificationPinTests`, `RequiredEvidenceTests`, `ReviewClusterCoverageTests`, `ReviewCycleSeverityMappingCitationTests`, `RoutingTests`, `RuntimeActionConsumerTests`, `RuntimeExecutionBriefTests`, `SeverityMappingAccuracyTests`, `SharedRuleWiringTests`, `StandaloneMandatedGateRuleTests`, `TerminalBlockOperatorRoutingTests`, `UntrustedContentWiringTests`, `WholeBlockReuseBehaviourTests`;
  - `tests.test_skill_payload_budget`: `HeadroomRuleTests`, `SkillDiscoveryCompletenessTests`, `SkillPayloadBudgetTests`, `TargetExemptionTests`;
  - `tests.test_tests_review_contract`: `InstallationTests`, `TestsReviewFlakeLensTests`, `TestsReviewLaneLensTests`;
  - `tests.test_version_consistency`: `VersionConsistencyTests`;
- [ ] The corpus sweeps whose live subject holds the card's files pass at the round's result commit:
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests.test_every_gate_document_states_what_its_coverage_floors_cannot_see`, `CoverageFloorLimitTests.test_no_documented_coverage_floor_includes_a_test_path`, `CoverageFloorLimitTests.test_the_limit_is_stated_outside_the_mirrored_block`, `TestCommandOutputReadingTests.test_every_skill_suggesting_a_test_command_states_the_reading_rule`, `TestCommandOutputReadingTests.test_the_rule_names_what_to_read_and_forbids_grepping_a_live_pipe`, `TestCommandOutputReadingTests.test_the_rule_sits_in_a_section_that_instructs_running_something`;
  - `tests.test_finding_guard`: `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`, `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`, `FindingGuardTests.test_no_line_a_reader_is_shown_is_quoted`, `FindingGuardTests.test_no_quoted_range_overlaps_or_runs_past_the_document`, `FindingGuardTests.test_no_tracked_lifecycle_artifact_in_this_repository_is_refused`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests.test_the_rule_has_exactly_one_home`;
  - `tests.test_goal_loop_contract`: `GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lightweight_contract`: `LightweightContractTests.test_active_skills_do_not_reference_removed_runtime`, `LightweightContractTests.test_all_literal_markdown_references_exist`, `LightweightContractTests.test_every_reference_is_cited_by_an_active_instruction`, `LightweightContractTests.test_every_skill_has_frontmatter_and_shared_reference_link`, `LightweightContractTests.test_no_skill_commits_through_a_plain_git_commit`, `DocumentedReportTemplateTests.test_dropping_one_expected_effect_row_reddens_every_template`, `DocumentedReportTemplateTests.test_every_documented_report_template_carries_its_own_handoff`, `DocumentedReportTemplateTests.test_every_documented_report_template_passes_the_lossless_check`, `DocumentedReportTemplateTests.test_every_findings_and_effects_table_has_a_separator_row`, `DocumentedReportTemplateTests.test_every_materialized_report_template_is_an_active_artifact`, `DocumentedReportTemplateTests.test_every_template_pairs_each_finding_row_with_an_expected_effect`, `DocumentedReportTemplateTests.test_only_the_guide_template_defines_cards_in_a_report`, `DocumentedReportTemplateTests.test_template_skills_unions_the_emitters_with_the_delivery_chain`, `ObservableProhibitionContractTests.test_every_expected_effects_author_reaches_all_four_prohibitions`, `HandoffTemplateContractTests.test_every_documented_handoff_template_carries_all_five_fields`, `RepeatableArtifactTests.test_no_active_instruction_mints_a_name_from_its_predecessor`, `RepeatableArtifactTests.test_no_active_instruction_names_a_fixed_output_path`, `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record`;
  - `tests.test_review_cycle_change_brief_contract`: `ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `RuntimeExecutionContractTests.test_every_admission_mandating_skill_requires_a_launched_sub_agent`, `ExecutionPlanTierTests.test_the_effort_rule_has_exactly_one_home`, `ExecutionPlanTierTests.test_the_uplift_rule_has_exactly_one_home`, `ManagedProbeWorkspaceContractTests.test_active_instructions_expose_no_lower_level_probe_route`, `ManagedProbeWorkspaceContractTests.test_every_documented_managed_route_uses_the_fixed_grammar`, `ManagedProbeWorkspaceContractTests.test_no_active_instruction_contains_an_executable_clone_route`;
- [ ] Existing tests pass.
- [ ] New tests cover the change.
- [ ] Local gate block passes.

#### Edge cases
- A product document under `docs/audits/` survives: `docs/audits/security-audit-2025.md` is in `kept` and `branch_tree`, which the hand-list control loses.
- A branch named `feature/claude-totals` refuses, and `feature/totals` builds: the marker is a case-insensitive substring of the name.
- A deletion of a product file is kept and absent from the built tree: `src/old.py` is in `kept` and not in `branch_tree`.
- A rename is two paths: with `--no-renames`, a product file moved out of `docs/learnings/` is kept at its new path, and its old path is cut.
- A message line `Fix OP-01 from /Users/someone` refuses the build, and a clean message builds it: the message scan reads the same four kinds as the content scan.
- Running `build` twice with one name refuses the second time, and `--update` is the only way to add to an existing branch, never `-f`.
- Not testable inside the cycle, and why: whether the corporate review flow accepts one squashed commit (A-02), and pushing, which the tool never does.

#### Test scenarios
- **Unit:** `plan --json` over the source's fixture repository returns the reading's `cut`, `kept` and `warnings` exactly; with every `docs/` path cut by a hand list, `docs/audits/security-audit-2025.md` leaves `kept`, so the test fails on a hand list.
- **Unit:** `build --branch claude/totals` exits 2 and `git rev-parse --verify -q refs/heads/claude/totals` exits non-zero afterwards; a tool without the marker check builds it, so the test fails.
- **Unit:** `build --update` over a second private commit leaves the branch's old tip as the new tip's only parent; a tool that rebuilds from the base and moves the ref with `-f` fails it.
- **Integration:** the tool, run as a subprocess by its path from a temporary directory with the repository root out of `PYTHONPATH`, prints `plan`'s help and exits 0; without the preamble it exits 1 on a `ModuleNotFoundError`.
- **Integration:** `RoutingTests`, `ArtifactRootWriterContractTests`, `FindingPrefixCensusTests`, `StepOwnershipTests`, `UntrustedContentWiringTests` and `VersionConsistencyTests` pass with the new skill installed, and each fails when its registration step is reverted, as the census's first run showed.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its two agents are delegated. They run through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. Both are `standard`, and each agent's integrator and fix stages run at that tier. Agent 1 writes IMPL-1, then IMPL-2. Agent 2 writes IMPL-3. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close, except the integration owner's two re-record commits inside the close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — IMPL-1 and IMPL-2 both edit `references/convention-fit.md`, so they share Agent 1, IMPL-1 first; IMPL-3 owns disjoint files and shares none of the four relations with them, so it is Agent 2 in the same wave
- **Agent 1 — Workstream A: convention fit up front and per card** — IMPL-1, IMPL-2 — files: `references/worker-execution-protocol.md`, `references/convention-fit.md`, `impl-verify/SKILL.md` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: clean PR export** — IMPL-3 — files: `pr-export/SKILL.md`, `pr-export/references`, `tools/pr_export.py`, `tests/test_pr_export.py`, `CLAUDE.md`, `README.md`, `AGENTS.md`, `review-cycle/SKILL.md`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/test_artifact_roots.py`, `tests/test_finding_prefix_census.py` — complexity: L — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 3 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus the tests that read its files. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- Agent 1:
  - after IMPL-1: its cell, the cell's negative control, its lead and the lead's control, each in its own invocation; then its Definition of Done's readers and sweeps by class or test name, without `ContextCostTests` and `ContextBudgetRerecordTests`;
  - after IMPL-2: its cell and lead with their controls; `python3 tools/skill_payload_budget.py`; `python3 tools/context_budget_rerecord.py check --root .`, which exits 1 naming exactly the delivery maximum, its receipt and the two `mandated_delivery_round` fields; then its readers and sweeps by name, the same two classes excepted;
  - once after IMPL-2: the `CLAUDE.md` context one-liner for `references/convention-fit.md`, and `wc -c` over its three files.
- Agent 2, IMPL-3:
  - the cell's command, and leads L3 and L4 with their controls;
  - `python3 -m unittest tests.test_pr_export`, `tests.test_artifact_roots`, `tests.test_finding_prefix_census`, `tests.test_continuous_mode_contract.StepOwnershipTests`, `tests.test_skill_behaviour.RoutingTests`, `tests.test_skill_behaviour.UntrustedContentWiringTests`, `tests.test_version_consistency.VersionConsistencyTests`, `tests.test_lightweight_contract.ProseAssertionSubjectTests` and `tests.test_skill_payload_budget`;
  - `python3 -m ruff format --check tools/pr_export.py tests/test_pr_export.py`, `python3 -m ruff check tools/pr_export.py tests/test_pr_export.py` and `python3 -m mypy`;
  - then the Definition of Done's readers and sweeps by class or test name.
- Not in a worker:
  - the whole suite;
  - `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_version_consistency` and `tests.test_project_context_contract`, each whole;
  - `tests.test_wave_driver*`, `tests.test_report_content_contract*`, `tests.test_round_evidence*`, `tests.test_round_close*`, `tests.test_review_cycle_phase_contract*` and `tests.test_delivery_flow_e2e*`, each whole;
  - in Agent 1, once IMPL-1's sentence is in the tree, `tests.test_context_budget_rerecord` in any form and `tests.test_skill_behaviour.ContextCostTests`;
  - `python3 tools/context_budget_rerecord.py apply`, in any form;
  - `./install.sh`, any consumer repository, and any push or remote call.

  The whole-tree gate runs them.

Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them. If a sandbox cannot run one, it is a pending check, and the final close runs it. Every test and reading builds its repositories under a temporary directory it deletes.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- Wave 1. The delegated run `c30-cp-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3` and closed by `close-round 1 c30-cp-w1 --final`, under the integration owner that `close-round` records. If an integrator stage commits nothing, follow `## Open at planning`. If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- Context re-record. It is owed because IMPL-2 moves the delivery maximum and IMPL-1 and IMPL-2 move `mandated_delivery_round` (relation 3), and IMPL-3 moves the installed-skill count. It takes the two-pass route, which close-round's own `context` step cannot replace (`## Planning base and evidence`):
  - The first `close-round 1 c30-cp-w1 --final` integrates the writers' commits and stops at `close:context`. Plain `apply` refuses on IV-02 and writes nothing.
  - At that clean integrated HEAD, the integration owner runs `python3 tools/context_budget_rerecord.py apply --advance-provenance --root .`. Measured, it writes `CLAUDE.md` (+1/−1), `tests/fixtures/skill-behaviour/context-budget.json` (+8/−8) and `tests/test_skill_behaviour.py` (+3/−3). The integration owner commits those three paths through `lifecycle_gate_dispatch.py --commit-index --message-file <file>`.
  - The same command then prints `context budget: provenance verified; 1 files changed`, the fixture +2/−2, with `measured_at_commit` naming the first pass's commit and 31 installed skills. The integration owner commits that path the same way and repeats the command. Measured, the third pass prints `context budget: provenance verified; 0 files changed`, and `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. So two output commits land.
  - The second `close-round 1 c30-cp-w1 --final` resumes past the integrated head. Its `context` step prints `context budget: apply OK; 0 files changed` and its `commit` step reads "done". It passes `--integration-path <path>` and `--integration-repair <path>=<reason>` for each of the three re-record outputs, as the 16.12.26 and 16.12.27 rounds' second runs did.
  - The integration boundary admits the three outputs as re-record outputs, and only `CLAUDE.md` is also on an agent line, Agent 2's, for its skill-map lines.
- Whole-tree gate. The second close-round's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, after the re-record. It runs under the host gate lock on a quiet host (`## Open at planning`), with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs the cards' readings in its clean clone:
  - IMPL-1: `OP-01`'s command and its lead;
  - IMPL-2: `OP-02`'s command and its lead;
  - IMPL-3: `OP-03`'s command and leads L3 and L4.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-cp` and the run directory `records.noindex/c30-cp-w1`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`, with the `--integration-path`/`--integration-repair` pairs the second close-round's handover carries. The verifier re-runs `OP-03`'s two stand-in controls from `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/convpr/measure/`, read-only, in a scratch clone.
- Release step. Under `G-162` and `G-175` the coordinator releases 16.12.36 once, after every card is verified. `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the release, after `CLAUDE.md`'s readers run, and the release's `./install.sh` in the primary checkout links `pr-export`.
- Closing outcome, at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md` re-runs `OP-01` to `OP-03`'s readings with their controls. Business-verify then reads the Goal doc's BC-1 to BC-6.

## Handoff
- Source: `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md`
- Scope: `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-01`, `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-02`, `docs/audits/operator-findings-20261128-1253-conventions-and-pr-export.md#OP-03`
- State: `planned`
- Evidence: `uncommitted`; planned at `d9984a99300a07e58af04ae21680da0bfc641ff3`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261128-1253-conventions-and-pr-export-impl-guide-20261128-1302.md`
