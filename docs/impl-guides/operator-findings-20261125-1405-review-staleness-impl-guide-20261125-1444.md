# Implementation guide — 16.12.27: review staleness — `redo-code-review` records its unreviewed range (OP-01) and the `review-cycle` terminator shows how stale the last code review is (OP-02)

**Toolkit version:** 16.12.26
**Source:** `docs/audits/operator-findings-20261125-1405-review-staleness.md`
**Generated:** 2026-11-25 15:20 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261125-1405-review-staleness-impl-guide-20261125-1444-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261125-1405-review-staleness-impl-guide-20261125-1444.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261125-1444.md`
**Acceptance sweep:** none

## Subject history and triage

This guide plans the 16.12.27 package from one root, `docs/audits/operator-findings-20261125-1405-review-staleness.md`. Its two findings become two cards:
- `OP-01` → IMPL-1: `redo-code-review` records the **Unreviewed range** that v105 `CR-01` added to `extended-code-review`.
- `OP-02` → IMPL-2: every `review-cycle` terminator report prints how stale the target's last code review is.

The source is Mateusz's 2026-11-25 answer "D1-B / D2-B / podnieś limit jeśli trzeba" to v105's two open operator questions. `docs/audits/operator-decisions-20261125-1442-v105-questions.md#G-283` and `#G-284` record it. The floor is `low` and both rows are `medium`, so both clear the severity filter. The source's own Handoff suggested `medium`, which would card the same two rows.

The package stamp `1444` is this planning run's identity: the run started at 14:44 CET on 2026-11-25. The coordinator writes the parent cycle plan under the same stamp after this guide. The planner wrote this guide and its Goal doc off-tree and ran the staged gate and plan admission in a shared clone (`## Planning base and evidence`).

`python3 references/finding_guard.py open --root .` at the planning base lists 58 refs of 1,803 findings. `OP-01` and `OP-02` are among them, both `unplanned`. None of the other 56 is a recurrence of a subject here. Each open ref's own finding row was matched against the two subjects' keywords: `Unreviewed range`, `unreviewed`, `audited commit`, `shortstat`, `merge-base`, `is-ancestor`, `terminator`, `redo-code-review`, `staleness` and `Audit metadata`. The rows that matched name other subjects:
- `#IV-12` and `#IV-18` of `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md`: a docstring enumeration and a launcher-verb comment;
- `docs/impl-guides/operator-findings-20260908-1112-round-21-package-impl-guide-20260908-1205-verify-report-20260908-1436.md#IV-02`: writers of the `docs/plumbrule/` root.

Before each finding became a card, its subject's lineage was walked through every finding row in `docs/audits/` and `docs/impl-guides/` that names it. The convergence gate fires for neither subject, because no attempted cycle failed to land:
- **`OP-01`, a code review's unreviewed range.** The one earlier finding on the subject is `docs/audits/pragmatic-review-report-v105.md#CR-01`. It named `extended-code-review` only, and the coordinator repaired it inline by direct commit `e516441c` and closed it `landed` (`docs/audits/operator-decisions-20261125-1436-v105-cr01-cr03-landed.md#G-280`). No guide wrote a card for it, so that cycle is not attempted. v105's first open question kept `redo-code-review` out of that repair. Attempted count 0.
- **`OP-02`, code-review staleness in the terminator report.** No earlier finding names it. The terminator findings before it are about other subjects: unattended running (`docs/audits/operator-findings-20260904-0840-continuous-mode.md#OP-02`), evidence close (`docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md#OP-01`) and the wrap-up offer (`docs/audits/pragmatic-review-report-v38.md#CR-04`). Each converged. Attempted count 0.

The paperwork gate does not fire either. Neither subject had an earlier cycle of its own, and the one adjacent cycle changed `extended-code-review/SKILL.md`, a product file.

This guide proposes nothing `rejected`, `discharged` or `landed` and writes no decision row. No card waits for an operator decision.

Mateusz's standing direction is "Bez efektu produkcyjnego nie ma zmiany". Each card's Definition of Done therefore ends in its production reading:
- IMPL-1: the real `redo-code-review/SKILL.md` Step 2 names the receiving head and the **Unreviewed range** it records.
- IMPL-2: the real terminator section carries the line. Following it read-only at the Flutter NOP head `10dbb71a` prints that line's commit and shortstat, with no mark.

The effect on a later report sits outside this round. It is the first `redo-code-review` report committed onto another head, and the first terminator report written by a session that runs the installed 16.12.27 skill. The closing outcome may read either if one exists, and gates on neither.

## Planning base and evidence

- The planning base is `6b693bdafcead9e0a27fb459d75422e8afc02d08`, the commit of G-283 and G-284. The source was measured at `74af216b`. `git diff --stat 74af216b 6b693bda` over every Scope file and every re-record output of this guide is empty: `redo-code-review/SKILL.md`, `review-cycle/SKILL.md`, `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py`, `CLAUDE.md` and `tests/test_review_cycle_change_brief_contract.py`. Three commits between them changed product text, v105's inline repairs: `e516441c` (`extended-code-review/SKILL.md` +1), `fb2db5c0` (`references/review-areas.md`, byte-neutral) and `e6700298` (`references/convention-fit.md`, a conditional reference). At the planning base `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`.
- Every planning reading ran at the planning base in shared clones under `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/v105fu/`:
  - `rbase`, at the planning base, ran each reading's base value.
  - `rplan` held the source's stand-in sentences, committed as `ffba74f0`. The integration owner's two-pass re-record followed as `a7975160` and `2ee90990`.
  - The stand-in is planning evidence, not a deliverable. It is the source author's `scripts/apply_standin.py` (SHA-256 `e009a9bce45345aa3154a2a45c4095c9b09d33698202ebf92e33688e3edf5d71`). Its diff hashes to `9962439a0000b1316c3d4af31ffb10792762dd9f01c70be1fbc6989d5cde8916`, the source's `standin.diff`.
  - `pclone`, at the planning base, ran the staged gate and plan admission over this guide and its Goal doc, staged. It is left in place.
  - `rbase` and `rplan` are planning scratch, and nothing in this package reads them. The cards cite the stand-in as evidence a writer may read and need not.
- Two censuses ran in `rplan` at `2ee90990`, each in one process with an audit hook that records each `open` of a Scope file. A read made by a child process is not observed.
  - **Corpus sweeps.** All 101 declared `corpus-sweep` tests of the eleven `GATE_COMMANDS` reader modules ran under `LIFECYCLE_GATE_STAGED_PATHS` set to the two Scope files: 39 passed, 62 skipped, none failed. The same 32 opened `redo-code-review/SKILL.md` and `review-cycle/SKILL.md`.
  - **Whole-tree readers.** The candidates came from a static scan of every `tests/test*.py` for the two skills' names and the module constants and helpers that name them, transitively. To these were added the source's 38 reader classes and every `tests.test_skill_behaviour` class that calls `skill_files()`, `skill_texts()`, `invocation_files()` or `invocation_bytes()`. 926 tests ran in 248.2 s: 0 failed, 1 skipped. Each card's Definition of Done names the classes that opened its file.
- On the stand-in **before** the re-record (`ffba74f0`), seven of those tests fail and no other does. They are the six `tests.test_skill_behaviour.ContextCostTests` the source measured (E-08). The seventh is `tests.test_context_budget_rerecord.ContextBudgetRerecordTests.test_apply_on_unchanged_tree_writes_nothing`, which runs `apply` on the live tree and reads the IV-02 refusal (`AssertionError: 2 != 0`). The source's census did not include it. After the re-record all seven pass.
- The toolkit read `16.12.26` from `version.txt`, and that is the version recorded above.
- The whole-tree baseline is the 16.12.26 release gate, `Ran 6061 tests in 3232.2s across 125 modules (0 failed)`, run by `python3 tools/concurrent_test_run.py` at `5b235b6c308f50fcc6003b2d7fb776ffdac8e3bc`. `~/.local/state/plumbrule/gate-timings.jsonl` holds 125 module rows at that commit, 6,061 tests in all, each with return code 0. `python3 tools/round_evidence.py gate-reuse --root . --measured 5b235b6c… --head 6b693bda…` exits 1 with eleven changed gate inputs, among them `extended-code-review/SKILL.md`, `references/convention-fit.md`, `references/review-areas.md`, `CLAUDE.md` and `version.txt`. So no run is reused, and the round's own integrated whole-tree run is its measurement. No test changed after the baseline.

## Triage notes

Decisions this guide relies on, never restated here as decisions:
- `docs/audits/operator-decisions-20261125-1442-v105-questions.md#G-283`: `OP-01` is carded and released in 16.12.27. Scope: that sentence and its context re-record.
- `docs/audits/operator-decisions-20261125-1442-v105-questions.md#G-284`: `OP-02` is carded and released in 16.12.27. The `SKILL.md` target may be raised only if the sentence does not fit, never past the 50,000 B hard cap. It fits, so no raise is planned (`B-03`).
- `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`: economy and standard implementation under the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925` runs on Codex Luna at its strongest accepted effort, through the Claude Workflow delegated pipeline. `high` stays native Claude, and protected roles stay under the delegated capability floor.
- `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`: the coordinator releases 16.12.1 and later patch versions without asking again. `docs/audits/operator-decisions-20261104-1045-v54-joins-16124.md#G-175`: findings admitted together are planned in one guide and released as one version. v105 `CR-01` to `CR-03` (G-280 to G-282, all `landed`) ship in the same 16.12.27.
- `docs/plumbrule/repo-conventions.md` does not exist in this repository, whose toolkit history predates that inventory. No card creates a module.

Choices the sources left to the planner, taken here and not operator decisions:
- **`OP-01`'s sentence is Step 2 item 4.** The source allows Step 2, its preparation, or the `## Audit metadata` template, and the stand-in measured Step 2. The template stays byte-identical, so the report readers that cut it (`RoutingEvidenceContractTests`, `CycleCostAndProjectionTests`) read the same bytes.
  - The bound is `CR-01`'s 184 B, newline included.
  - The label is byte-exact `**Unreviewed range**`. Written `**Unreviewed range:**` it is not that substring, and `OP-01`'s reading prints `False`.
  - The sentence names this audit's own audited commit and the receiving head. It never names the previous audit's commit, which Step 1 and Step 4 keep out of every pre-freeze brief.
- **`OP-02`'s line follows `No terminator ends silently.`, the stand-in's place.** It carries the four things the requested outcome names:
  - the `**Commit:**` of the newest `code-review-report-vN.md` whose metadata names one;
  - `git diff --shortstat <that commit> HEAD`;
  - the `not an ancestor of HEAD` mark, when `git merge-base --is-ancestor <that commit> HEAD` exits 1;
  - `none` when no code review names a commit.

  The bound is 276 B, the room under the 48,000 B target at the planning base. The figure is the whole-tree shortstat `CR-01` records (C-02).
- **Tiers.** Both cards are `standard`. Neither is `high`: no card on these subjects recorded `failed` or `partial`, and neither is a contract rewrite across modules. Each meets `economy`'s file and Definition-of-Done conditions. But each card's subject is a skill instruction file that the census found over 40 reader classes open. IMPL-2's line must also miss two pins in its own section. Under X-10 `economy` and `standard` resolve the same Codex executor pair, so `economy` would only lower the integrator stage. When uncertain, `standard`. ⚠️ severity selects no tier.
- **One wave, two agents.** IMPL-1 and IMPL-2 own disjoint files and share none of the four relations, so each is its own component and its own agent. One agent would save a launcher and an integrator stage. But `impl-guide/SKILL.md` names a forcing relation for every shared agent, and none exists here.
- **The four wave relations, derived.**
  - Relation 1. IMPL-1's Definition of Done states figures over `redo-code-review/SKILL.md` and the `review` family. IMPL-2's states figures over `review-cycle/SKILL.md` and its `delivery` headroom. With the context-budget one-liner in list form, `redo-code-review/SKILL.md` reaches only `review` and `review-cycle/SKILL.md` only `delivery`. So neither card's file is on the other's measured path. IMPL-2 states no payload total and no "largest" line, which IMPL-1's bytes would enter.
  - Relation 2: no card creates an artifact.
  - Relation 3, derived by running the readers that write the values. With both stand-in sentences committed, `python3 tools/context_budget_rerecord.py check --root .` exits 1 naming only IMPL-1's figures: `review.measured_max_bytes: recorded 193298, live 193482` and `review: receipt does not equal live maximum`. With IMPL-2's line alone it prints `context budget: check OK; 0 files changed`. Under `impl-guide/SKILL.md` Step 4 the context-budget re-record is the integration writer's step, so it orders no card. `python3 tools/skill_payload_budget.py` records no figure of either file: `TARGET_EXEMPTIONS` is empty, and it exits 0 before and after.
  - Relation 4: no card removes a path.
- **No claim conflicts.** IMPL-1 claims one `redo-code-review` sentence and, after the re-record, the `review` figures. IMPL-2 claims one terminator line and `review-cycle` under the payload target. Neither change makes the other's observable false.
- **Close-round does not land this re-record without a hand step.** In 16.12.26, v104 `CR-02` made the `context` step stage what `context_budget_rerecord.py apply` writes, and the `commit` step land it. That runs only after plain `apply` exits 0, and IMPL-1 moves the `review` family maximum. On the stand-in, committed at `ffba74f0`, plain `apply` exits 2 and writes nothing: `measured_at_commit does not name the current HEAD; refusing to move measured_max_bytes while leaving that provenance line stale (IV-02) — advance it to the wave head first`. So the first final close stops at `close:context`, and the two-pass route follows (`## Execution plan`), as in the 16.12.26 round. The v104 staging serves a final wave that moves a figure but no maximum. That is not this one.
- **The context re-record route, measured.** On the stand-in, committed:
  - `apply --advance-provenance` prints `context budget: interim outputs written; provenance is not verified`. It changes `CLAUDE.md` (+1/−1, the `review` figure), `tests/fixtures/skill-behaviour/context-budget.json` (+6/−6) and `tests/test_skill_behaviour.py` (+3/−3, `FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY`'s `review` entry);
  - once those are committed, the same command prints `context budget: provenance verified; 1 files changed`, the fixture +2/−2;
  - once that is committed, it prints `context budget: provenance verified; 0 files changed`. `check` then prints `context budget: check OK; 0 files changed`, and plain `apply` prints `context budget: apply OK; 0 files changed`;
  - the `review` maximum reads 193,482 B, its `headroom_acknowledgement` leads "20,518 B (9.59%)", and the 214,000 B ceiling is unchanged. Its 1.10 floor at 193,482 B is 212,830.2 B, rounded up to 213,000 B, so the ceiling holds until the maximum passes 194,545 B.
- **Scope floor, derived.** Each Area cell's tracked paths are covered or named here:
  - `OP-01`'s Area names `redo-code-review/SKILL.md` (IMPL-1). It also names the `review` figures of `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`. Those three are left out with their reason. They are the integration owner's re-record outputs, which `round_evidence.context_rerecord_targets()` admits to the integration boundary. They are never a card's, because a delegated writer never commits and `--advance-provenance` reads committed bytes only.
  - `OP-02`'s Area names `review-cycle/SKILL.md` (IMPL-2).
  - The tracked `tests/*.py` modules that name either Scope file were read. None asserts bytes a card changes, except the re-record outputs. Measured on the stand-in, every reader test passes after the re-record, so no test module joins a card's Scope.
- **Gate reader.** No Scope names a module that `GATE_COMMANDS` runs as a whole `markdown-*` reader, so no card carries `**Gate reader:**`. `OP-02`'s reading imports `section` from `tests/test_review_cycle_change_brief_contract.py` (`markdown-review-cycle-reader`). That import is a citation, and no card changes the module.
- **Whole-tree readers, measured.** The 16.12.10 close failed on whole-tree reader classes its writer had not run (`docs/audits/operator-decisions-20261111-1300-161210-integration-repair.md#G-216`). So each card's Definition of Done names every class the census saw open its file, and every corpus sweep that opened it. A test that reaches a Scope file only through a child process is not observed, and the whole-tree gate runs it.
- **Self-application.**
  - **IMPL-2 does not change this cycle's own terminator text.** The coordinator runs the installed `review-cycle`, which resolves to the primary checkout until the release is activated. So this cycle's `floor met` report may print the new line by following it at the closing head. That is an observation, not a gate.
  - **IMPL-1 changes a skill this direct-change cycle never runs.** No closing re-audit is owed.

Source assumptions carried into the cards:
- A-01: a writer may word either sentence differently from the stand-in. Each reading keys on what its finding pins, so wording that keeps the pins reads the same.
- A-02: v105's three inline repairs moved no `review` or `delivery` figure. Re-measured: the one-liner prints `[(20702, 'review')]` for `redo-code-review/SKILL.md` and `[(75179, 'delivery')]` for `review-cycle/SKILL.md` at the planning base, the source's own figures.
- A-03: the NOP worktree keeps committing. Every consumer reading names the fixed commit `10dbb71a` and reads Git objects only.

## Open at planning

- The coordinator writes the parent cycle plan `docs/impl-guides/review-cycle-direct-change-20261125-1444.md` and this package's live ledger after this guide (`round_close.py ledger-init`). Neither exists at the planning base.
- The coordinator commits this package, and prepares its wave, only with no other wave, close-round or protected owner in flight. No commit lands between the wave's cut and its close, except the integration owner's two re-record commits inside it (`## Execution plan`).
- X-10 binds the invocation `claude-code:04987605-2793-42c9-8947-388e1b544925`, and this planning run's environment carries that session id (`CLAUDE_CODE_SESSION_ID`). A delegated `prepare` under any other session id refuses `EXECUTOR_INVOCATION_MISMATCH`. The coordinator then needs a fresh executor act from the operator, or runs the agents natively at their tier.
- This round's first `close-round 1 c30-rs-w1 --final` is expected to stop at `close:context` with the IV-02 refusal, before anything is written. That stop is planned, not a defect. The second run follows the two-pass re-record (`## Execution plan`).
- If an integrator stage commits nothing, `close-round` refuses at that agent's capture step. The integration owner then commits the workstream's bytes through `--commit-index` and records it as a deviation.
- `OP-02`'s consumer acceptance reads the Flutter NOP worktree `/Users/botmateusz/workspaces/szallas-apps-master/worktrees/nop-figma-parity-20261102` with read-only Git, at the fixed commit `10dbb71a0224eccdeffd00be20d60b525e8ed839`. Re-run at planning, it reproduces the source's E-11 exactly (IMPL-2). Nothing in this package writes to that repository, and no writer reads it.
- After IMPL-2, `review-cycle/SKILL.md` becomes the largest skill. The stand-in leaves it 42 B under the 48,000 B target, so the next sentence there needs a trim, or a raise the operator chooses, at most 50,000 B. `skill_payload_budget.py` already prints its exit-0 headroom warning ("under the 500 B floor") at the planning base, for `impl-guide`'s 111 B.
- At the baseline, the slowest modules of the whole-tree gate were:
  - `tests.test_delivery_flow_e2e_3` 757.9 s;
  - `tests.test_report_content_contract` 734.6 s;
  - `tests.test_terminal_owner` 636.3 s;
  - `tests.test_report_content_contract_2` 618.2 s.

  They run against the 1,800 s module bound. A timeout under load is no card's failure. The gate owner reruns the whole-tree gate on a quiet host and records the timeout beside the rerun.
- Disk is tight on this host: 11 GiB were free at planning. Every test and reading builds its repositories under a temporary directory it deletes.
- `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the one 16.12.27 release step. That step comes after every card is verified and `CLAUDE.md`'s readers run. The release's own history goes to `docs/current-state-history.md` and `CHANGELOG.md`, not `CLAUDE.md`.
- There is one closing outcome, for `docs/audits/operator-findings-20261125-1405-review-staleness.md` (`OP-01`, `OP-02`).
- Run no `evidence_retention.py prune --apply` or `sweep --apply` over `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116` until the closing outcome is committed. Its `v105fu/` directory is this guide's planning evidence.

Outside this guide's scope, and named so their absence is not read as completion:
- the other 56 refs `finding_guard.py open` lists at the planning base, and v105 `CR-01` to `CR-03`, which the coordinator repaired inline and closed `landed` (G-280 to G-282);
- `B-03`'s raise of the payload target or a context ceiling, which nothing owes;
- a toolkit reader that prints the line, such as a `round_close.py` field or a `review_evidence.py` command;
- a source-path filter on the shortstat;
- a gate that refuses a review of another head;
- `latest-changes-review` reports;
- `extended-code-review/SKILL.md`, which v105 `CR-01` already changed;
- the global `CLAUDE.md`, `MEMORY.md`, the skill listing, `AGENTS.md` and `README.md`.

A planning observation outside this package, reported to the coordinator and not carded:
- `card_source_finding_path_defects` in `tests/test_runtime_execution_contract.py`, the scope-floor reader, parses `SOURCE_REF_LINE` as `(?m)^\*\*Source:\*\*\s*(\S+)\s*$`. The capture keeps the backticks, so a backticked `**Source:**` ref resolves to no file and the reader returns no path. Of the `**Source:**` lines in the 71 guides added after its boundary commit, 483 are backticked and 57 plain. The same card with an unbackticked ref reads `OP-01`'s four Area paths.

So the round changes no file but the two Scope files and the integration owner's three re-record outputs: `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md`'s one `review` sentence. In particular it leaves these unchanged:
- `tools/context_budget_rerecord.py`, `tools/skill_payload_budget.py`, `tools/wave_driver.py`, `tools/round_close.py` and `tools/review_evidence.py`;
- `extended-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, every reference and every test module;
- `AGENTS.md`, `README.md`, `version.txt` and `CHANGELOG.md`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261125-1405-review-staleness.md#OP-01` | A `redo-code-review` run reads its Step 2 before it audits, and its report's metadata records the range. That run is `full`'s closing re-audit or a standalone delta review. IMPL-1, Agent 1 | `OP-01`'s reading; IMPL-1's Step 2 lead and fixture lead | Orchestrator integration owner, who also re-records the `review` figures |
| `docs/audits/operator-findings-20261125-1405-review-staleness.md#OP-02` | The session driving `review-cycle` reads `### The four terminators, each ending in a report` when it writes a terminator report. Following the line runs Git's `merge-base --is-ancestor` and `diff --shortstat` in the target repository. IMPL-2, Agent 2 | `OP-02`'s reading; IMPL-2's line lead; the read-only NOP acceptance | Orchestrator integration owner |

Both legs are instruction text read by a session. Their observables are the text itself, read by the source's commands and by the readers each card names. Following `OP-02`'s line is also a Git reading, and IMPL-2 records it at the NOP head and in this repository. One leg is not code: a later report written by a session following the installed skill, which the closing outcome may observe and which gates nothing.

## Cards

### IMPL-1: `redo-code-review` audits the receiving head, or records `git diff --shortstat` as **Unreviewed range**

**Source:** `docs/audits/operator-findings-20261125-1405-review-staleness.md#OP-01`
**Severity/Priority:** medium
**Workstream:** A — `redo-code-review`'s unreviewed range
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6061 tests in 3232.2s across 125 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5b235b6c308f50fcc6003b2d7fb776ffdac8e3bc`, the 16.12.26 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_skill_behaviour` 23.4 s (296 tests), `tests.test_skill_payload_budget` 0.9 s (31 tests), `tests.test_context_budget_rerecord` 84.2 s (28 tests), `tests.test_version_consistency` 1.2 s (32 tests), `tests.test_artifact_roots` 3.1 s (3 tests), `tests.test_falsifiable_card_contract` 18.2 s (217 tests), `tests.test_finding_guard` 298.9 s (180 tests), `tests.test_gate_reader_scope_contract` 10.2 s (25 tests), `tests.test_goal_loop_contract` 120.1 s (38 tests), `tests.test_lifecycle_gate_dispatch` 333.9 s (120 tests), `tests.test_lightweight_contract` 48.6 s (132 tests), `tests.test_report_content_contract_2` 618.2 s (130 tests), `tests.test_review_cycle_change_brief_contract` 2.2 s (44 tests), `tests.test_review_cycle_phase_contract` 16.3 s (274 tests), `tests.test_runtime_execution_contract` 105.2 s (342 tests), `tests.test_tests_review_contract` 1.9 s (83 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

v105 `CR-01` made `extended-code-review` audit the head of the branch that receives its report. A report committed onto another head records `git diff --shortstat <audited commit> <that head>` as **Unreviewed range** (`e516441c`, PREPARATION item 3). `redo-code-review` records only `**Commit:**` and `**Previous audit:**`, and names neither the rule nor the range (E-05). Yet `review-cycle`'s `full` route runs it as the closing re-audit, so a delta report committed onto another head still reads as a review of that head. The source's reading below reads the two pins absent at the planning base. The change is one Step 2 sentence of at most 184 B. `redo-code-review` is the `review` family's maximum, so the sentence owes one two-pass context re-record. That re-record is the integration owner's step, and no ceiling moves (`## Triage notes`).

#### Reading at guide time

`docs/audits/operator-findings-20261125-1405-review-staleness.md#OP-01` — Read how: `python3 -c "t=open('redo-code-review/SKILL.md',encoding='utf-8').read();print('**Unreviewed range**' in t and 'git diff --shortstat' in t)"` — from the toolkit root; proxy: the two substrings anywhere in the file; negative control: the same command over `latest-changes-review/SKILL.md` → `False`; positive control: the stand-in sentence as Step 2 item 4 of `redo-code-review/SKILL.md` in a scratch clone → `True`

Value at emission: `False` at `74af216b` (E-10); after this finding: `True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. These two leads carry the rest of the card, and the final close runs each:

`redo-code-review/SKILL.md` — From the repository root run `python3 -c "L=open('redo-code-review/SKILL.md',encoding='utf-8').read().split(chr(10));s=L.index('### Step 2: Read project context');e=L.index('### Step 3: Load the review areas checklist');print(len(open('redo-code-review/SKILL.md','rb').read()),[(i-s,len(L[i].encode())+1) for i in range(s,e) if '**Unreviewed range**' in L[i] and 'git diff --shortstat' in L[i]])"`. It prints the file's size, then each Step 2 line that carries both of the finding's pins, as its offset from the heading and its bytes with the newline. proxy: the two substrings on one line between the Step 2 and Step 3 headings; negative control: the same command with `### Step 4: Perform a full audit` and `### Step 4b: Freeze fresh findings before prior-audit access` as the two headings → `19848 []` on the stand-in.

`tests/fixtures/skill-behaviour/context-budget.json` — From the repository root run `python3 -c "import json,sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes;print(json.load(open('tests/fixtures/skill-behaviour/context-budget.json',encoding='utf-8'))['families']['review']['measured_max_bytes'],invocation_bytes('redo-code-review'))"`. It prints the recorded `review` maximum and `redo-code-review`'s live invocation, which the integration owner's re-record makes equal. This is an exact structural reading of the fixture's field and of the family's own measurement function.

Re-run at the planning base `6b693bda`:
- the cell's command prints `False`, exit 0, and its negative control prints `False`;
- the Step 2 lead prints `19664 []`;
- the fixture lead prints `193298 193298`.

With the planned bytes (the stand-in, then the two-pass re-record):
- the cell's command prints `True`, and its negative control `False`;
- the Step 2 lead prints `19848 [(5, 184)]`, and its negative control `19848 []`;
- the fixture lead prints `193298 193482` on the sentence alone (`ffba74f0`) and `193482 193482` after the re-record (`2ee90990`);
- the context-budget one-liner of `CLAUDE.md`, in its list form, prints `[(20518, 'review')]` for `redo-code-review/SKILL.md`, where the planning base prints `[(20702, 'review')]`.

#### What to do

1. In `redo-code-review/SKILL.md` `### Step 2: Read project context`, after item 3, add item 4. It is one sentence carrying `CR-01`'s two halves: audit the head of the branch that receives this report, and committed onto another head, the report records `git diff --shortstat <audited commit> <that head>` as **Unreviewed range**.
   - Write the bold label byte-exact as `**Unreviewed range**`, with the colon, if any, outside the bold.
   - The audited commit is this audit's own. The sentence names no previous audit and no prior-audit commit.
   - Add at most 184 B to the file, newline included. The stand-in line is 184 B: ``4. Audit the head of the branch that receives this report; committed onto another head, the report records `git diff --shortstat <audited commit> <that head>` as **Unreviewed range**.``
2. Keep every other byte of the file. That includes Step 1's prior-audit fence, Step 4's rule that omits "every prior-audit byte, ID, finding, statistic, and audited commit" from route construction, Step 4b's freeze, every bold span and the ten-status taxonomy. It also includes the `## Audit metadata` template with its `**Commit:**` and `**Previous audit:**` rows.
3. This card's bytes owe one context re-record. It writes `review.measured_max_bytes`, its `flow_speed_remeasurement` receipt and `headroom_acknowledgement` in the fixture, `FLOW_SPEED_CONTEXT_REMEASUREMENT_HISTORY`'s `review` entry in the test module, and `CLAUDE.md`'s `review` figure. The writer does not run it. Under `impl-guide/SKILL.md` Step 4 the context-budget re-record is the integration writer's step, and a delegated writer never commits. So `--advance-provenance` could not read the card's bytes from a commit in the writer's worktree. The integration owner runs it by the two-pass route (`## Execution plan`).
4. Leave these as they are: `extended-code-review/SKILL.md`, `latest-changes-review/SKILL.md`, `tools/review_evidence.py`, every reference, every test module, every fixture and `CLAUDE.md`.

Reuse: `CR-01`'s landed sentence and the list it joins:
- `grep -n 'Unreviewed range' extended-code-review/SKILL.md` → hit, line 42;
- `grep -n '^### Step 2: Read project context$\|^3\. When code exists' redo-code-review/SKILL.md` → hit, lines 59 and 63.

The stand-in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/v105fu/scripts/apply_standin.py` (SHA-256 `e009a9bce45345aa3154a2a45c4095c9b09d33698202ebf92e33688e3edf5d71`) writes this line after item 3. Its `review-cycle` half is IMPL-2's. It is evidence; a writer that cannot read it follows the steps.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. Seven readers stay red on this card's bytes until the integration owner's re-record:
- the six `tests.test_skill_behaviour.ContextCostTests` tests the source measured;
- `tests.test_context_budget_rerecord.ContextBudgetRerecordTests.test_apply_on_unchanged_tree_writes_nothing`.

Run neither, and list neither as a pending integration check. The final gate runs them after the re-record. Never run `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract_2`, `tests.test_finding_guard`, `tests.test_lifecycle_gate_dispatch`, `tests.test_goal_loop_contract` or `tests.test_context_budget_rerecord` whole. Run the named classes and tests.

#### Scope
- Files: `redo-code-review/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-01`'s reading prints `True` at the round's result commit, where the planning base prints `False`. Its negative control over `latest-changes-review/SKILL.md` prints `False`.
- [ ] The Step 2 lead prints `<b> [(<k>, <n>)]`: exactly one Step 2 line carries both pins, its bytes `n` are at most 184, and the file's size `b` is at most 19,848 B. The planning base prints `19664 []`, the stand-in `19848 [(5, 184)]`. `git diff --numstat 6b693bdafcead9e0a27fb459d75422e8afc02d08 -- redo-code-review/SKILL.md` reads `1` added line and `0` deleted.
- [ ] The line says both halves: the receiving head is audited, and a report committed onto another head records the shortstat as **Unreviewed range**. It names no previous audit. `tests.test_skill_behaviour.RedoFreshFirstTests` (4 tests) passes, and `tests.test_report_content_contract_2.RoutingEvidenceContractTests` (4 tests) passes over the unchanged `## Audit metadata` template.
- [ ] The context-budget one-liner, in its list form, prints `[(<h>, 'review')]` for `redo-code-review/SKILL.md` with `h` at least 20,518. The planning base prints `[(20702, 'review')]`.
- [ ] After the integration owner's two re-record commits:
  - `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`;
  - the fixture lead prints `<m> <m>` with 193,298 < `m` ≤ 193,482;
  - `python3 -c "import json;print(json.load(open('tests/fixtures/skill-behaviour/context-budget.json'))['families']['review']['ceiling_bytes'])"` still prints `214000`;
  - `CLAUDE.md`'s V3 cut-over bullet names `m` for `review`.

  In the integrated run, `tests.test_skill_behaviour.ContextCostTests` (46 tests), `tests.test_version_consistency.VersionConsistencyTests.test_the_context_ledger_agrees_with_the_budget_fixture` and `tests.test_context_budget_rerecord.ContextBudgetRerecordTests.test_apply_on_unchanged_tree_writes_nothing` pass. Before the re-record exactly the seven readers named in `#### What to do` fail, measured at `ffba74f0`.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with `redo-code-review` at most 19,848 B.
- [ ] The whole-tree readers measured to open `redo-code-review/SKILL.md` pass at the round's result commit:
  - `tests.test_artifact_roots` and `tests.test_skill_payload_budget`, each whole;
  - `tests.test_skill_behaviour`'s `AgentBriefBoundaryTests`, `AgentRecoveryBriefTests`, `AreaClusterTests`, `ContextCostTests`, `DefaultOptimizationAdmissionTests`, `DetachedLaunchBoundaryTests`, `ExpectedEffectWiringTests`, `HandoffInstructionHomeTests`, `HandoverIntentPrecedenceTests`, `OperatorFindingsEffectsObligationTests`, `ReMeasurementBranchTests`, `ReadOnlyAgentClassTests`, `RedoFreshFirstTests`, `ReferenceClassificationPinTests`, `RequiredEvidenceTests`, `ReviewClusterCoverageTests`, `RoutingTests`, `RuntimeActionConsumerTests`, `RuntimeExecutionBriefTests`, `SeverityMappingAccuracyTests`, `SharedRuleWiringTests`, `TerminalBlockOperatorRoutingTests` and `UntrustedContentWiringTests`;
  - `tests.test_context_budget_rerecord.ContextBudgetRerecordTests`'s `test_apply_on_unchanged_tree_writes_nothing`, `test_ceiling_breach_refuses_without_writing`, `test_existing_acknowledgement_is_not_silently_rewritten` and `test_check_names_each_stale_field_and_never_writes`;
  - `tests.test_runtime_execution_contract`'s `RuntimeExecutionContractTests`, `TaskClassRoutingPolicyTests`, `ExecutionPlanTierTests` and `ManagedProbeWorkspaceContractTests`;
  - `tests.test_lightweight_contract`'s `LightweightContractTests`, `DocumentedReportTemplateTests`, `HandoffTemplateContractTests`, `ObservableProhibitionContractTests` and `RepeatableArtifactTests`;
  - `tests.test_report_content_contract_2`'s `RoutingEvidenceContractTests` and `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests` and `tests.test_review_cycle_phase_contract.CycleAContinuationDocumentationTests`;
  - `tests.test_goal_loop_contract`'s `GoalConditionLengthContractTests` and `IndependentMeasurementRoutingTests`;
  - `tests.test_falsifiable_card_contract`'s `CoverageFloorLimitTests` and `TestCommandOutputReadingTests`;
  - `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests`, `tests.test_gate_reader_scope_contract.ContractTextTests` and `tests.test_finding_guard.FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`;
  - `tests.test_tests_review_contract`'s `TestsReviewFlakeLensTests` and `TestsReviewLaneLensTests`.
- [ ] The corpus sweeps whose live subject holds `redo-code-review/SKILL.md` pass at the round's result commit:
  - `tests.test_finding_guard.FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`;
  - `tests.test_falsifiable_card_contract`: `CoverageFloorLimitTests` (3 tests) and `TestCommandOutputReadingTests` (3 tests);
  - `tests.test_goal_loop_contract.GoalConditionLengthContractTests.test_the_char_bound_has_exactly_one_home`;
  - `tests.test_lightweight_contract`:
    - `LightweightContractTests`'s `test_active_skills_do_not_reference_removed_runtime`, `test_all_literal_markdown_references_exist`, `test_every_reference_is_cited_by_an_active_instruction`, `test_every_skill_has_frontmatter_and_shared_reference_link` and `test_no_skill_commits_through_a_plain_git_commit`;
    - `DocumentedReportTemplateTests`'s `test_dropping_one_expected_effect_row_reddens_every_template`, `test_every_documented_report_template_carries_its_own_handoff`, `test_every_documented_report_template_passes_the_lossless_check`, `test_every_findings_and_effects_table_has_a_separator_row`, `test_every_materialized_report_template_is_an_active_artifact`, `test_every_template_pairs_each_finding_row_with_an_expected_effect` and `test_only_the_guide_template_defines_cards_in_a_report`;
    - `ObservableProhibitionContractTests.test_every_expected_effects_author_reaches_all_four_prohibitions`;
    - `HandoffTemplateContractTests.test_every_documented_handoff_template_carries_all_five_fields`;
    - `RepeatableArtifactTests`'s `test_no_active_instruction_mints_a_name_from_its_predecessor` and `test_no_active_instruction_names_a_fixed_output_path`;
  - `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`;
  - `tests.test_runtime_execution_contract`: `RuntimeExecutionContractTests.test_every_admission_mandating_skill_requires_a_launched_sub_agent`, `ExecutionPlanTierTests`'s `test_the_effort_rule_has_exactly_one_home` and `test_the_uplift_rule_has_exactly_one_home`, and `ManagedProbeWorkspaceContractTests`'s `test_active_instructions_expose_no_lower_level_probe_route`, `test_every_documented_managed_route_uses_the_fixed_grammar` and `test_no_active_instruction_contains_an_executable_clone_route`;
  - `tests.test_gate_reader_scope_contract.ContractTextTests.test_the_rule_has_exactly_one_home`.
- [ ] The card changes no file outside its one Scope file. `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md` change only by the integration owner's re-record, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A label written `**Unreviewed range:**`, with the colon inside the bold, is not the substring `**Unreviewed range**`, so `OP-01`'s reading prints `False` on it. Step 1 fixes the label byte-exact, as `CR-01` wrote it.
- The line in Step 2 names this audit's own commit and the receiving head, and moves no prior-audit content before the freeze. `RedoFreshFirstTests` passes on the stand-in, whose line sits in Step 2.
- The seven context readers fail on the card's bytes before the re-record and pass after it. Both states were measured, at `ffba74f0` and `2ee90990`.
- A growth over 184 B breaks this card's own bound. The `review` ceiling would still clear its 1.10 floor up to a maximum of 194,545 B. Past that a raise is owed, which `--advance-provenance` cannot ratify, so the re-record would refuse.
- Not testable here, and why: whether a later `redo-code-review` report committed onto another head records the range. That reader is a model following the installed skill after the release, and this direct-change cycle runs no re-audit.

#### Test scenarios
- **Unit:** `OP-01`'s reading prints `True` on the result commit and `False` over `latest-changes-review/SKILL.md`. The Step 2 lead prints exactly one `(offset, bytes)` pair, with bytes at most 184.
- **Integration:** before the re-record, `ContextCostTests.test_the_recorded_family_maximum_matches_a_live_remeasure` fails on `review` (`193482 != 193298`). After the two commits the class passes, `check` reads clean and the fixture lead prints two equal figures.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: Every `review-cycle` terminator report prints the last code review's audited commit and `git diff --shortstat` since it

**Source:** `docs/audits/operator-findings-20261125-1405-review-staleness.md#OP-02`
**Severity/Priority:** medium
**Workstream:** B — the terminator's code-review staleness line
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 6061 tests in 3232.2s across 125 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `5b235b6c308f50fcc6003b2d7fb776ffdac8e3bc`, the 16.12.26 release gate. Later commits are gate inputs, so the round's own integrated whole-tree run, at its result commit, is its measurement. modules: `tests.test_review_cycle_change_brief_contract` 2.2 s (44 tests), `tests.test_skill_behaviour` 23.4 s (296 tests), `tests.test_skill_payload_budget` 0.9 s (31 tests), `tests.test_continuous_mode_contract` 2.4 s (62 tests), `tests.test_full_measurements_contract` 1.9 s (17 tests), `tests.test_guide_me_contract` 0.7 s (13 tests), `tests.test_prototype_delivery_handoff_contract` 0.8 s (16 tests), `tests.test_round_close` 351.6 s (179 tests), `tests.test_artifact_roots` 3.1 s (3 tests), `tests.test_context_budget_rerecord` 84.2 s (28 tests), `tests.test_falsifiable_card_contract` 18.2 s (217 tests), `tests.test_finding_guard` 298.9 s (180 tests), `tests.test_gate_reader_scope_contract` 10.2 s (25 tests), `tests.test_goal_loop_contract` 120.1 s (38 tests), `tests.test_lifecycle_gate_dispatch` 333.9 s (120 tests), `tests.test_lightweight_contract` 48.6 s (132 tests), `tests.test_report_content_contract_2` 618.2 s (130 tests), `tests.test_review_cycle_phase_contract` 16.3 s (274 tests), `tests.test_runtime_execution_contract` 105.2 s (342 tests), `tests.test_tests_review_contract` 1.9 s (83 tests), read from `~/.local/state/plumbrule/gate-timings.jsonl`; the seconds figures are retained only to size the run.

#### Context

A terminator report says what the terminator table says, and nothing about the code review whose findings the cycle works from (E-06). On the Flutter NOP line, the newest code review audited `e270fa67`, 1,560 commits behind the head, and no artifact said the range was unreviewed (E-03, E-11). No toolkit reader reads a code review's audited commit (E-15), so Git's own two commands are the readers. The source's reading below reads the three pins absent from the section at the planning base. The change is one line beside the table, at most 276 B, the room under the 48,000 B payload target. `review-cycle` is not the `delivery` maximum, so no context figure moves (`## Triage notes`). The section's two readers pin one `/session-wrap-up` question line and one clause naming "terminal state", and the line carries neither (E-13).

#### Reading at guide time

`docs/audits/operator-findings-20261125-1405-review-staleness.md#OP-02` — Read how: `python3 -B -c "import sys;sys.path.insert(0,'.');from tests.test_review_cycle_change_brief_contract import section;s=section(open('review-cycle/SKILL.md',encoding='utf-8').read(),'### The four terminators, each ending in a report');print('code-review-report-v' in s and 'git diff --shortstat' in s and 'not an ancestor of HEAD' in s)"` — from the toolkit root; proxy: the three substrings inside the section; negative control: the same command with the heading `### 6. Why zero is not the default terminator` → `False`; positive control: the stand-in sentence after "No terminator ends silently." in a scratch clone → `True`

Value at emission: `False` at `74af216b` (E-10); after this finding: `True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label, so `close-round --final` runs the cell's command. This lead carries the rest of the card, and the final close runs it:

`review-cycle/SKILL.md` — From the repository root run `python3 -B -c "import sys;sys.path.insert(0,'.');from tests.test_review_cycle_change_brief_contract import section;s=section(open('review-cycle/SKILL.md',encoding='utf-8').read(),'### The four terminators, each ending in a report');K=('**Commit:**','code-review-report-v','git diff --shortstat','git merge-base --is-ancestor','not an ancestor of HEAD','none');print(len(open('review-cycle/SKILL.md','rb').read()),[(len(l.encode())+1,[k for k in K if k not in l]) for l in s.split(chr(10)) if 'code-review-report-v' in l])"`. It prints the file's size, then each line of the section that names a code-review report, as its bytes with the newline and the requested tokens it lacks. proxy: the six tokens on one line of the section the pinning readers cut; negative control: the same command with the heading `### 6. Why zero is not the default terminator` → `47958 []` on the stand-in.

Re-run at the planning base `6b693bda`:
- the cell's command prints `False`, exit 0, and its negative control prints `False`;
- the line lead prints `47724 []`.

With the planned bytes (the stand-in's line):
- the cell's command prints `True`, and its negative control `False`;
- the line lead prints `47958 [(234, [])]`, and its negative control `47958 []`;
- `python3 tools/skill_payload_budget.py` exits 0 with `review-cycle` at 47,958 B, 42 B under the 48,000 B target;
- with the line alone, `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`, and the context-budget one-liner prints `[(74945, 'delivery')]` for `review-cycle/SKILL.md`, where the planning base prints `[(75179, 'delivery')]`.

Following the line read-only, at planning:
- At the NOP worktree, at `10dbb71a0224eccdeffd00be20d60b525e8ed839`, the only code-review report is `docs/audits/code-review-report-v3.md`. Its `**Commit:**` names `e270fa676c4f46f328c15c7f0a23ed33983ebfa2`. `git merge-base --is-ancestor` of the two exits 0, `git rev-list --count` of the range reads `1560`, and `git diff --shortstat e270fa67… 10dbb71a…` prints ` 2256 files changed, 429734 insertions(+), 39884 deletions(-)`. These equal the source's E-11.
- In this repository, the highest code-review report is `docs/audits/code-review-report-v15.md`. Its `**Commit:**` names `ed71c4889efa30f67ab4917beeef8599c4b9c848`, and `git merge-base --is-ancestor ed71c488… HEAD` exits 0. At the planning base, 2,611 commits later, `git diff --shortstat ed71c488… 6b693bda…` prints ` 2179 files changed, 569877 insertions(+), 78931 deletions(-)`. The unmerged `234739c00bbfa3e6581cf5f5ba4a0c02d66dbafb` exits 1.

#### What to do

1. In `review-cycle/SKILL.md` `### The four terminators, each ending in a report`, right after the line `No terminator ends silently.` and before the `/session-wrap-up` question line, add one line. It says every terminator report also prints, for the target repository:
   - the `**Commit:**` of the newest `code-review-report-vN.md`, across both declared audit roots, whose metadata names one;
   - `git diff --shortstat <that commit> HEAD`;
   - the mark `not an ancestor of HEAD` when `git merge-base --is-ancestor <that commit> HEAD` exits 1;
   - `none` when no code review names a commit.

   Add at most 276 B to the file, newline included. The stand-in line is 234 B: ``Each terminator report also prints the `**Commit:**` of the last `code-review-report-vN.md` naming one, then `git diff --shortstat <it> HEAD` (`not an ancestor of HEAD` if `git merge-base --is-ancestor <it> HEAD` exits 1), or `none`.``
2. Keep the section's two pins and its table:
   - The new line carries neither `/session-wrap-up` nor the words `terminal state`, and it does not begin with `|`.
   - The table, `No terminator ends silently.`, the wrap-up question line (at most 150 B) and the clause naming the `BLOCKED` terminal states stay byte-identical.
3. The figure is the whole-tree shortstat that `CR-01` records, with no pathspec (C-02). A terminator report and the code review it reads then state the same number.
4. Leave these as they are: every other line of `review-cycle/SKILL.md`, `tools/skill_payload_budget.py` with its `TARGET_BYTES` and `TARGET_EXEMPTIONS`, `tools/round_close.py`, `tools/review_evidence.py`, `CLAUDE.md`, `AGENTS.md`, `README.md`, every reference and every test module. No toolkit reader and no `round_close.py` field is added (the source's Execution preview).

Reuse: Git's `merge-base --is-ancestor` and `diff --shortstat` are the readers; no toolkit reader reads a code review's audited commit (E-15). The anchor and the two pins:
- `grep -n '^No terminator ends silently\.$\|^End each terminator report with' review-cycle/SKILL.md` → hit, lines 318 and 319;
- `grep -n 'def test_each_terminator_report_ends_with_one_wrap_up_question\|def test_every_blocked_terminator_is_named_as_one_beside_the_table' tests/test_review_cycle_change_brief_contract.py tests/test_skill_behaviour.py` → hit, lines 603 and 10936.

The stand-in `apply_standin.py` (above, IMPL-1) writes this line after `No terminator ends silently.`, which E-08 and E-10 measured. It is evidence; a writer that cannot read it follows the steps.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure. The read-only NOP acceptance belongs to the verifier and the closing outcome, and a writer does not read the consumer repository. Never run `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract_2`, `tests.test_round_close`, `tests.test_review_cycle_phase_contract`, `tests.test_finding_guard`, `tests.test_lifecycle_gate_dispatch`, `tests.test_goal_loop_contract` or `tests.test_context_budget_rerecord` whole. Run the named classes and tests.

#### Scope
- Files: `review-cycle/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] `OP-02`'s reading prints `True` at the round's result commit, where the planning base prints `False`. Its negative control, the same command over `### 6. Why zero is not the default terminator`, prints `False`.
- [ ] The line lead prints `<b> [(<n>, [])]`: exactly one line of the section names a code-review report, and it lacks none of the six tokens. Its bytes `n` are at most 276, and the file's size `b` is at most 48,000 B. The planning base prints `47724 []`, the stand-in `47958 [(234, [])]`. `git diff --numstat 6b693bdafcead9e0a27fb459d75422e8afc02d08 -- review-cycle/SKILL.md` reads `1` added line and `0` deleted.
- [ ] The section's two pins pass: `tests.test_review_cycle_change_brief_contract.ReviewCycleChangeBriefContractTests.test_each_terminator_report_ends_with_one_wrap_up_question` and `tests.test_skill_behaviour.TerminalBlockOperatorRoutingTests.test_every_blocked_terminator_is_named_as_one_beside_the_table`.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 with `review-cycle` at most 48,000 B. `TARGET_BYTES` still reads 48,000 and `TARGET_EXEMPTIONS` is still empty.
- [ ] No context figure moves. `python3 tools/context_budget_rerecord.py check --root .` names no figure of this card's, and the context-budget one-liner prints `[(<h>, 'delivery')]` for `review-cycle/SKILL.md` with `h` at least 74,903. The planning base prints `[(75179, 'delivery')]`, the stand-in `[(74945, 'delivery')]`.
- [ ] Followed literally with read-only Git, the line prints what the source's acceptance names:
  - at the NOP worktree at `10dbb71a0224eccdeffd00be20d60b525e8ed839`: `docs/audits/code-review-report-v3.md`'s `e270fa676c4f46f328c15c7f0a23ed33983ebfa2`, no mark (`git merge-base --is-ancestor` exits 0), and ` 2256 files changed, 429734 insertions(+), 39884 deletions(-)`;
  - in this repository: `docs/audits/code-review-report-v15.md`'s `ed71c4889efa30f67ab4917beeef8599c4b9c848`, no mark, and `git diff --shortstat ed71c4889efa30f67ab4917beeef8599c4b9c848 HEAD`'s line at the head read;
  - for the unmerged `234739c00bbfa3e6581cf5f5ba4a0c02d66dbafb`, `git merge-base --is-ancestor` exits 1, the case that takes the mark.

  The verifier records each command and its output.
- [ ] The whole-tree readers measured to open `review-cycle/SKILL.md` pass at the round's result commit:
  - `tests.test_artifact_roots`, `tests.test_guide_me_contract` and `tests.test_skill_payload_budget`, each whole;
  - `tests.test_review_cycle_change_brief_contract`'s `ReviewCycleChangeBriefContractTests`, `HandoverExclusionContractTests`, `ReviewCycleRoutingConsumptionTests`, `ReviewCycleSchedulingContractTests` and `SourceAuthoringJudgmentRoutingTests`;
  - `tests.test_skill_behaviour`'s `AgentBriefBoundaryTests`, `AgentRecoveryBriefTests`, `ContextCostTests`, `DetachedLaunchBoundaryTests`, `ExpectedEffectWiringTests`, `HandoffInstructionHomeTests`, `HandoverIntentPrecedenceTests`, `OperatorFindingsEffectsObligationTests`, `PhaseOrderingInstructionsTests`, `ReMeasurementBranchTests`, `ReMeasurementScopeGuardTests`, `ReadOnlyAgentClassTests`, `ReferenceClassificationPinTests`, `ReviewClusterCoverageTests`, `ReviewCycleSeverityMappingCitationTests`, `RoutingTests`, `RuntimeActionConsumerTests`, `RuntimeExecutionBriefTests`, `SeverityMappingAccuracyTests`, `SharedRuleWiringTests`, `TerminalBlockOperatorRoutingTests`, `UntrustedContentWiringTests` and `WholeBlockReuseBehaviourTests`;
  - `tests.test_continuous_mode_contract`'s `OperatorGateCompositionTests`, `ProgressStatusDisplayTests`, `SkillPointerTests` and `StepOwnershipTests`;
  - `tests.test_full_measurements_contract`'s `AcceptanceSweepOwnershipTests`, `ExplicitLaunchSelectorTests` and `RoundBoundAmendmentTests`;
  - `tests.test_goal_loop_contract`'s `GoalConditionLengthContractTests`, `IndependentMeasurementRoutingTests` and `MechanicalTerminalAttestationTests`;
  - `tests.test_report_content_contract_2`'s `IterationLedgerContractTests`, `ReviewCycleTerminationContractTests` and `SubjectRecurrenceContractTests`;
  - `tests.test_review_cycle_phase_contract`'s `ContractShapeTests` and `CycleAContinuationDocumentationTests`;
  - `tests.test_round_close.LedgerInitInstructionTests` and `tests.test_round_close.LedgerInitTests.test_a_fresh_package_reaches_its_first_admitted_writer`;
  - `tests.test_runtime_execution_contract`'s `RuntimeExecutionContractTests`, `ExecutionPlanTierTests`, `JudgmentRoutingContractTests` and `ManagedProbeWorkspaceContractTests`;
  - `tests.test_lightweight_contract`'s `LightweightContractTests`, `DocumentedReportTemplateTests`, `HandoffTemplateContractTests`, `ObservableProhibitionContractTests`, `RepeatableArtifactTests` and `TriageVerdictDecayContractTests`;
  - `tests.test_falsifiable_card_contract`'s `CoverageFloorLimitTests`, `RoutingPolicyProbeContractTests` and `TestCommandOutputReadingTests`;
  - `tests.test_prototype_delivery_handoff_contract.ActiveMergeProjectionContractTests`, `tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests` and `tests.test_gate_reader_scope_contract.ContractTextTests`;
  - `tests.test_context_budget_rerecord.ContextBudgetRerecordTests`'s four tests IMPL-1 names, after the re-record;
  - `tests.test_finding_guard.FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`;
  - `tests.test_tests_review_contract`'s `TestsReviewFlakeLensTests` and `TestsReviewLaneLensTests`.
- [ ] The corpus sweeps whose live subject holds `review-cycle/SKILL.md` pass at the round's result commit: the same 32 that IMPL-1 names, which opened `review-cycle/SKILL.md` in the same census.
- [ ] The card changes no file outside its one Scope file, and no committed lifecycle artifact is edited.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- The line carries neither `/session-wrap-up` nor "terminal state", and does not begin with `|`. So the section keeps exactly one wrap-up question line and one "terminal state" clause, and the table parser reads the same rows. Both pins pass on the stand-in.
- A code review whose audited commit is an ancestor of HEAD takes no mark. The NOP's `e270fa67` at `10dbb71a` exits 0, 1,560 commits behind. An unmerged commit exits 1 and takes `not an ancestor of HEAD`: `234739c0` in this repository.
- A target with no `code-review-report-vN.md` naming a `**Commit:**` gets `none`, never an empty line.
- The shortstat is the whole-tree figure `CR-01` records (C-02), so the report states the number the code review's own **Unreviewed range** would.
- A line over 276 B takes `review-cycle/SKILL.md` past 48,000 B, and `skill_payload_budget.py` exits 1. No target raise is planned (`B-03`); step 1's bound prevents it.
- Not testable here, and why: a terminator report written by a session following the installed skill after the release. The first such report is the observation, and the closing outcome may read it.

#### Test scenarios
- **Unit:** `OP-02`'s reading prints `True` on the result commit and `False` in `### 6. Why zero is not the default terminator`. The line lead prints one line that lacks no token.
- **Integration:** the two terminator-section readers pass with the line. `skill_payload_budget.py` exits 0 with `review-cycle` at most 48,000 B. Followed read-only at the NOP head, the line yields E-11's commit and shortstat with no mark.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round; a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range.

Wave 1 is the only wave, and its two agents are delegated. They run through the Claude Workflow delegated pipeline on Codex Luna, the newest release the live catalogue offers, at its strongest accepted effort, under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`. Both are `standard`, and each agent's integrator and fix stages run at that tier. No card needs an operator answer before the wave is prepared. No commit lands between the wave's cut and its close, except the integration owner's two re-record commits inside the close.

### Guide execution wave 1 (parallel)
- Relation forced by: file ownership — IMPL-1 owns `redo-code-review/SKILL.md` and IMPL-2 owns `review-cycle/SKILL.md`; the two are disjoint and share none of the four relations, so each is its own agent and both run in wave 1
- **Agent 1 — Workstream A: `redo-code-review`'s unreviewed range** — IMPL-1 — files: `redo-code-review/SKILL.md` — complexity: S — reasoning: standard
- **Agent 2 — Workstream B: the terminator's code-review staleness line** — IMPL-2 — files: `review-cycle/SKILL.md` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 2 | S | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands are each card's own readings plus the tests that read its file. Run a test class or method by name. Never run the whole suite, and never run a module of several hundred seconds whole. Concretely:
- Agent 1, IMPL-1:
  - the cell's command with its negative control;
  - the Step 2 lead with its negative control;
  - the fixture lead, which prints `193298 <live>` in the worktree until the integration owner's re-record, by design;
  - the context-budget one-liner for `redo-code-review/SKILL.md`, and `wc -c redo-code-review/SKILL.md`;
  - `tests.test_skill_behaviour.RedoFreshFirstTests`, `tests.test_report_content_contract_2.RoutingEvidenceContractTests` and `tests.test_skill_payload_budget`;
  - then the Definition of Done's readers and corpus sweeps by class or test name, without the seven readers that stay red until the re-record.
- Agent 2, IMPL-2:
  - the cell's command with its negative control, and the line lead with its negative control;
  - the section's two pins, `tests.test_skill_payload_budget`, `python3 tools/skill_payload_budget.py`, `python3 tools/context_budget_rerecord.py check --root .`, and the context-budget one-liner for `review-cycle/SKILL.md`;
  - in this repository only, the line's Git readings: `ed71c488…` from `docs/audits/code-review-report-v15.md`, its `merge-base --is-ancestor` exit and its shortstat, and `234739c0…`'s exit 1;
  - then the Definition of Done's readers and corpus sweeps by class or test name. `tests.test_round_close.LedgerInitTests` runs only by its one named test.
- Not in a worker:
  - the whole suite;
  - `tests.test_skill_behaviour`, `tests.test_runtime_execution_contract`, `tests.test_lightweight_contract`, `tests.test_version_consistency` and `tests.test_project_context_contract`, each whole;
  - `tests.test_wave_driver*`, `tests.test_report_content_contract*`, `tests.test_round_evidence*`, `tests.test_round_close*`, `tests.test_review_cycle_phase_contract*` and `tests.test_delivery_flow_e2e*`, each whole;
  - the NOP consumer repository.

  The whole-tree gate runs them.

Run every reading once, serially, from a clean `git clone --shared` of the result under this project's work root, never in the primary checkout. Run them under the published gate's interpreter (`PYTHONPATH=/Users/botmateusz/.claude/skills-runtime/lib/python3.14/site-packages`, `VIRTUAL_ENV` unset), with `/usr/local/opt/node@22/bin` and `/usr/local/bin` on `PATH`. If a sandbox cannot run one, it is a pending check, and the final close runs it. Disk is tight on this host: every test and reading builds its repositories under a temporary directory it deletes.

Runs and integration:
- Records root. This package keeps its runs under the coordinator's evidence root `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116`.
  - Every `prepare` and `close` passes `--records-root /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/records.noindex`.
  - Every delegated `prepare` passes `--executor-choice docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10 --cycle-invocation claude-code:04987605-2793-42c9-8947-388e1b544925 --orchestrator-runtime claude-code`. `## Open at planning` names the refusal under another session.
  - Run `tools/claude_models.py refresh` before `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
  - The root is closed once, with `evidence_retention.py close`, after this package reaches `cycle_complete` and its closing outcome is committed.
- Wave 1. The delegated run `c30-rs-w1` is prepared with `--cards IMPL-1,IMPL-2` and closed by `close-round 1 c30-rs-w1 --final`, under the integration owner that `close-round` records. If an integrator stage commits nothing, follow `## Open at planning`. If a Claude stage is interrupted, rerun the same prepared `launch.workflow.js`, the Workflow tool's resume of the same run.
- Context re-record. It is owed because IMPL-1 moves the `review` maximum (relation 3), and it takes the two-pass route, which close-round's own `context` step cannot replace (`## Triage notes`):
  - The first `close-round 1 c30-rs-w1 --final` integrates the writers' commits and stops at `close:context`. Plain `apply` refuses on IV-02 and writes nothing.
  - At that clean integrated HEAD, the integration owner runs `python3 tools/context_budget_rerecord.py apply --advance-provenance --root .`. Measured, it writes `CLAUDE.md` (+1/−1), `tests/fixtures/skill-behaviour/context-budget.json` (+6/−6) and `tests/test_skill_behaviour.py` (+3/−3). The integration owner commits those three paths through `lifecycle_gate_dispatch.py --commit-index --message-file <file>`.
  - The same command then prints `context budget: provenance verified; 1 files changed`, the fixture +2/−2. The integration owner commits that path the same way and repeats the command. Measured, the third pass prints `context budget: provenance verified; 0 files changed`, and `python3 tools/context_budget_rerecord.py check --root .` prints `context budget: check OK; 0 files changed`. So two output commits land.
  - The second `close-round 1 c30-rs-w1 --final` resumes past the integrated head. Its `context` step prints `context budget: apply OK; 0 files changed` and its `commit` step reads "done". It passes `--integration-path <path>` and `--integration-repair <path>=<reason>` for each of the three re-record outputs, as the 16.12.26 round's second run did.
  - The integration boundary admits the three outputs as re-record outputs, and no agent line grants them.
- Whole-tree gate. The second close-round's `full-gate` is the round's integrated whole-tree run, once, at the round's final integration commit, after the re-record. It runs under the host lock and on a quiet host (`## Open at planning`), with `/usr/local/opt/node@22/bin` first on `PATH` and with `ASYSTENT_REPRO_ROOT=/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/asystent-frozen-9118d6c0`, the frozen Asystent clone at `9118d6c`.
- Final readings. `close-round --final` runs the cards' readings in its clean clone:
  - IMPL-1: `OP-01`'s command, the Step 2 lead and the fixture lead;
  - IMPL-2: `OP-02`'s command and the line lead.
- Report kit. Run this round's `round_close.py report-kit` from this repository at the round's final integration commit, with `--output-dir /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c30-next-20261116/report-kit-rs` and the run directory `records.noindex/c30-rs-w1`.
- Before the verifier. With no wave, gate or protected owner in flight, the protected verifier launches: `launch-verify --model opus --effort high`, with the `--integration-path`/`--integration-repair` pairs the second close-round's handover carries. The verifier runs IMPL-2's NOP acceptance with read-only Git at `10dbb71a`.
- Release step. Under G-162 and G-175 the coordinator releases 16.12.27 once, after every card of this guide is verified, together with v105 `CR-01` to `CR-03`. `version.txt`, `CHANGELOG.md` and `CLAUDE.md`'s `- Version:` line change at the release, after `CLAUDE.md`'s readers run. The release's own history goes to `docs/current-state-history.md` and `CHANGELOG.md`.
- Closing outcome, at the closing verification-chain head. The owner of `docs/audits/operator-findings-20261125-1405-review-staleness.md` re-runs `OP-01`'s and `OP-02`'s readings with their negative controls. Beside the verdicts it records the lines IMPL-1's two leads and IMPL-2's lead printed in the final close, and `OP-02`'s read-only NOP acceptance at `10dbb71a`. Business-verify then reads the Goal doc's BC-1 to BC-5.

## Handoff
- Source: `docs/audits/operator-findings-20261125-1405-review-staleness.md`
- Scope: `docs/audits/operator-findings-20261125-1405-review-staleness.md#OP-01`, `docs/audits/operator-findings-20261125-1405-review-staleness.md#OP-02`
- State: `planned`
- Evidence: `uncommitted`; planned at `6b693bdafcead9e0a27fb459d75422e8afc02d08`, where every planning reading ran. Its staged gate and plan admission ran in a shared clone of it
- Next: `/start-impl docs/impl-guides/operator-findings-20261125-1405-review-staleness-impl-guide-20261125-1444.md`
