# Implementation guide — 16.12.29: the source tree's layout, checked against its stack's own documentation — one conditional rule that convention fit applies (OP-01), the planner's new-file clause with its two-pass context re-record (OP-02), learn-project's layout record (OP-03) and kickstart's first directories (OP-04)

**Toolkit version:** 16.12.28
**Source:** `docs/audits/operator-findings-20261126-2225-canonical-layout.md`
**Generated:** 2026-11-27 01:00 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261127-0010.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the canonical source-layout package from one root, `docs/audits/operator-findings-20261126-2225-canonical-layout.md`. Its four findings become four cards:
- `OP-01` → IMPL-1: a new conditional reference, `references/canonical-layout.md`, owns where a layout rule comes from, what a reading records, what a departure becomes and its severity. `references/convention-fit.md` applies it from its `## Inputs`, its `## Checks` preamble and check 1, so the four callers that already cite convention fit reach it at 0 B.
- `OP-02` → IMPL-2: one clause in `impl-guide/SKILL.md` Step 2 item 5 (+64 B, `G-315`) places a card's new file by that rule. The clause moves the two recorded `mandated_delivery_round` figures, which the integration owner re-records in a commit of their own (`G-321`).
- `OP-03` → IMPL-3: one bullet in `learn-project/SKILL.md` 1c records the layout rule's source and the census in the generated `## Project Structure`.
- `OP-04` → IMPL-4: one rule in `kickstart/SKILL.md` Phase 1 derives a new project's first directories from its stack's documented structure and records the source.

The decisions are recorded in `docs/audits/operator-decisions-20261127-0005-canonical-layout.md`. `G-312` (network) and `G-313`..`G-318` (D1-A, D2-C, D3-A, D4-A, D5-A and D6-A) are Mateusz's answers. `G-321` is the coordinator's set of recommended defaults in continuous mode, for his review: it keeps D3-A with the two-pass context re-record, promotes neither P1's carve-out nor P3, and counts the closing reading as names-only. The floor is `low`. `OP-01` and `OP-02` are medium and `OP-03` and `OP-04` low, so all four clear it, and the source's own Handoff names this invocation.

The package stamp `0010` is this planning run's identity: the run started at 00:10 CET on 2026-11-27. The coordinator writes the parent cycle plan under the same stamp, `docs/impl-guides/review-cycle-direct-change-20261127-0010.md`, after this guide. The planner wrote this guide and its Goal doc off-tree and ran the staged gate and plan admission in a shared clone.

`python3 references/finding_guard.py open --root .` at the planning base lists 67 open refs of 1,828 findings. `OP-01` to `OP-04` are among them, all `unplanned`. Each open ref's own finding row was matched against the subject's keywords: `layout`, `director`, `folder`, `structure`, `canonical`, `flavo`, `brand`, `project structure`, `kickstart`, `learn-project`, `convention fit`, `convention-fit`, `official doc`, `scaffold`, `by type` and `by feature`. Thirteen rows match. Four are this source's own. The other nine name a Git admin directory, the `docs/plumbrule/` root, a canonical worker receipt, a probe's temporary storage, atomic write and containment, and folder trust in the running unattended-start package's `OP-02`, `OP-03` and `IV-01`. None is a source tree's layout, so no card carries an extra recurrence Source.

Before each finding became a card, its subject's lineage was walked through every finding row in `docs/audits/` and `docs/impl-guides/` that names a canonical layout or structure, a source, folder or directory layout, official documentation, a stack's documentation or `Project Structure`. No finding row matches. Three older reports match in prose only: `docs/audits/code-review-report-v1.md`, `docs/audits/code-review-report-v4.md` and `docs/audits/product-review-report-v1.md`, each about this repository's own `CLAUDE.md` structure block. The nearest lineage is convention fit: `docs/audits/operator-findings-20261115-1059-convention-fit.md` and `docs/audits/operator-findings-20261118-1704-convention-fit-in-reviews.md` made `references/convention-fit.md` one shared check whose rule source is the host. Both converged, with closing outcomes committed, and none of their refs is open. Their subject is a symbol's fit with the host, not a tree's layout against its stack. The convergence gate:
- **`OP-01`, the stack-neutral layout rule.** No earlier finding names it. Attempted count 0.
- **`OP-02`, the planner's new-file placement.** No earlier finding names it. Attempted count 0.
- **`OP-03`, learn-project's layout record.** No earlier finding names it. Attempted count 0.
- **`OP-04`, kickstart's first directories.** No earlier finding names it. Attempted count 0.

Neither arm fires. The paperwork gate does not fire either: no earlier cycle named these subjects.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. No card waits for an operator decision. Two consequences go to the coordinator (`## Open at planning`): after this round `impl-guide/SKILL.md` leaves 47 B under its payload target, and BC-6 waits for the release that carries `OP-01`.

Each card's Definition of Done ends in its observable: the source's reading of its finding, and a lead that reads the half of the requirement that reading does not reach. The package's production reading is the source's closing acceptance, a fresh whole-tree review of the NOP tree. A toolkit card cannot run it, so it is the Goal doc's BC-6, read at the closing outcome (`## Execution plan`).

## Planning base and evidence

- **Base.** The planning base is `afaa15dd56e8a4c3b44922183e41392d16e66967`, the commit of `G-312`..`G-318` and `G-321`. The source was measured at `526ce647`. `git diff --stat 526ce647 afaa15dd` over the five Scope files, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md` is empty. Between them the unattended-start round 1 delivered `install.sh`, `references/guardian-mode.md`, `review-cycle/SKILL.md`, `tools/guardian_register.py`, `tools/guardian_host.py` and their tests, and v111 and tests-review v3 repaired `tools/workflow_codex.py`, `tests/test_workflow_codex.py`, `tests/test_concurrent_test_run.py` and `tests/test_round_close.py`. None names a Scope file. Every source reading and budget re-run at the planning base prints the source's own values.
- **Trees,** all `git clone --shared` clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/layout/`:
  - `pbase`, at the planning base.
  - `pplan`, the stand-in, built on the planning base. `7345ec409e32eae77c07b266cc3dfaf32373d9bc` applies the source author's stand-in `measure/planned.diff` (SHA-256 `529ee70fbc143a493028a61c5e2785ed8ba0f6c87f67ace0c70cfe3822be30a3`, five files, +53/−4) unchanged. `b54d4e879746c28e5675f198d49880b2d706b7b3` adds the `--advance-provenance` re-record, and `78cdabe7311ea598ddb32d5dc0f295714b58abda` the in-close re-record (both below), on the same card commit. The two re-record commits have one tree, `08ef41765b6c45af3e952721826322e530060308`.
  - `pclone`, at the planning base, ran the staged gate and plan admission over this guide and its Goal doc, staged. It is left in place.

  The stand-in is planning evidence, not a deliverable. A writer may read it and need not follow it.
- **How the readings ran.** `plan/` and `measure/` below are folders of that same `layout/` directory: `plan/` holds this planner's evidence and `measure/` the source author's. Every command below runs through `/bin/sh -c` from the tree's root, under the skills-runtime venv interpreter `/Users/botmateusz/.claude/skills-runtime/bin/python3` (Python 3.14.10) first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset (`scripts/env.sh`). `plan/readings.py` (SHA-256 `8ec98bb991991df61a647b19fde16dbf45c974b04721ad37fe09c4350bbf91f2`) extracts each `Read how` command and the closing acceptance's two commands from the committed source report itself, and applies exactly the substitutions its negative controls declare. It found every command byte-equal to the source author's `measure/readings.py`. Its log is `plan/runs/readings-1.jsonl` (`5a88b8b2e0f0b2e7f56c58d93bb8fae59caed72daa7ebf2d89aeb8b1a191987b`). The leads are `plan/leads/L1.cmd` to `L4.cmd` with their `-neg` controls, logged in `plan/runs/leads-1.log` (`a4bb5265b939f1c99e000ade929a6f5166f2d2121f479389b75a853b27cd3d19`). Every run exited 0.
- **Readings at the planning base and on the stand-in** (each card lists its own):
  - `OP-01` prints `{'sections': [], 'urls': 0, 'cited': False}`, then `{'sections': ['The rule', 'Reading', 'Recording'], 'urls': 0, 'cited': True}`. Its negative control prints `{'sections': [], 'urls': 1, 'cited': False}` at both;
  - `OP-02`, `OP-03` and `OP-04` each print `False`, then `True`. Each negative control prints `False` at both;
  - the closing acceptance's reading prints `{'brand_medium': 0, 'by_type_low': 0}` at the planning base for `R` unset and for each of the three fixtures. On the stand-in it prints `{'brand_medium': 1, 'by_type_low': 1}` for `measure/fixtures/p6-positive.md` and zeros for `R` unset, `p6-swapped.md` and `p6-no-source.md`.
- **The consumer premise, names only.** The closing acceptance's premise command, run unchanged, read the NOP worktree's HEAD `6055e428f460050c9beadf1a97e0ff4561739520` and printed `{'scattered': {'domain': 2, 'screens': 1, 'theme': 5, 'widgets': 2}, 'screens': 178, 'widgets': 121, 'ui': 0}`. The tree has grown since the source's `b5fbaabd` (`screens` 95, `widgets` 100). The scattered set is the same and there is still no `ui/`, so the premise holds. Nothing else of the consumer was opened: one `git rev-parse HEAD` and that command's `git ls-tree --name-only`.
- **Budgets,** at the planning base, then on the stand-in:
  - `impl-guide/SKILL.md` is 47,889 B, then 47,953 B. `python3 tools/skill_payload_budget.py` exits 0 at both, with `TARGET_BYTES` 48,000 and `TARGET_EXEMPTIONS` empty, and warns that `impl-guide` leaves 111 B, then 47 B, under the target, which cannot be re-derived (53,000 B, over the 50,000 B cap). Padded to 48,001 B, it exits 1 (`plan/runs/probes.log`).
  - The `CLAUDE.md` context one-liner prints `[(45233, 'delivery')]`, then `[(45169, 'delivery')]`, for `impl-guide/SKILL.md`, and `[]` at both for `references/convention-fit.md`, `learn-project/SKILL.md` and `kickstart/SKILL.md`, and on the stand-in for `references/canonical-layout.md`. `impl-guide`'s invocation goes 218,767 → 218,831 B. The delivery maximum is `impl-verify`'s 239,998 B against a 264,000 B ceiling, and it does not move.
  - **The source leaves out one bound.** `tests/test_project_context_contract.py` records `LEARN_PROJECT_INVOCATION_BUDGET = 68_000`. `LearnProjectFanoutContractTests.test_frontmatter_description_and_memory_budget_are_unchanged` requires `invocation_bytes("learn-project")` below it. `learn-project` reads 64,332 B at the planning base and 67,307 B on the stand-in, 693 B under the bound: IMPL-3's bullet puts the reference on `learn-project`'s mandatory path. So the reference and IMPL-3's bullet together have 3,667 B. The stand-in spends 2,829 B and 146 B of it. IMPL-1's Definition of Done caps the reference at 3,400 B, and IMPL-3's reads the bound. `kickstart` goes 41,104 → 44,096 B, and no test bounds it.
- **The context re-record route, measured on the stand-in.** With the card commit `7345ec40` checked out:
  - `python3 tools/context_budget_rerecord.py check --root .` exits 1, naming exactly `mandated_delivery_round.mandatory_path_bytes: recorded 878074, live 878138` and `mandated_delivery_round.distinct_bytes: recorded 432245, live 432309`;
  - a plain `python3 tools/context_budget_rerecord.py apply --root .`, which is what `close-round`'s `context` step runs, prints `context budget: apply OK; 1 files changed`. It changes only `tests/fixtures/skill-behaviour/context-budget.json`, +2/−2, the two figures (`plan/runs/plain-apply.diff`, `1b64dac8ba49514675130e7a8366cbd647f7817f80c005316946f94bb585f31c`). It does not refuse: the IV-02 refusal that stopped the 16.12.26 and 16.12.27 rounds at `close:context` (the evidence root's `close-dlg-1.log` and `close-rs-1.log`) binds only a moved family maximum, and no family maximum moves here;
  - that path staged and committed through `python3 tools/lifecycle_gate_dispatch.py --root . --commit-index --message-file <file>`, the route `close-round`'s `commit` step takes for a staged re-record, printed an `admitted-commit-v1` receipt for exactly that path (`78cdabe7`);
  - `apply --advance-provenance` printed `context budget: interim outputs written; provenance is not verified` with the byte-identical diff (`plan/runs/advance-pass1.diff`). After that commit (`b54d4e87`), a second pass printed `context budget: provenance verified; 0 files changed`. So exactly one output commit lands either way, and both routes reach one tree;
  - after either, `check` prints `context budget: check OK; 0 files changed` and plain `apply` prints `context budget: apply OK; 0 files changed`.
- **Two readers are red until the re-record, and one of them writes.** On the card commit, `python3 -m unittest tests.test_skill_behaviour.ContextCostTests tests.test_skill_behaviour.PerFileClaimInContextBudgetTests tests.test_context_budget_rerecord.ContextBudgetRerecordTests` with `VersionConsistencyTests`' three fixture readers ran 79 tests and failed exactly two (`plan/runs/red-before-rerecord.log`):
  - `tests.test_skill_behaviour.ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure`;
  - `tests.test_context_budget_rerecord.ContextBudgetRerecordTests.test_apply_on_unchanged_tree_writes_nothing`, which runs `apply` on the live tree. On this stale tree that `apply` succeeds, so the run left `tests/fixtures/skill-behaviour/context-budget.json` modified with the re-record's own bytes (`plan/runs/stale-tree-test-wrote-fixture.diff`, the same digest as the plain-apply diff). In a writer's worktree that is a path no agent line grants.

  On the re-record commit the same 79 tests pass (`plan/runs/green-after-rerecord.log`).
- **Census.** Not the full suite. `plan/classmap.py` (`107e10d79f9bd1b92e06734a1a2669810b183ef8741fc7f5c4a496ed0c5f2c55`) walked every tracked `tests/*.py` with `ast` for definitions that name a Scope path, a Scope skill or an enumerator of skills or references, transitively and across `from tests.x import y`. `plan/census.py` (`b838444e08a5a8af685091f16af56c4799578d961b32af5858f09a02422fd0d9`) then ran the candidates on `pplan` at `78cdabe7` under an audit hook that records every `open` of a Scope file or of the fixture. It clears every `functools` cache between classes, so a cached read is attributed to each class that makes it. A read made by a child process is not observed.
  - 245 candidate classes of the 47 modules that run in under 34 s, and 13 classes or tests of slower modules whose own source names a Scope path or reads every skill or reference, 2,083 tests: all pass (`plan/runs/census-A1.json`, `census-A2.json`, `census-B.json`). Slower-module classes that read only `start-impl`, `impl-verify`, `outcome-review` or `review-cycle` text, or report corpora, were left to the whole-tree gate.
  - All 100 declared `corpus-sweep` tests of the eleven modules `GATE_COMMANDS` runs pass, and 39 of them open a Scope file (`plan/runs/census-sweeps.json`).
  - The readers each card's Definition of Done names are the ones that opened that card's files in these runs, by class, or by test for a class of ten tests or more that opened them in only some tests.
  - The tracked `tests/*.py` that name each Scope path were read. None asserts the bytes a card changes, and every reader passes on the stand-in with no test edited, so no test module joins a Scope.
- **Probes,** reverted after each (`plan/runs/probes.log`): the stand-in's clause written as its own sentence, "A new file's path follows `references/canonical-layout.md`.", puts the reference on `impl-guide`'s mandatory path. IMPL-2's lead then prints `47949 False`, and `check` names `mandatory_path_bytes` live 880,963 and `distinct_bytes` live 435,134.
- **Version.** The toolkit read `16.12.28` from `version.txt` at the start of this run, and that is the version recorded above. The coordinator's brief names this package's release as 16.12.29, the release that also carries the running unattended-start package (`G-304` moved guardian mode to 16.12.29).
- **Whole-tree baseline.** `Ran 6098 tests in 727.2s across 127 modules (0 failed)`: `python3 tools/concurrent_test_run.py`, run by the full gate of `close-round 1 c30-gu-w1 --final` at `ad036337fd44aa07b4e73071bd0b50764fc4c5da` on this host (`records.noindex/c30-gu-w1/close-round/full-gate.record.json`, exit 0). `python3 tools/round_evidence.py gate-reuse --root . --measured ad036337… --head afaa15dd…` exits 1 with twelve changed gate inputs, among them `tools/workflow_codex.py`, `tests/test_workflow_codex.py`, `tests/test_concurrent_test_run.py` and `tests/test_round_close.py`. So no run is reused, and the round's own integrated whole-tree run, at its result commit, is its measurement. Collection alone, `unittest` discovery with nothing run, finds 6,106 tests at `ad036337` and 6,110 at the planning base: v111 added four to `tests.test_workflow_codex`. On this host `tests.test_brain_memory_contract` runs 63 of its 71 collected tests, so the planning base is expected to run 6,102. The cards add no test.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261127-0005-canonical-layout.md#G-312`: a review always has web access. The rule assumes it, and a page that cannot be read fails that check by name; there is no offline or fallback branch (P2 dropped).
- `#G-313` (D1-A): the relay from `cr-v4-cycle` is Mateusz's request, a technology-agnostic layout check in implementation planning, verification and the code-review family.
- `#G-314` (D2-C): every unrecorded departure is a finding: medium when one of the four navigability questions has no single answer, low otherwise.
- `#G-315` (D3-A): one clause in `impl-guide` Step 2 item 5 (+64 B), and no worker-protocol clause.
- `#G-316` (D4-A): a file added to a departing tree goes where the host already keeps its role when it keeps it in one place, and otherwise where the rule puts it.
- `#G-317` (D5-A): partial code reviews inherit the check through convention fit (0 B), with no review-areas bullet.
- `#G-318` (D6-A): P4 (`OP-03`), P5 (`OP-04`) and P6 (the NOP tree as the closing acceptance), with P7 deferred.
- `#G-321`, the coordinator's recommended defaults in continuous mode, for Mateusz's review: D3-A with the two-pass context re-record; P1's carve-out and P3 not promoted; the closing reading's parse of the fresh review's `## Findings` table counts as names-only.
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. Delegated writers now run the skills-runtime venv interpreter (v110, v111).
- `docs/plumbrule/repo-conventions.md` does not exist in this repository. IMPL-1 creates the one new file, and its Context says why no existing reference suffices.

**Deviations from the source, with reasons:**
1. **A bound the source did not name.** `E-15` measured `learn-project` 64,332 → 67,307 B and noted that the skill belongs to no context family, which holds. But `tests/test_project_context_contract.py` bounds its invocation at 68,000 B on its own (`## Planning base and evidence`). IMPL-1 caps the reference at 3,400 B, and IMPL-3's lead reads the bound. Neither narrows a requirement.
2. **The second commit is close-round's own.** `OP-02` asks for "the clause in one commit, the re-record in a second", and `G-321` for the two-pass re-record. The clause lands in the integrator's commit. Measured, `close-round`'s `context` step writes the re-record and its `commit` step lands it as a separate commit, `chore(context): re-record the context figures wave 1 moved`, with no `close:context` stop, because no family maximum moves. The `CLAUDE.md` route, `apply --advance-provenance` in two passes, reaches the same tree and is the fallback (`## Execution plan`). Either way there are two commits, and no writer runs the re-record.
3. **Leads beside the source's readings.** The source's readings read one mechanical half each (A-01). IMPL-1's lead reads the two convention-fit citations separately and counts stack and directory vocabulary in the reference, and IMPL-2 to IMPL-4's leads read each skill's bytes and whether the reference is on its mandatory path. They add readings and change no source value.
4. **The closing acceptance is the Goal doc's BC-6, not a card.** The source places it under `## Expected effects` as the package's goal-level criterion, and the brief binds it to the closing outcome, names-only and read-only on the consumer. No card claims it.

**Choices the sources left to the planner, taken here and not operator decisions:**
1. **One agent, four cards in order.** IMPL-2, IMPL-3 and IMPL-4 each cite `references/canonical-layout.md`, which IMPL-1 creates. On a tree without it, `LightweightContractTests.test_all_literal_markdown_references_exist` fails, so each is blocked by IMPL-1. IMPL-3's and IMPL-4's leads also measure bytes IMPL-1 writes. So Agent 1 runs IMPL-1, IMPL-2, IMPL-3 and IMPL-4 in that order. A second wave for IMPL-2 to IMPL-4 was weighed and not taken: three one-line edits do not repay a wave boundary, a second prepare and a second close.
2. **The four wave relations, derived:**
   - Relation 1. IMPL-3's lead prints `learn-project`'s invocation bytes and IMPL-4's prints `kickstart`'s. Both include the reference IMPL-1 writes. One agent runs IMPL-1 first, and every figure is read at the round's result commit, after IMPL-4, so no byte-changing sibling runs beside a measurement. IMPL-1's and IMPL-2's figures are over their own files.
   - Relation 2: no card extends an artifact another creates. IMPL-2 to IMPL-4 cite IMPL-1's file and change none of its bytes.
   - Relation 3, derived by running the readers that write the values. On the stand-in's card commit, `context_budget_rerecord.py check` names only the two `mandated_delivery_round` figures, both moved by IMPL-2's clause. `skill_payload_budget.py` exits 0 with `TARGET_EXEMPTIONS` empty. No other fixture under `tests/fixtures/` names a Scope file, and `tests/test_artifact_roots.py`'s legacy-literal fingerprints cover none of the changed lines. Under `impl-guide/SKILL.md` Step 4 the context-budget re-record is the integration writer's step, so it orders no card. `LEARN_PROJECT_INVOCATION_BUDGET` is a bound no card rewrites.
   - Relation 4: no card removes anything.
3. **No claim conflicts.** IMPL-1 claims the reference and the three convention-fit edits. IMPL-2 claims the clause, with the reference off `impl-guide`'s mandatory path. IMPL-3 and IMPL-4 claim the reference on `learn-project`'s and `kickstart`'s. Each observable holds on the stand-in, where all four are applied together.
4. **Tiers.** All four cards are `standard`, so Agent 1 is `standard`, which X-10 sends to Codex Luna. None is `high`: no card on these subjects recorded `failed` or `partial`, and this guide fixes the reference's three sections, its rules, its four questions and its byte bound, so no architecture is left to the writer. None is `economy`: IMPL-2 edits the planner, which never goes below `standard`. IMPL-1 writes a shared rule four skills read, and IMPL-3 and IMPL-4 word one instruction each inside a byte bound another card's bytes share. ⚠️ severity selects no tier.
5. **No test is added.** P7, a contract reader that refuses a stack list, is deferred by D6-A. The readings and leads are the cards' observables, and the existing readers cover the files' structure.
6. **The two-pass re-record (`G-321`).** IMPL-2's writer commits the clause and never runs the re-record. The integration owner's close lands it as its own commit (deviation 2).
7. **Scope floor, derived.** Each Area cell's tracked paths are covered or named:
   - `OP-01`'s Area names `references/canonical-layout.md` (new) and `references/convention-fit.md` (IMPL-1).
   - `OP-02`'s names `impl-guide/SKILL.md` (IMPL-2) and `tests/fixtures/skill-behaviour/context-budget.json`. The fixture is left out with its reason: it is the integration owner's re-record output, which `round_evidence.context_rerecord_targets()` admits to the integration boundary. It is never a card's, because a delegated writer never commits and the re-record measures committed bytes.
   - `OP-03`'s names `learn-project/SKILL.md` (IMPL-3), and `OP-04`'s `kickstart/SKILL.md` (IMPL-4).
   - No test module joins a Scope (`## Planning base and evidence`, census).
8. **Gate reader.** No Scope names a module that `GATE_COMMANDS` runs as a whole `markdown-*` reader, so no card carries `**Gate reader:**`.
9. **Whole-tree readers, named.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So each Definition of Done names every reader class the census measured opening its files, and the corpus sweeps whose live subject holds them.
10. **The rule applies to its own new file.** The one new file is a shared, on-demand procedure. `CLAUDE.md`'s structure keeps that role in one place, `references/`, so that is where IMPL-1 puts it, as `G-316` directs.
11. **Self-application.** This cycle's target is the toolkit. The installed skills resolve to the primary checkout, so no closing re-audit is owed, and the NOP session's review reaches the rule only after the release that carries it is installed (BC-6).

Source assumptions carried into the cards:
- A-01: a writer may word the lines differently from the stand-in. Each reading and lead keys on a heading pair, a path, the reference's own headings or a byte count, never on the stand-in's sentences.
- A-02: a reviewer searching Android's documentation for "canonical layout" lands on adaptive UI layouts. The rule names the stack's recommended structure, never a phrase to search for.
- A-03: the NOP worktree moves before the closing review. BC-6 reads its premise at the reviewed head first, and the premise held at `6055e428`.
- A-04: a partial review of fewer than five areas applies convention fit only when asked. BC-6 names a whole-tree run.

## Open at planning

- The coordinator writes the parent cycle plan `docs/impl-guides/review-cycle-direct-change-20261127-0010.md` and this package's live ledger after this guide (`round_close.py ledger-init`). Neither exists at the planning base.
- The coordinator commits this package and prepares its wave only with no other wave, close-round or protected owner in flight, and no commit lands between the wave's cut and its close, except the close's own re-record commit. The running unattended-start package (repair round 2, waiting on v112 and `IV-01`) and the guardian-mode package (round 3) share no file with this guide's Scope or with the fixture.
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`, and this planning run's environment carries that session id (`CLAUDE_CODE_SESSION_ID`). A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act, or runs the agent natively at its tier.
- **No writer runs the re-record or its red readers.** On IMPL-2's bytes, `tests.test_context_budget_rerecord.ContextBudgetRerecordTests.test_apply_on_unchanged_tree_writes_nothing` fails and writes `tests/fixtures/skill-behaviour/context-budget.json` in the worktree (`## Planning base and evidence`). If a run leaves that path modified, restore it with `git checkout -- tests/fixtures/skill-behaviour/context-budget.json` before the next commit, and record it as a deviation. The final gate runs both red readers after the re-record.
- **`impl-guide/SKILL.md`'s payload headroom.** After this round it leaves 47 B under the 48,000 B target, and the target cannot be re-derived under the 50,000 B cap. The next card that grows `impl-guide/SKILL.md` needs a byte-neutral trim beside it, or Mateusz's decision on the target. This round needs neither.
- **BC-6 waits for the release.** The closing acceptance needs the release carrying `OP-01` installed, then a fresh whole-tree review in the NOP session. Under the brief this package ships in 16.12.29 beside the unattended-start package, whose repair round waits on v112 and Mateusz's hook trust. If 16.12.29 waits, BC-6 and this cycle's terminator wait with it. Releasing this package on its own is a version decision for Mateusz, not this guide's.
- **If the premise moves.** If at the reviewed head the NOP tree no longer shows brand- or flavour-named files among `domain/`, `screens/` and `theme/`, or shows a `ui/` tree, BC-6 has lost its premise and goes back to the operator instead of failing.
- If the integrator stage commits nothing, `close-round` refuses at the agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
- At the baseline, the slowest modules of the whole-tree gate on this host were `tests.test_delivery_flow_e2e_2` (727.2 s), `tests.test_delivery_flow_e2e_3` (656.7 s) and `tests.test_wave_driver_2` (631.5 s), at `jobs` 18. They run against the 1,800 s module bound. A timeout or error under load is no card's failure: the gate owner reruns the whole-tree gate under the host lock on a quiet host and records the load beside the rerun.
- `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the one 16.12.29 release step (`G-162`, `G-175`), after every card of the packages that release carries is verified and `CLAUDE.md`'s readers run.
- Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. Its `layout/` folder holds this guide's planning evidence and the source's.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 63 refs `finding_guard.py open` lists at the planning base;
- P1's carve-out and P3, unanswered and not promoted (`G-321`), and P7, deferred (`G-318`);
- a per-stack table, a URL list or a cached copy of any stack's documentation, which the rule refuses to hold;
- reviewing or restructuring the NOP tree, which belongs to the consumer's cycle;
- every `SKILL.md` but the three this guide edits, every reference but the two, `references/claude-md-template.md`, `references/worker-execution-protocol.md`, `references/review-areas.md`, `README.md`, `AGENTS.md`, `CHANGELOG.md` and `version.txt`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-01` | A whole-tree review (`extended-code-review`'s and `redo-code-review`'s C1 brief), the latest-changes review's Step 5 and `impl-verify` 2f already cite `references/convention-fit.md`. Its `## Inputs` and `## Checks` now send the reviewer to `references/canonical-layout.md`, which reads the stack's published structure from its manifests and the maintainer's page, censuses the tree with `git ls-files` and records each unrecorded departure as one finding of the citing skill. IMPL-1, Agent 1 | `OP-01`'s reading; IMPL-1's lead; BC-6's reading over a fresh NOP review | Orchestrator integration owner; the NOP session runs the fresh review after the release |
| `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-02` | A planner running `/impl-guide` reads Step 2 item 5. When a card creates a file, the conditional clause sends it to the reference, and the card's `#### Scope` names the path the rule gives. A writer creates only that path, and collection refuses any other. IMPL-2, Agent 1 | `OP-02`'s reading; IMPL-2's lead; `check` after the re-record | Orchestrator integration owner, whose close lands the re-record |
| `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-03` | A `/learn-project` run reads 1c, which reads the reference on its mandatory path and writes the layout source and census into the target's `## Project Structure`. IMPL-3, Agent 1 | `OP-03`'s reading; IMPL-3's lead | Orchestrator integration owner |
| `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-04` | A `/kickstart` run reads Phase 1's rules, which read the reference on its mandatory path, create the first directories the stack documents and record the source in the new `CLAUDE.md`. IMPL-4, Agent 1 | `OP-04`'s reading; IMPL-4's lead | Orchestrator integration owner |

Each card's production caller is instruction text a session reads, and the cards' readings read that text. The legs that run in a target repository, a real review, `learn-project` or `kickstart` run, are not exercised inside the cycle, except the one BC-6 reads: the NOP session's fresh review after the release.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| A conditional, stack-neutral layout rule: the stack's published structure is the rule, read and recorded per reading, with an unrecorded departure as one finding of the citing skill | IMPL-1 | `references/canonical-layout.md` | IMPL-1 (`references/convention-fit.md`); IMPL-2 (`impl-guide/SKILL.md`); IMPL-3 (`learn-project/SKILL.md`); IMPL-4 (`kickstart/SKILL.md`) |

**Note:** IMPL-1 creates the rule and IMPL-2 to IMPL-4 cite it, so Agent 1 runs IMPL-1 first.

## Cards

### IMPL-1: `references/canonical-layout.md` is one conditional, stack-neutral layout rule, and `references/convention-fit.md` applies it from its inputs, its checks preamble and check 1

**Source:** `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — canonical source layout
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6098 tests in 727.2s across 127 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ad036337fd44aa07b4e73071bd0b50764fc4c5da` on this host by the full gate of `close-round 1 c30-gu-w1 --final`. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_lightweight_contract` 14.0 s (132 tests), `tests.test_runtime_execution_contract` 33.4 s (340 tests), `tests.test_skill_behaviour` 8.4 s (296 tests), `tests.test_project_context_contract` 0.5 s (23 tests), `tests.test_falsifiable_card_contract` 7.1 s (217 tests), `tests.test_gate_reader_scope_contract` 2.6 s (25 tests), `tests.test_goal_loop_contract` 28.5 s (38 tests), `tests.test_review_cycle_change_brief_contract` 0.6 s (44 tests), `tests.test_tests_review_contract` 0.5 s (83 tests), `tests.test_report_content_contract_2` 311.2 s (130 tests), `tests.test_finding_guard` 88.2 s (180 tests), `tests.test_lifecycle_gate_dispatch` 119.2 s (120 tests), `tests.test_context_budget_rerecord` 26.0 s (28 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

No toolkit text compares a source tree with the structure its stack's documentation recommends (E-08). Convention fit's check 1 covers "structure and layering", but its rule source is the host: "a module that already diverges is never the rule, and the host code outside it is" (E-05). So a tree that departs as a whole is its own rule and is never flagged. That is the NOP tree: views split by type into `screens/` and `widgets/` where Flutter's case study organises `ui/` by feature, and brand- or flavour-named files among shared ones in `domain/`, `screens/`, `theme/` and `widgets/` (E-09, E-17). `extended-code-review`, `redo-code-review`, `latest-changes-review` and `impl-verify` 2f already cite convention fit (E-07), so a rule convention fit applies reaches all four with no caller edit. No existing reference suffices: `references/convention-fit.md` owns symbol-level fit with the host as its rule source, and `references/review-areas.md` area 2 was declined by D5-A. The source asks for one conditional reference that its citing step reads only when it applies. The new file goes in `references/`, the one place this repository keeps shared on-demand procedures.

#### Reading at guide time

`docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-01` — Read how: `python3 -c "import os;p='references/canonical-layout.md';t=open(p,encoding='utf-8').read() if os.path.isfile(p) else '';c=open('references/convention-fit.md',encoding='utf-8').read();print({'sections':[l[3:] for l in t.split(chr(10)) if l.startswith('## ')],'urls':t.count('://'),'cited':p in c[c.find('## Inputs'):c.find('## Recording')]})"` — from the toolkit root; proxy: lines starting with `## ` read as the reference's headings, `://` occurrences read as URLs, and the reference path as a substring of convention fit's text from `## Inputs` to `## Recording`, located with `str.find`; negative control: the same command with `references/ponytail-integration.md` in place of `references/canonical-layout.md` (a reference with no `## ` heading and one URL, which no convention-fit input cites) → {'sections': [], 'urls': 1, 'cited': False}, exit 0, at the head and on the stand-in; positive control: the stand-in of E-16 → {'sections': ['The rule', 'Reading', 'Recording'], 'urls': 0, 'cited': True}

Value at emission: `{'sections': [], 'urls': 0, 'cited': False}` at `526ce647` (E-16); after this finding: a non-empty `'sections'` list, `'urls': 0` and `'cited': True` — with the stand-in {'sections': ['The rule', 'Reading', 'Recording'], 'urls': 0, 'cited': True}

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead reads the half the cell does not separate, and the final close runs it too:

`references/convention-fit.md` — From the repository root run `python3 -c "import os;p='references/canonical-layout.md';c=open('references/convention-fit.md',encoding='utf-8').read();t=open(p,encoding='utf-8').read().lower() if os.path.isfile(p) else '';i=c[c.index(chr(10)+'## Inputs'):c.index(chr(10)+'## Checks')];k=c[c.index(chr(10)+'## Checks'):c.index(chr(10)+'1. ')];print(p in i,p in k,sum(t.count(w) for w in ('flutter','android','next.js','lib/','src/','ui/','screens/','widgets/')))"`. It prints whether convention fit's `## Inputs` section names the reference, whether its `## Checks` preamble before check 1 names it, and how many of eight stack names and directory tokens the reference holds. proxy: the reference path as a substring of two sections located with `str.index`, and the eight lowercase tokens `flutter`, `android`, `next.js`, `lib/`, `src/`, `ui/`, `screens/` and `widgets/` counted with `str.count`; negative control: the same command with `p='references/convention-fit.md'` (`plan/leads/L1-neg.cmd`), which reads convention fit's own text as the reference → `False False 1`, its one `Flutter`. On the stand-in the control moves all three values; at the planning base it moves only the third.

Re-run at the planning base `afaa15dd`:
- the cell's command prints `{'sections': [], 'urls': 0, 'cited': False}`, exit 0, and its negative control `{'sections': [], 'urls': 1, 'cited': False}`;
- on the stand-in `pplan` (`78cdabe7`) the cell prints `{'sections': ['The rule', 'Reading', 'Recording'], 'urls': 0, 'cited': True}`, the source's positive-control value, and its negative control the same `{'sections': [], 'urls': 1, 'cited': False}`;
- the lead prints `False False 0` at the planning base and `True True 0` on the stand-in. Its negative control prints `False False 1` at both.

#### What to do

1. **Create `references/canonical-layout.md`.** Open it as convention fit opens: read only when a step that cites it applies; that step keeps its subject and its finding prefix; this file owns where a layout rule comes from, what a reading records, what a departure becomes and its severity. Give it `## ` sections for the rule, the reading and the recording. The stand-in's `The rule`, `Reading` and `Recording` are one shape that fits.
2. **The rule**, in three parts:
   - the structure the stack's own documentation recommends. The stack is read from its dependency manifests at the reviewed commit. The documentation is what its maintainer publishes, never a secondary summary or a model's memory. A reading records the URL, the access date and the page's own version or last-updated line, quotes the recommended layout, and compares at the granularity the documentation uses: a directory tree, layers or build modules. A review has web access (`G-312`). When the page cannot be read, the check fails by name, with the URL and the reason. Nothing is raised from memory, and there is no fallback reading;
   - a departure named with its reason is not a finding when the reason sits in the conventions the repository documents, or, for a card, in its Context, both existing convention-fit inputs. Describing the tree is not a reason, and the tree must follow what is declared;
   - where the documentation recommends no organisation, or fixes only the file conventions its framework reads, the declared structure is the rule. With none declared, the missing declaration is the departure.

   The file names no stack, URL, tree or directory vocabulary.
3. **The reading:**
   - a `git ls-files` census of the top-level source directories at the reviewed commit, with each one's file count and the role the rule gives it;
   - from paths alone, where a human finds the presentation layer, the data layer, code shared across features as against code of one feature, and code of one build variant. A question has no single answer when no directory answers it, or when its files sit among directories whose own role is another. Directories of one role side by side are one answer;
   - the count of imports that run against the dependency direction the rule gives its layers;
   - for a subject that adds a file or directory, where the rule puts that role and where it landed. Where the host already keeps that role in one place, that place wins (`G-316`).
4. **The recording:** one finding of the citing skill per unrecorded departure kind, listing its directories and file counts and citing the URL and the access date. It is medium when one of the four questions has no single answer, and low otherwise (`G-314`). Its expected effect reads the census or the import count.
5. **Size:** 3,400 B at most. IMPL-3's bullet puts this file on `learn-project`'s mandatory path, which `tests/test_project_context_contract.py` bounds at 68,000 B, 3,668 B above the planning base's 64,332 B. The stand-in's file is 2,829 B.
6. **`references/convention-fit.md`**, three edits and nothing else:
   - `## Inputs`: the card input names a new file's place beside a new module, and one more input names the layout rule and its source by the reference's path, `references/canonical-layout.md`;
   - the `## Checks` preamble, before check 1, names that path too: a tree's layout is judged and recorded per `references/canonical-layout.md`, never against itself. So the reference's severity rule governs a layout departure, and `## Recording`'s "at the severity its owner judges" governs every other miss;
   - check 1: its "structure and layering" extends to where each file and directory lives.
7. Change no byte of `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `impl-verify/SKILL.md` or `references/review-areas.md` (D5-A, 0 B).

Reuse:
- the conditional opening of a reference: `grep -n 'Read this file only when a step that cites it applies' references/convention-fit.md` → hit;
- the stand-in `measure/planned.diff` carries every step, at 2,829 B and +235 B. It is evidence a writer may read.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Do not run `tests.test_context_budget_rerecord` or `tests.test_skill_behaviour.ContextCostTests` after IMPL-2's clause is in the tree: one test of each is red until the integration owner's re-record, and the first one writes the fixture (`## Open at planning`).

#### Scope
- Files: `references/convention-fit.md`
- New files: `references/canonical-layout.md`
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints a non-empty `'sections'` list, `'urls': 0` and `'cited': True` at the round's result commit, where the planning base prints `{'sections': [], 'urls': 0, 'cited': False}`. Its negative control prints `{'sections': [], 'urls': 1, 'cited': False}`.
- [ ] The lead prints `True True 0`, where the planning base prints `False False 0`. Its negative control prints `False False 1`.
- [ ] The new reference is at most 3,400 B. It opens conditionally, and it carries the rule's three parts, the reading's four questions with the single-answer test, the import count, the host's single home, and the recording with its medium and low severities, as `#### What to do` steps 1 to 4 name them.
- [ ] Convention fit's card input names a new file's place, its `## Checks` preamble judges a tree's layout by the new reference and never against itself, and check 1 extends to where each file and directory lives.
- [ ] Between the round's wave base, which `close-round` records as `base`, and its result commit, `git diff --stat <base> <result> -- extended-code-review/SKILL.md redo-code-review/SKILL.md latest-changes-review/SKILL.md impl-verify/SKILL.md references/review-areas.md` prints nothing.
- [ ] Neither file is on a context family's mandatory path: the `CLAUDE.md` one-liner prints `[]` for `references/canonical-layout.md` and for `references/convention-fit.md` at the round's result commit.
- [ ] The whole-tree readers measured to open the two files pass at the round's result commit:
  - `tests.test_falsifiable_card_contract.CoverageFloorLimitTests`;
  - `tests.test_finding_guard.FindingGuardTests`' `test_both_parsers_read_every_tracked_document_identically` and `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused`;
  - `tests.test_gate_reader_scope_contract.ContractTextTests` and `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests.test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit`;
  - `tests.test_lightweight_contract`: `LightweightContractTests`' `test_every_reference_citation_inside_a_reference_resolves` and `test_every_reference_is_cited_by_an_active_instruction`; `RepeatableArtifactTests`' `test_no_active_instruction_mints_a_name_from_its_predecessor` and `test_no_active_instruction_names_a_fixed_output_path`;
  - `tests.test_project_context_contract.LearnProjectFanoutContractTests`, after IMPL-3;
  - `tests.test_report_content_contract_2`: `LandedDecisionContractTests` and `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests`' `test_contract_mutations_redden_the_exact_named_set` and `test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`' `test_the_effort_rule_has_exactly_one_home` and `test_the_uplift_rule_has_exactly_one_home`; `ManagedProbeWorkspaceContractTests`; `RuntimeExecutionContractTests.test_the_two_measuring_runs_rule_now_lives_in_exactly_one_binding_file`;
  - `tests.test_skill_behaviour`: `DetachedLaunchBoundaryTests`, `ReadOnlyAgentClassTests`, `RuntimeActionConsumerTests` and `StandaloneMandatedGateRuleTests`;
  - `tests.test_tests_review_contract`: `TestsReviewFlakeLensTests` and `TestsReviewLaneLensTests.test_the_reader_this_finding_closes_against_is_above_its_emission`;
  - `tests.test_context_budget_rerecord.ContextBudgetRerecordTests`, after the integration owner's re-record.
- [ ] The corpus sweeps whose live subject holds the two files pass at the round's result commit:
  - `tests.test_falsifiable_card_contract.CoverageFloorLimitTests`' three sweeps;
  - `tests.test_finding_guard.FindingGuardTests`' `test_every_tracked_artifact_agrees_with_the_rendered_document`, `test_no_line_a_reader_is_shown_is_quoted`, `test_no_quoted_range_overlaps_or_runs_past_the_document`, `test_both_parsers_read_every_tracked_document_identically` and `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused`;
  - `tests.test_gate_reader_scope_contract.ContractTextTests.test_the_rule_has_exactly_one_home` and `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - the four `tests.test_lightweight_contract` sweeps named above, and `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`' two `…_has_exactly_one_home` sweeps, and `ManagedProbeWorkspaceContractTests`' `test_active_instructions_expose_no_lower_level_probe_route`, `test_every_documented_managed_route_uses_the_fixed_grammar` and `test_no_active_instruction_contains_an_executable_clone_route`;
  - `tests.test_lightweight_contract.RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`, for the new path.
- [ ] The card changes no file outside its Scope, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A reference that names a stack, for example "Flutter", prints a third lead value of at least 1, as convention fit's own text does under the negative control.
- A reference that holds a URL prints `'urls'` of at least 1, which the planning base's ponytail control shows.
- A convention-fit citation placed only under `## Recording` leaves the cell's `'cited'` and both of the lead's first values `False`: the cell reads from `## Inputs` to `## Recording`, and the lead reads `## Inputs` and the `## Checks` preamble.
- A reference over 3,400 B can take `learn-project`'s invocation to 68,000 B once IMPL-3 cites it, and `LearnProjectFanoutContractTests.test_frontmatter_description_and_memory_budget_are_unchanged` then fails.
- Whether a reviewer reaches the right findings on a real tree is not testable inside this card, and why: it needs a fresh review of a consumer tree with the release installed. BC-6 reads it.

#### Test scenarios
- **Unit:** the cell and the lead print the after-values at the result commit, and each fails on its named mutation: a URL, a stack name, or the citation moved under `## Recording`.
- **Integration:** every reader and sweep the Definition of Done names passes in the integrated whole-tree run with no test edited.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4

### IMPL-2: `impl-guide/SKILL.md` Step 2 item 5 places a card's new file by `references/canonical-layout.md` in one conditional clause, and the integration owner re-records the two figures it moves in a commit of their own

**Source:** `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — canonical source layout
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6098 tests in 727.2s across 127 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ad036337fd44aa07b4e73071bd0b50764fc4c5da` on this host by the full gate of `close-round 1 c30-gu-w1 --final`. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_skill_behaviour` 8.4 s (296 tests), `tests.test_skill_payload_budget` 0.3 s (31 tests), `tests.test_context_budget_rerecord` 26.0 s (28 tests), `tests.test_version_consistency` 0.3 s (32 tests), `tests.test_lightweight_contract` 14.0 s (132 tests), `tests.test_runtime_execution_contract` 33.4 s (340 tests), `tests.test_falsifiable_card_contract` 7.1 s (217 tests), `tests.test_artifact_roots` 0.9 s (3 tests), `tests.test_full_measurements_contract` 0.5 s (17 tests), `tests.test_gate_reader_scope_contract` 2.6 s (25 tests), `tests.test_goal_loop_contract` 28.5 s (38 tests), `tests.test_naming_ceiling_contract` 0.2 s (4 tests), `tests.test_operator_intake_research_contract` 0.2 s (11 tests), `tests.test_project_context_contract` 0.5 s (23 tests), `tests.test_prototype_delivery_handoff_contract` 0.2 s (16 tests), `tests.test_review_cycle_change_brief_contract` 0.6 s (44 tests), `tests.test_review_cycle_phase_contract` 5.7 s (274 tests), `tests.test_tests_review_contract` 0.5 s (83 tests), `tests.test_report_content_contract_2` 311.2 s (130 tests), `tests.test_round_evidence` 166.8 s (230 tests), `tests.test_finding_guard` 88.2 s (180 tests), `tests.test_lifecycle_gate_dispatch` 119.2 s (120 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

The planner places a card's new files from the host alone. Step 2 says "New code follows repo-wide conventions, not a module's own", and item 5 asks a card that creates a module why no existing library suffices (E-06). A card's `#### Scope` names its new files and a writer creates nothing else, so placement is decided in the plan (C-06). Nothing points the planner at a layout rule, so a card adds a file to a by-type tree wherever its nearest sibling sits. D3-A chose one clause in item 5 and nothing in the worker protocol. Kept in the sentence that holds "when it exists", the citation is conditional, and `impl-guide`'s mandatory path does not grow by the reference. The clause still moves `mandated_delivery_round`, whose chain is `impl-guide`, `start-impl`, `impl-verify` and `outcome-review`, by its own bytes, and a test reads that record by equality (E-15, C-07).

#### Reading at guide time

`docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-02` — Read how: `python3 -c "t=open('impl-guide/SKILL.md',encoding='utf-8').read();s=t.index(chr(10)+'### Step 2: ');e=t.index(chr(10)+'### Step 3: ',s);print(any('references/canonical-layout.md' in l for l in t[s:e].split(chr(10))))"` — from the toolkit root; proxy: the Step 2 section between the `### Step 2: ` and `### Step 3: ` headings, located with `str.index`, and the reference path as a substring of its lines; negative control: the same command with `### Step 3: ` and `### Step 4: ` in place of `### Step 2: ` and `### Step 3: ` → False, exit 0, at the head and on the stand-in; positive control: the stand-in of E-16 → True

Value at emission: `False` at `526ce647` (E-16); after this finding: True

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead reads the clause's bytes and its conditional citation, and the final close runs it too:

`impl-guide/SKILL.md` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_files;r='references/canonical-layout.md';t=open('impl-guide/SKILL.md',encoding='utf-8').read();print(len(t.encode()),r in t and r.split('/')[1] not in [p.name for p in invocation_files('impl-guide')])"`. It prints the skill's bytes, then whether the skill names the reference while `invocation_files('impl-guide')` leaves it off the mandatory path. proxy: the reference path as a substring of the skill's text; negative control: the same command with `r='references/untrusted-content.md'` (`plan/leads/L2-neg.cmd`), a reference the skill cites on its mandatory path → `47889 False` at the planning base and `47953 False` on the stand-in. The control does not reach the first value, which reads the same bytes.

Re-run at the planning base `afaa15dd`:
- the cell's command prints `False`, exit 0, and its negative control `False`;
- on the stand-in `pplan` (`78cdabe7`) the cell prints `True`, the source's positive-control value, and its negative control `False`;
- the lead prints `47889 False` at the planning base and `47953 True` on the stand-in. With the clause written as its own sentence it prints `47949 False` (`plan/runs/probes.log`).

#### What to do

1. Append one clause to item 5's sentence, the one that holds "when it exists": a new file's path follows `references/canonical-layout.md`. That is the source's clause, `, and a new file's path follows` with the backticked path, +64 B. The clause stays inside that sentence, so the citation reads as conditional and the reference does not join this skill's mandatory path. The rest of `G-316`, the host's single home first and a reason in the card's Context, lives in the reference, which reads that reason through convention fit's card input (C-04).
2. Change no other byte of `impl-guide/SKILL.md`. The file has 111 B under its 48,000 B payload target, and at 48,001 B `python3 tools/skill_payload_budget.py` exits 1.
3. Change no byte of `references/worker-execution-protocol.md` or `start-impl/SKILL.md` (D3-A, 0 B).
4. After the clause, `python3 tools/context_budget_rerecord.py check --root .` exits 1 and names exactly the two `mandated_delivery_round` fields, each live value the recorded one plus the clause's bytes. Any other line is a defect of the card's bytes. Do not run `context_budget_rerecord.py apply` in any form: the re-record is the integration owner's step, after the clause is committed (`## Execution plan`).

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Do not run `tests.test_context_budget_rerecord` or `tests.test_skill_behaviour.ContextCostTests`, and list neither as a pending integration check: `ContextBudgetRerecordTests.test_apply_on_unchanged_tree_writes_nothing` and `ContextCostTests.test_the_recorded_mandated_delivery_round_matches_a_live_remeasure` are red on this card's bytes until the re-record, and the first writes `tests/fixtures/skill-behaviour/context-budget.json` (`## Open at planning`). The final gate runs both after the re-record.

#### Scope
- Files: `impl-guide/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-02`'s reading prints `True` at the round's result commit, where the planning base prints `False`. Its negative control prints `False`.
- [ ] The lead prints `<b> True` with `b` at most 48,000, where the planning base prints `47889 False`. Its negative control prints `<b> False`.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with `TARGET_BYTES` 48,000 and `TARGET_EXEMPTIONS` empty.
- [ ] Between the round's wave base and its result commit, `git diff --stat <base> <result> -- references/worker-execution-protocol.md start-impl/SKILL.md` prints nothing.
- [ ] The re-record is its own commit. Between the round's wave base and its result commit, exactly one commit changes `tests/fixtures/skill-behaviour/context-budget.json`. It changes no other path, it follows the commit that adds the clause, and its diff moves only `mandated_delivery_round`'s `mandatory_path_bytes` and `distinct_bytes`, each by the clause's bytes: with the source's +64 B, 878,074 → 878,138 and 432,245 → 432,309.
- [ ] After that commit, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and no family maximum or ceiling moves: the `CLAUDE.md` one-liner prints `[(<h>, 'delivery')]` for `impl-guide/SKILL.md`, with `h` 45,233 less the clause's bytes (45,169 with the source's clause).
- [ ] The whole-tree readers measured to open `impl-guide/SKILL.md` pass at the round's result commit:
  - `tests.test_artifact_roots.ArtifactRootWriterContractTests`;
  - `tests.test_falsifiable_card_contract`: `CardPointStatesAClaimTests`, `ControlKeyScopeTests`, `CoverageFloorLimitTests`, `DoDBulletScopeTests`, `IvReachDeclaresItselfTests`, `MandatoryCardWalkTests`, `PinnedLiteralKeyTests.test_impl_guide_obliges_the_planner_to_check_every_printed_key`, `TestCommandOutputReadingTests`, `UnsatisfiableGateDoDTests` and `WallClockDoDTests`;
  - `tests.test_finding_guard.FindingGuardTests`' `test_both_parsers_read_every_tracked_document_identically` and `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused`;
  - `tests.test_full_measurements_contract.AcceptanceSweepOwnershipTests`;
  - `tests.test_gate_reader_scope_contract`: `ContractTextTests` and `PlannerTemplateTests`;
  - `tests.test_goal_loop_contract.GoalConditionLengthContractTests`' `test_impl_guide_goal_summary_keeps_outcome_after_cumulative_clean`, `test_parent_review_cycle_activates_goal_without_a_second_user_prompt`, `test_second_generation_verification_resume_resolves_original_goal_package`, `test_the_char_bound_has_exactly_one_home` and `test_unattempted_lcr_package_has_an_explicit_canonical_successor`;
  - `tests.test_lifecycle_gate_dispatch`: `InstalledToolkitRecipeSweepTests.test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit` and `MarkdownReaderClassClosureTests`;
  - `tests.test_lightweight_contract`: `AllowlistContractTests`, `DocumentedReportTemplateTests`, `DocumentedTemplateTests`, `HandoffTemplateContractTests` and `ObservableProhibitionContractTests`; `LightweightContractTests`' `test_active_skills_do_not_reference_removed_runtime`, `test_all_literal_markdown_references_exist`, `test_every_reference_is_cited_by_an_active_instruction`, `test_every_skill_has_frontmatter_and_shared_reference_link`, `test_impl_guide_package_admission_has_one_explicit_rooted_input_contract`, `test_no_skill_commits_through_a_plain_git_commit` and `test_workflow_skills_use_one_text_lifecycle`; `RepeatableArtifactTests`' `test_no_active_instruction_mints_a_name_from_its_predecessor`, `test_no_active_instruction_names_a_fixed_output_path` and `test_repeatable_producers_document_a_minute_stamp`;
  - `tests.test_naming_ceiling_contract.NamingCeilingDocumentationTests`;
  - `tests.test_operator_intake_research_contract.OperatorIntakeResearchContractTests`' `test_impl_guide_conversation_consumes_the_shared_intake_before_op_emission` and `test_impl_guide_conversation_dispatch_mutations_fail_closed`;
  - `tests.test_project_context_contract.LearnProjectFanoutContractTests`;
  - `tests.test_prototype_delivery_handoff_contract`: `ImplementationPackageAdmissionContractTests` and `PrototypeCommentDumpIntakeRefusalTests`;
  - `tests.test_report_content_contract_2`: `LandedDecisionContractTests` and `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests`' `test_contract_mutations_redden_the_exact_named_set`, `test_midflight_delivery_reuses_the_existing_guide_for_goal_bootstrap` and `test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_review_cycle_phase_contract`: `CycleAContinuationDocumentationTests` and `PlanDryRunTests.test_the_rule_is_owned_by_the_phase_machine_reference_and_mandated`;
  - `tests.test_round_evidence.RoundEvidenceTests.test_template_integration_wave_and_record_only_files_cell`;
  - `tests.test_runtime_execution_contract`: `BlockedRoundRecardingContractTests`, `ExecutionPlanTierTests`, `JudgmentRoutingContractTests`, `ManagedProbeWorkspaceContractTests` and `WaveAxisRelationTests`; `RuntimeExecutionContractTests`' `test_cards_and_execution_plans_carry_no_vendor_model_name`, `test_delivery_skills_speak_the_three_tier_vocabulary`, `test_every_admission_mandating_skill_requires_a_launched_sub_agent`, `test_promoted_guide_with_zero_standard_cards_keeps_global_profile`, `test_standard_start_profile_is_explicit_runtime_neutral_and_bounded` and `test_the_two_measuring_runs_rule_now_lives_in_exactly_one_binding_file`;
  - `tests.test_skill_behaviour`: `AgentBriefBoundaryTests`, `AgentRecoveryBriefTests`, `DetachedLaunchBoundaryTests`, `DoDQualifierGuidelineTests`, `ExpectedEffectWiringTests`, `HandoffInstructionHomeTests`, `HandoverIntentPrecedenceTests`, `ImplGuidePackageAreaSplitTests`, `ImplementationPackageAdmissionBehaviourTests`, `MinuteStampedBoundaryRuleTests`, `OperatorFindingsEffectsObligationTests`, `ReMeasurementBranchTests`, `ReadOnlyAgentClassTests`, `ReasoningTierDefaultTests`, `ReferenceClassificationPinTests`, `RequiredEvidenceTests`, `RequirementMeaningCasesTests`, `ReviewClusterCoverageTests`, `RoutingTests`, `RuntimeActionConsumerTests`, `RuntimeExecutionBriefTests`, `SeverityMappingAccuracyTests`, `SharedRuleWiringTests`, `SocketFixtureRuleTests`, `StableWorkerProtocolTests`, `StandaloneMandatedGateRuleTests`, `TerminalBlockOperatorRoutingTests` and `UntrustedContentWiringTests`;
  - `tests.test_skill_payload_budget`: `SkillDiscoveryCompletenessTests` and `SkillPayloadBudgetTests`; `HeadroomRuleTests`' `test_forcing_the_live_binding_below_the_floor_exercises_the_relation`, `test_the_json_rendering_carries_no_headroom_line` and `test_the_live_tree_cannot_re_derive_the_target_under_the_hard_cap`; `TargetExemptionTests`' `test_main_reports_no_exemption_when_the_list_is_empty` and `test_no_discovered_skill_currently_needs_the_waiver`;
  - `tests.test_tests_review_contract`: `TestsReviewFlakeLensTests`; `TestsReviewLaneLensTests`' `test_the_reader_this_finding_closes_against_is_above_its_emission` and `test_this_card_leaves_the_delivery_skills_alone`;
  - after the integration owner's re-record: `tests.test_skill_behaviour.ContextCostTests` and `PerFileClaimInContextBudgetTests`; `tests.test_context_budget_rerecord.ContextBudgetRerecordTests`; and `tests.test_version_consistency.VersionConsistencyTests`' `test_a_ledger_naming_another_raise_commit_is_detected`, `test_a_moved_fixture_ceiling_reddens_the_context_ledger` and `test_the_context_ledger_agrees_with_the_budget_fixture`, the fixture's readers.
- [ ] The corpus sweeps whose live subject holds `impl-guide/SKILL.md` pass at the round's result commit:
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests`' three sweeps and `TestCommandOutputReadingTests`' three;
  - `tests.test_finding_guard.FindingGuardTests`' five sweeps IMPL-1 names;
  - `tests.test_gate_reader_scope_contract.ContractTextTests.test_the_rule_has_exactly_one_home` and `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lightweight_contract`: `LightweightContractTests`' `test_every_skill_has_frontmatter_and_shared_reference_link`, `test_no_skill_commits_through_a_plain_git_commit`, `test_active_skills_do_not_reference_removed_runtime`, `test_all_literal_markdown_references_exist` and `test_every_reference_is_cited_by_an_active_instruction`; `DocumentedReportTemplateTests`' eight sweeps; `ObservableProhibitionContractTests.test_every_expected_effects_author_reaches_all_four_prohibitions`; `HandoffTemplateContractTests.test_every_documented_handoff_template_carries_all_five_fields`; and `RepeatableArtifactTests`' two instruction sweeps;
  - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `RuntimeExecutionContractTests.test_every_admission_mandating_skill_requires_a_launched_sub_agent`; `ExecutionPlanTierTests`' `test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template` and two `…_has_exactly_one_home` sweeps; `ManagedProbeWorkspaceContractTests`' three sweeps.
- [ ] The card changes no file outside its Scope. `tests/fixtures/skill-behaviour/context-budget.json` changes only by the integration owner's re-record, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A clause written as its own sentence with no condition word puts the reference on `impl-guide`'s mandatory path: the lead's second value reads `False`, and `check` names `mandatory_path_bytes` 2,825 B above the stand-in's (`plan/runs/probes.log`).
- A clause longer than 111 B takes the skill past 48,000 B, and `python3 tools/skill_payload_budget.py` exits 1.
- A clause that holds `docs/audits` or `docs/impl-guides`, or sits beside a line that does, changes the skill's legacy-literal fingerprint, and `tests.test_artifact_roots.ArtifactRootWriterContractTests` fails.
- A vendor model name in the clause fails `RuntimeExecutionContractTests.test_cards_and_execution_plans_carry_no_vendor_model_name`, which reads this skill.
- Whether a planner places a real card's new file where the rule puts it is not testable inside this card, and why: it needs a later guide over a target whose tree departs. No reading in this cycle observes one.

#### Test scenarios
- **Unit:** the cell and the lead print the after-values at the result commit. The lead fails on a clause moved out of the conditional sentence, and the payload tool on a clause over 111 B.
- **Integration:** before the re-record, exactly the two named readers fail on the card's bytes; after the integration owner's re-record commit, every reader the Definition of Done names passes and `check` prints `0 files changed`.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-3: `learn-project/SKILL.md` 1c records the layout rule's source and the census per `references/canonical-layout.md`, inside its invocation budget

**Source:** `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-03`
**Severity/Priority:** low
**Workstream:** A — canonical source layout
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6098 tests in 727.2s across 127 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ad036337fd44aa07b4e73071bd0b50764fc4c5da` on this host by the full gate of `close-round 1 c30-gu-w1 --final`. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_project_context_contract` 0.5 s (23 tests), `tests.test_skill_behaviour` 8.4 s (296 tests), `tests.test_lightweight_contract` 14.0 s (132 tests), `tests.test_runtime_execution_contract` 33.4 s (340 tests), `tests.test_skill_payload_budget` 0.3 s (31 tests), `tests.test_artifact_roots` 0.9 s (3 tests), `tests.test_falsifiable_card_contract` 7.1 s (217 tests), `tests.test_gate_reader_scope_contract` 2.6 s (25 tests), `tests.test_goal_loop_contract` 28.5 s (38 tests), `tests.test_review_cycle_change_brief_contract` 0.6 s (44 tests), `tests.test_review_cycle_phase_contract` 5.7 s (274 tests), `tests.test_tests_review_contract` 0.5 s (83 tests), `tests.test_report_content_contract_2` 311.2 s (130 tests), `tests.test_finding_guard` 88.2 s (180 tests), `tests.test_lifecycle_gate_dispatch` 119.2 s (120 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Step 1c lists the files and says "Identify layers (src, lib, api, domain, infrastructure, ui, tests)". The skill reads no documentation and records no layout source, and its guideline "Discover, don't impose" leaves judgement to code review (E-14). The `## Project Structure` it writes is a directory tree with layer descriptions, so a later planner, writer or reviewer learns the tree but not the rule it is measured against. P4, accepted by D6-A, records the rule's source and the census there. A census describes the tree, so it records no departure (C-03). The citation is unconditional, so the reference joins `learn-project`'s mandatory path. That path is bounded at 68,000 B by `tests/test_project_context_contract.py`, the one budget the skill has outside every family.

#### Reading at guide time

`docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-03` — Read how: `python3 -c "t=open('learn-project/SKILL.md',encoding='utf-8').read();s=t.index(chr(10)+'#### 1c. ');e=t.index(chr(10)+'#### 1d. ',s);print(any('references/canonical-layout.md' in l for l in t[s:e].split(chr(10))))"` — from the toolkit root; proxy: the 1c section between the `#### 1c. ` and `#### 1d. ` headings, located with `str.index`, and the reference path as a substring of its lines; negative control: the same command with `#### 1b. ` and `#### 1c. ` in place of `#### 1c. ` and `#### 1d. ` → False, exit 0, at the head and on the stand-in; positive control: the stand-in of E-16 → True

Value at emission: `False` at `526ce647` (E-16); after this finding: True

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead reads the skill's invocation, and the final close runs it too:

`learn-project/SKILL.md` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,invocation_files;r='canonical-layout.md';print(invocation_bytes('learn-project'),r in [p.name for p in invocation_files('learn-project')])"`. It prints `learn-project`'s invocation bytes, then whether the reference is on its mandatory path. proxy: none, an exact structural reading of `invocation_files` and `invocation_bytes`; negative control: the same command with `r='convention-fit.md'` (`plan/leads/L3-neg.cmd`), a reference the skill never cites → `64332 False` at the planning base and `67307 False` on the stand-in. The control does not reach the first value, which reads the same bytes.

Re-run at the planning base `afaa15dd`:
- the cell's command prints `False`, exit 0, and its negative control `False`;
- on the stand-in `pplan` (`78cdabe7`) the cell prints `True`, the source's positive-control value, and its negative control `False`;
- the lead prints `64332 False` at the planning base and `67307 True` on the stand-in.

#### What to do

1. Add one bullet to 1c, between the `#### 1c. ` and `#### 1d. ` headings: record the layout rule's source and the census per `references/canonical-layout.md` in the generated `## Project Structure`, recording without moving anything. A census describes the tree, so the bullet records no departure.
2. Write it as a plain instruction, with no condition word, so the reference is on the skill's mandatory path, as the stand-in's bullet is.
3. Keep `learn-project`'s invocation below 68,000 B. With IMPL-1's reference at 3,400 B at most, a bullet of up to 267 B fits. The stand-in's is 146 B, 67,307 B in all.
4. Change no other byte of `learn-project/SKILL.md`, and no byte of `references/claude-md-template.md`.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Do not run `tests.test_context_budget_rerecord` or `tests.test_skill_behaviour.ContextCostTests`: IMPL-2's clause is already in the tree (`## Open at planning`).

#### Scope
- Files: `learn-project/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-03`'s reading prints `True` at the round's result commit, where the planning base prints `False`. Its negative control prints `False`.
- [ ] The lead prints `<b> True` with `b` below 68,000, where the planning base prints `64332 False`. Its negative control prints `<b> False`.
- [ ] `tests.test_project_context_contract.LearnProjectFanoutContractTests.test_frontmatter_description_and_memory_budget_are_unchanged` passes at the round's result commit.
- [ ] The whole-tree readers measured to open `learn-project/SKILL.md` pass at the round's result commit:
  - `tests.test_artifact_roots.ArtifactRootWriterContractTests`;
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests` and `TestCommandOutputReadingTests`;
  - `tests.test_finding_guard.FindingGuardTests`' `test_both_parsers_read_every_tracked_document_identically` and `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused`;
  - `tests.test_gate_reader_scope_contract.ContractTextTests` and `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lifecycle_gate_dispatch`: `InstalledToolkitRecipeSweepTests.test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit` and `MarkdownReaderClassClosureTests`;
  - `tests.test_lightweight_contract`: `AllowlistContractTests`, `DocumentedReportTemplateTests`, `HandoffTemplateContractTests` and `ObservableProhibitionContractTests`; `LightweightContractTests`' `test_active_skills_do_not_reference_removed_runtime`, `test_all_literal_markdown_references_exist`, `test_every_reference_is_cited_by_an_active_instruction`, `test_every_skill_has_frontmatter_and_shared_reference_link` and `test_no_skill_commits_through_a_plain_git_commit`; `RepeatableArtifactTests`' `test_no_active_instruction_mints_a_name_from_its_predecessor` and `test_no_active_instruction_names_a_fixed_output_path`;
  - `tests.test_project_context_contract`: `ClaudeMdTemplateContractTests`, `DiscoveryRecordContractTests`, `LearnProjectFanoutContractTests` and `LearnProjectProcedureTests`;
  - `tests.test_report_content_contract_2`: `LandedDecisionContractTests` and `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests`' `test_contract_mutations_redden_the_exact_named_set` and `test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_review_cycle_phase_contract.CycleAContinuationDocumentationTests`;
  - `tests.test_runtime_execution_contract`: `ExecutionPlanTierTests`' `test_a_declared_corpus_sweep_still_exists_among_the_gate_command_modules`, `test_the_effort_rule_has_exactly_one_home` and `test_the_uplift_rule_has_exactly_one_home`; `ManagedProbeWorkspaceContractTests`; `RuntimeExecutionContractTests`' `test_every_admission_mandating_skill_requires_a_launched_sub_agent` and `test_the_two_measuring_runs_rule_now_lives_in_exactly_one_binding_file`;
  - `tests.test_skill_behaviour`: `AgentBriefBoundaryTests`, `AgentRecoveryBriefTests`, `DetachedLaunchBoundaryTests`, `ExpectedEffectWiringTests`, `HandoffInstructionHomeTests`, `HandoverIntentPrecedenceTests`, `OperatorFindingsEffectsObligationTests`, `ReMeasurementBranchTests`, `ReadOnlyAgentClassTests`, `ReferenceClassificationPinTests`, `ReviewClusterCoverageTests`, `RoutingTests`, `RuntimeActionConsumerTests`, `RuntimeExecutionBriefTests`, `SeverityMappingAccuracyTests`, `SharedRuleWiringTests`, `StandaloneMandatedGateRuleTests`, `TerminalBlockOperatorRoutingTests` and `UntrustedContentWiringTests`, and, after the re-record, `ContextCostTests.test_the_relocated_contract_is_off_every_mandatory_path`;
  - `tests.test_skill_payload_budget`: `SkillDiscoveryCompletenessTests` and `SkillPayloadBudgetTests`, with the `HeadroomRuleTests` and `TargetExemptionTests` tests IMPL-2 names;
  - `tests.test_tests_review_contract`: `TestsReviewFlakeLensTests` and `TestsReviewLaneLensTests.test_the_reader_this_finding_closes_against_is_above_its_emission`;
  - `tests.test_context_budget_rerecord.ContextBudgetRerecordTests`, after the re-record.
- [ ] The corpus sweeps whose live subject holds `learn-project/SKILL.md` pass at the round's result commit: the sweeps IMPL-2 names for `impl-guide/SKILL.md`, but `ExecutionPlanTierTests.test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template`, which reads only the planner.
- [ ] The card changes no file outside its Scope, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A bullet that puts a condition word such as "when" or "if" in its sentence leaves the reference off the mandatory path, and the lead's second value reads `False`.
- A bullet of more than 267 B beside a 3,400 B reference takes the invocation to 68,000 B, and `test_frontmatter_description_and_memory_budget_are_unchanged` fails.
- A bullet that holds `docs/audits` or `docs/impl-guides` gives the skill a legacy-literal fingerprint it has none of, and `ArtifactRootWriterContractTests` fails.
- Whether a real `learn-project` run writes the source and census into a target's `## Project Structure` is not testable inside this card, and why: it needs a run on a target repository, which no reading in this cycle makes.

#### Test scenarios
- **Unit:** the cell and the lead print the after-values at the result commit; the lead fails on a conditioned bullet and the budget test on an oversized one.
- **Integration:** every reader the Definition of Done names passes in the integrated whole-tree run with no test edited.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-4: `kickstart/SKILL.md` Phase 1 derives a new project's first directories from its stack's documented structure per `references/canonical-layout.md`

**Source:** `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-04`
**Severity/Priority:** low
**Workstream:** A — canonical source layout
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6098 tests in 727.2s across 127 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `ad036337fd44aa07b4e73071bd0b50764fc4c5da` on this host by the full gate of `close-round 1 c30-gu-w1 --final`. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_skill_behaviour` 8.4 s (296 tests), `tests.test_lightweight_contract` 14.0 s (132 tests), `tests.test_runtime_execution_contract` 33.4 s (340 tests), `tests.test_skill_payload_budget` 0.3 s (31 tests), `tests.test_artifact_roots` 0.9 s (3 tests), `tests.test_falsifiable_card_contract` 7.1 s (217 tests), `tests.test_gate_reader_scope_contract` 2.6 s (25 tests), `tests.test_goal_loop_contract` 28.5 s (38 tests), `tests.test_project_context_contract` 0.5 s (23 tests), `tests.test_review_cycle_change_brief_contract` 0.6 s (44 tests), `tests.test_review_cycle_phase_contract` 5.7 s (274 tests), `tests.test_tests_review_contract` 0.5 s (83 tests), `tests.test_report_content_contract_2` 311.2 s (130 tests), `tests.test_finding_guard` 88.2 s (180 tests), `tests.test_lifecycle_gate_dispatch` 119.2 s (120 tests). Read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18; the seconds figures are retained only to size the run.

#### Context

Phase 1 creates "a base directory structure tailored to the stack" from a shipped TypeScript example and reads no documentation (E-14). A new project therefore starts on a structure that no later review measures against its stack's. P5, accepted by D6-A, derives the first directories from the stack's own documented structure and records the source in the new `CLAUDE.md`'s `## Project Structure`. "Flat start" and the other rules hold: the documented structure decides where the first directories go, and Flat start decides how many.

#### Reading at guide time

`docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-04` — Read how: `python3 -c "t=open('kickstart/SKILL.md',encoding='utf-8').read();s=t.index(chr(10)+'### Phase 1: ');e=t.index(chr(10)+'### Phase 2: ',s);print(any('references/canonical-layout.md' in l for l in t[s:e].split(chr(10))))"` — from the toolkit root; proxy: the Phase 1 section between the `### Phase 1: ` and `### Phase 2: ` headings, located with `str.index`, and the reference path as a substring of its lines; negative control: the same command with `### Phase 2: ` and `### Phase 3: ` in place of `### Phase 1: ` and `### Phase 2: ` → False, exit 0, at the head and on the stand-in; positive control: the stand-in of E-16 → True

Value at emission: `False` at `526ce647` (E-16); after this finding: True

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead reads the skill's invocation, and the final close runs it too:

`kickstart/SKILL.md` — From the repository root run `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes,invocation_files;r='canonical-layout.md';print(invocation_bytes('kickstart'),r in [p.name for p in invocation_files('kickstart')])"`. It prints `kickstart`'s invocation bytes, then whether the reference is on its mandatory path. proxy: none, an exact structural reading of `invocation_files` and `invocation_bytes`; negative control: the same command with `r='convention-fit.md'` (`plan/leads/L4-neg.cmd`), a reference the skill never cites → `41104 False` at the planning base and `44096 False` on the stand-in. The control does not reach the first value, which reads the same bytes.

Re-run at the planning base `afaa15dd`:
- the cell's command prints `False`, exit 0, and its negative control `False`;
- on the stand-in `pplan` (`78cdabe7`) the cell prints `True`, the source's positive-control value, and its negative control `False`;
- the lead prints `41104 False` at the planning base and `44096 True` on the stand-in.

#### What to do

1. Add one rule to Phase 1's `#### Rules:`, between the `### Phase 1: ` and `### Phase 2: ` headings: derive the first directories from the stack's own documented structure per `references/canonical-layout.md`, and record its source in `CLAUDE.md`'s `## Project Structure`.
2. Write it as a plain rule, with no condition word, so the reference is on the skill's mandatory path, as the stand-in's rule is.
3. "Flat start" and the other three rules hold as written; the documented structure decides where the first directories go, and Flat start how many.
4. Change no other byte of `kickstart/SKILL.md`: the TypeScript example and Phase 0's existing-project guard included.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Do not run `tests.test_context_budget_rerecord` or `tests.test_skill_behaviour.ContextCostTests`: IMPL-2's clause is already in the tree (`## Open at planning`).

#### Scope
- Files: `kickstart/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-04`'s reading prints `True` at the round's result commit, where the planning base prints `False`. Its negative control prints `False`.
- [ ] The lead prints `<b> True`, where the planning base prints `41104 False`. Its negative control prints `<b> False`.
- [ ] The rule sits under `#### Rules:` beside `**Flat start**`, and the four existing rules and the TypeScript example read as at the planning base.
- [ ] The whole-tree readers measured to open `kickstart/SKILL.md` pass at the round's result commit: the readers IMPL-3 names for `learn-project/SKILL.md`, but `tests.test_project_context_contract`'s `ClaudeMdTemplateContractTests`, `DiscoveryRecordContractTests` and `LearnProjectProcedureTests`, which read only `learn-project`. That is, by module:
  - `tests.test_artifact_roots.ArtifactRootWriterContractTests`;
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests` and `TestCommandOutputReadingTests`;
  - `tests.test_finding_guard.FindingGuardTests`' `test_both_parsers_read_every_tracked_document_identically` and `test_no_tracked_lifecycle_artifact_in_this_repository_is_refused`;
  - `tests.test_gate_reader_scope_contract.ContractTextTests` and `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lifecycle_gate_dispatch`: `InstalledToolkitRecipeSweepTests.test_tracked_recipes_resolve_toolkit_executables_from_the_toolkit` and `MarkdownReaderClassClosureTests`;
  - `tests.test_lightweight_contract`: the classes and tests IMPL-3 names;
  - `tests.test_project_context_contract.LearnProjectFanoutContractTests`;
  - `tests.test_report_content_contract_2`: `LandedDecisionContractTests` and `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests`' two tests IMPL-3 names, and `tests.test_review_cycle_phase_contract.CycleAContinuationDocumentationTests`;
  - `tests.test_runtime_execution_contract`: the classes and tests IMPL-3 names;
  - `tests.test_skill_behaviour`: the nineteen classes IMPL-3 names, and, after the re-record, `ContextCostTests.test_the_relocated_contract_is_off_every_mandatory_path`;
  - `tests.test_skill_payload_budget` and `tests.test_tests_review_contract`: the classes and tests IMPL-3 names;
  - `tests.test_context_budget_rerecord.ContextBudgetRerecordTests`, after the re-record.
- [ ] The corpus sweeps whose live subject holds `kickstart/SKILL.md` pass at the round's result commit: the ones IMPL-3 names.
- [ ] The card changes no file outside its Scope, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A rule that puts a condition word such as "when" or "if" in its sentence leaves the reference off the mandatory path, and the lead's second value reads `False`.
- A rule that holds `docs/audits` or `docs/impl-guides` gives the skill a legacy-literal fingerprint it has none of, and `ArtifactRootWriterContractTests` fails.
- A rule that names `` `npm test` ``, `` `pytest` ``, `` `go test` `` or `` `cargo test` ``, or says "run if possible", makes `kickstart` a skill that suggests a test command without the reading rule, and `TestCommandOutputReadingTests.test_every_skill_suggesting_a_test_command_states_the_reading_rule` fails: today the skill suggests none and names no "live pipe" or "failure block".
- Whether a real `kickstart` run creates the directories a stack documents is not testable inside this card, and why: it needs a run in an empty repository, which no reading in this cycle makes.

#### Test scenarios
- **Unit:** the cell and the lead print the after-values at the result commit; the lead fails on a conditioned rule.
- **Integration:** every reader the Definition of Done names passes in the integrated whole-tree run with no test edited.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its one agent is delegated. It runs through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. The agent is `standard`, and its integrator and fix stages run at that tier. It writes IMPL-1, IMPL-2, IMPL-3 and IMPL-4 in that order. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close, except the close's own re-record commit.

### Guide execution wave 1 (one agent, four cards in order)
- Relation forced by: dependency — IMPL-2, IMPL-3 and IMPL-4 each cite `references/canonical-layout.md`, which IMPL-1 creates this round, so they share Agent 1 and run after IMPL-1, in the order IMPL-1, IMPL-2, IMPL-3, IMPL-4; and records a measurement over another card's bytes — IMPL-3's and IMPL-4's leads print invocation bytes that include IMPL-1's reference, so every figure is read at the round's result commit, after IMPL-4
- **Agent 1 — Workstream A: canonical source layout** — IMPL-1, IMPL-2, IMPL-3, IMPL-4 — files: `references/canonical-layout.md`, `references/convention-fit.md`, `impl-guide/SKILL.md`, `learn-project/SKILL.md`, `kickstart/SKILL.md` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 4 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus the tests that read its files. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely, for Agent 1, card by card:
- after IMPL-1: its cell, the cell's negative control, its lead and the lead's control, each in its own invocation; then its Definition of Done's readers and sweeps by class or test name, `LearnProjectFanoutContractTests` excepted until IMPL-3;
- after IMPL-2: its cell and lead with their controls; `python3 tools/skill_payload_budget.py`; `python3 tools/context_budget_rerecord.py check --root .`, which exits 1 naming exactly the two `mandated_delivery_round` fields; then its readers by name, the four "after the re-record" lines excepted;
- after IMPL-3 and after IMPL-4: each cell and lead with their controls, then the readers by name;
- once after IMPL-4: the `CLAUDE.md` context one-liner for the five Scope files, `wc -c` over them, and `python3 tools/skill_payload_budget.py` again.

Not in a worker:
- the whole suite;
- `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_version_consistency` and `tests.test_project_context_contract`, each whole;
- `tests.test_wave_driver*`, `tests.test_report_content_contract*`, `tests.test_round_evidence*`, `tests.test_round_close*`, `tests.test_review_cycle_phase_contract*` and `tests.test_delivery_flow_e2e*`, each whole;
- once IMPL-2's clause is in the tree, `tests.test_context_budget_rerecord` in any form and `tests.test_skill_behaviour.ContextCostTests`: one test of each is red until the re-record, and the first writes the fixture;
- `python3 tools/context_budget_rerecord.py apply`, in any form.

The whole-tree gate runs the modules. Run every reading from the repository root under the skills-runtime venv interpreter first on `PATH`, with `PYTHONPATH` and `VIRTUAL_ENV` unset, as `scripts/env.sh` sets them. If a sandbox cannot run one, it is a pending check, and the final close runs it.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- Wave 1. The delegated run `c30-cl-w1` is prepared with `--cards IMPL-1,IMPL-2,IMPL-3,IMPL-4` and closed by `close-round 1 c30-cl-w1 --final`, under the integration owner that `close-round` records. If the integrator stage commits nothing, follow `## Open at planning`. If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- Context re-record, the two-pass re-record `OP-02` owes (`G-321`). Relation 3 derived two moved figures, both from IMPL-2's clause, and no family maximum moves.
  - In the close: measured on the stand-in, the `context` step's plain `apply` prints `context budget: apply OK; 1 files changed` and writes only the two `mandated_delivery_round` figures of `tests/fixtures/skill-behaviour/context-budget.json`. The step stages that one path, and the `commit` step lands it through `lifecycle_gate_dispatch.py --commit-index` as its own commit, `chore(context): re-record the context figures wave 1 moved`. The integrator's clause commit is the first pass, and this commit the second. No `close:context` stop is expected.
  - Fallback, if the `context` or `commit` step stops: the integration owner runs `python3 tools/context_budget_rerecord.py apply --advance-provenance --root .` at a clean HEAD carrying IMPL-2's bytes, commits that one path through `lifecycle_gate_dispatch.py --commit-index --message-file <file>`, and repeats the command, which prints `context budget: provenance verified; 0 files changed`. Then the close is rerun. That is `CLAUDE.md`'s two-pass route and the 16.12.26 and 16.12.27 rounds' recovery, measured byte-identical to the in-close commit.
  - Either way, `python3 tools/context_budget_rerecord.py check --root .` then prints `context budget: check OK; 0 files changed`, and the integration boundary admits the fixture as a re-record output, which no agent line grants.
- Whole-tree gate. The final close's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, after the re-record. It runs under the host gate lock the coordinator's close sets, on a quiet host (`## Open at planning`), with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs the cards' readings in its clean clone:
  - IMPL-1: `OP-01`'s command and its lead;
  - IMPL-2: `OP-02`'s command and its lead;
  - IMPL-3: `OP-03`'s command and its lead;
  - IMPL-4: `OP-04`'s command and its lead.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-cl` and the run directory `records.noindex/c30-cl-w1`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`, with the `--integration-path`/`--integration-repair` pairs the final close's handover carries, if any.
- Release step. Under `G-162` and `G-175` the coordinator releases 16.12.29 once, after every card of the packages that release carries is verified. `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the release, after `CLAUDE.md`'s readers run, and the release's `./install.sh` in the primary checkout puts the rule on the installed skills' path.
- The NOP review. After the release is installed, the coordinator asks the NOP orchestrator for a fresh whole-tree `/extended-code-review` or `/redo-code-review` of `app/lib` at the head of `nop-figma-parity-20261102`, and for the exact path of its report. The coordinator reads the premise first, names only, and nothing of the consumer is opened beyond that command and the report's `## Findings` table.
- Closing outcome, at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261126-2225-canonical-layout.md` re-runs `OP-01` to `OP-04`'s readings with their controls, and the closing acceptance's reading with `R` set to the NOP report's absolute path. Business-verify then reads the Goal doc's BC-1 to BC-8.

## Handoff
- Source: `docs/audits/operator-findings-20261126-2225-canonical-layout.md`
- Scope: `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-01`, `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-02`, `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-03`, `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-04`
- State: `planned`
- Evidence: `uncommitted`; planned at `afaa15dd56e8a4c3b44922183e41392d16e66967`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261126-2225-canonical-layout-impl-guide-20261127-0010.md`
