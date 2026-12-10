# Implementation guide — Package B-9: orchestration-code and `review`-window headroom reclaimed first (OP-01, OP-02), then `import_cycles` in the review facts packet, `## Root-cause clusters` with C1 routing and a file-path `full-prefix` in both full reviews, strict-subset negative controls refused prospectively, the post-verification steps in `close-round --final`'s handover, a report-kit refusal for an omitted wave collection, and a per-worktree writer `TMPDIR` with an explicit `REMEASUREMENT=PASS` clause (OP-01..OP-08)

**Toolkit version:** 16.12.83
**Source:** `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md`
**Generated:** 2026-12-10 08:20:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261210-0820.md`
**Acceptance sweep:** none

## Subject history and triage

- **Lineage.** The source is the operator's Package B-9 of 2026-12-10, promoted from the committed specification `docs/specs/b9-headroom-root-cause-and-cycle-ergonomics-20261210-0800.md` (E-01) with every decision final (`G-DECISION` cleared). One line per prior cycle that named a subject; a prior ref below is closed unless the line says otherwise. At the planning base `finding_guard.py open` reads `open findings: 86 / 2074`, eight of them this source's, each `unplanned` with no guide:
  - OP-01 (orchestration-code headroom): the cap itself came from direct commit `fefaf059` (2026-12-06) with no guide card; the debloat cycle — `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md` and its target-IV replan `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261208-0028.md` — deleted three rare mechanisms and set `ORCHESTRATION_CODE_CAP_BYTES` to 4,324,000 B under `G-451`, and its closing outcome (`docs/audits/outcome-review-operator-findings-20261207-1741-debloat-rare-mechanisms-20261208-0241.md`) measured all five effects achieved — converged. No guide carded compacting comments or docstrings: not attempted.
  - OP-02 (the `review` context window): commit `3d8e8bf` raised the four family ceilings on `docs/audits/operator-findings-20260903-1121-context-ceilings-limit-capability.md#OP-01` with no card of its own; `docs/impl-guides/operator-findings-20261209-2105-b8-luna-sandbox-and-cycle-fixes-impl-guide-20261209-2225.md#IMPL-7` condensed its own section's prose to fit an 18 B window for a different subject (the Claude `economy` pair), verified — converged. No guide carded reclaiming the window: not attempted.
  - OP-03 (`import_cycles`): `docs/impl-guides/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes-impl-guide-20261209-1620.md#IMPL-3` created `tools/review_facts.py` and B-8's `IMPL-6` capped its outliers and read plural layers — both converged. No guide carded import-cycle detection: not attempted.
  - OP-04 (root-cause clusters, C1 routing, file-path prefix): `docs/impl-guides/operator-findings-20261208-2208-b4-cycle-speedup-and-review-quality-impl-guide-20261208-2225.md` IMPL-3..IMPL-5 (commit `ada98434`) wrote both skills' `### Root-cause consolidation`; B-4's terminal ledger reads `success — floor met` — converged. No guide carded a `## Root-cause clusters` table, `import_cycles` routing or a file-path prefix: not attempted.
  - OP-05 (strict-subset negative controls): `docs/impl-guides/operator-findings-20260906-1336-round-10-boundary-package-impl-guide-20260906-1410.md#IMPL-7` wrote the key-coverage reader and B-8's `IMPL-3` moved it into `tools/report_preflight.py` and enforced it prospectively — both converged. No guide carded the strict-subset case: not attempted.
  - OP-06 (post-verification handover steps): `docs/impl-guides/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics-impl-guide-20261208-1450.md` IMPL-2 and IMPL-3 (commit `e41c192b`) wrote the five-step `## Post-close sequence`; B-3's terminal ledger reads `success — floor met` — converged. `docs/learnings/session-learnings-20261209-2101-b7-review-blind-spots-release.md` Entry 1 records the missing steps as evidence only, never a card: not attempted.
  - OP-07 (report-kit collection coverage): no guide carded it: not attempted.
  - OP-08 (per-worktree writer `TMPDIR`, the `REMEASUREMENT=PASS` clause): B-8's `IMPL-2` (external `TMPDIR`) and `IMPL-1` (clearance and integrator prompt) were verified — converged; B-8's code review raised both residues (E-09). No guide carded either: not attempted.

  No subject reaches three attempted cycles, and none has two attempted cycles that each ended with a fresh finding, so the convergence gate does not fire.
- **Paperwork gate.** Every prior cycle above changed a tool, test or skill file, so no subject has a paperwork run: zero.
- **Triage.** All eight findings clear the `low` floor (seven high, one medium) and each becomes one card, IMPL-n for OP-0n. No rejection, `landed` row or recurrence `Source` ref is proposed: no source row is marked persisting, and every reading still prints its value at emission at the base (base item 1), so no direct commit carries any of this source's work. No card needs an operator decision: every boundary is decided in the source (B-01..B-09).

## Planning base and evidence

- **Base.** `ba14631ae57183f6f7db96f218a117c48c4cb98c` on `claude/b9-headroom-root-cause-and-cycle-ergonomics-20261210`, `version.txt` `16.12.83`. It is the source commit `593a72550ed7fd2f8525c64fa0f38fcc86214aec` plus the executor act `docs/audits/operator-decisions-20261210-0815-b9-codex-delegation.md` alone, on top of the specification commit `46df23bc` and `e9f89a6b` (`v16.12.83`); the source's readings were measured at `46df23bc`, whose code this base carries unchanged.
- **Environment.** Every reading ran from the repository root through `tools/plumbrule-env`: `PYTHONPATH` and `VIRTUAL_ENV` unset, `/Users/botmateusz/.claude/skills-runtime/bin` then `/opt/homebrew/bin` first on `PATH`, each command under `/bin/sh -c`. Every simulation ran in `git clone --shared` scratch clones of the base under the ignored work root `.plumbrule/tmp.noindex/`, with the simulated edits committed only inside those clones; every clone was removed and this tree stayed clean.
- **Source cells.** Each card copies its finding's `Read how` and `Value at emission` cells byte for byte. SHA-256 of each command followed by one newline: OP-01 `af49845163f1fed738893d5e0d4162eb9d677e3ddb7cf86b13ba9745c24b97b5`, OP-02 `ee0e8909f8f11760357f2785c74b75e1cbe7d3a4602fd69d46e7d56c59da8921`, OP-03 `3f600fc3a47b312b1d7c8eb10bdb63cc33303ad224d71027b79b6a9490a2b295`, OP-04 `c7b983d0ed66a8b12d37cc77e83865a398a5073df5712b65bb37212d545cca2b`, OP-05 `1d3d52dd951d36cc5f0b47edfdec36882614522289b39df558a021541521edd1`, OP-06 `11efb746b2d52f31d12cf43fa534fa9c82d7b16a41dbcb08db0879d74115af6a`, OP-07 `2a45383d24c3e0bd92eb4c9c169e515a3ac3864f39e6fd60a84e2cfb2de89a15`, OP-08 `d9fdbfa3fe2c5c4efb4de17df65303b46da87b4ab5a618257d114c73e40afb84`.

### What the base reads

1. **The eight source readings** each exit 0 at the base and print their value at emission unchanged: OP-01 `False True`, OP-02 `False True`, OP-03 `False False True`, OP-04 `False False False`, OP-05 `False True`, OP-06 `True False False`, OP-07 `False False`, OP-08 `False`.
2. **Budgets.** Orchestration code (`skill_payload_budget.measure_orchestration_code`, every `*.py` under `tools/` and `references/`) measures 4,321,559 B against `ORCHESTRATION_CODE_CAP_BYTES` 4,324,000 B: 2,441 B of room. `tests/test_skill_payload_budget.py` asserts only `live <= cap`, so a lower measurement under the unchanged cap fails nothing. `python3 tools/skill_payload_budget.py` exits 0 with no `headroom:` line; the largest skill is `impl-verify` at 46,173 B, which no card edits; `extended-code-review/SKILL.md` is 16,086 B, `redo-code-review/SKILL.md` 19,595 B and `tools/review_facts.py` 10,988 B.
3. **Where the orchestration prose is** (tokenizer comments plus AST docstrings): `references/finding_guard.py` 129,488 of 289,826 B, `tools/round_close.py` 60,641 of 429,115 B, `tools/probe_runner.py` 52,313 of 170,597 B, `tools/skill_payload_budget.py` 16,017 of 22,240 B — 258,459 B in the four modules OP-01 names; 676,640 B across all 59 orchestration files.
4. **OP-01, simulated on a scratch clone.** Dropping every full-line comment (directive comments kept) and cutting every multi-line docstring to its first sentence in those four modules reclaimed 233,091 B (orchestration code 4,088,468 B), kept `ruff format --check`, `ruff check` and IMPL-1's "Zero behaviour change" reading green, and over the 45 test modules that read those files' source text reddened exactly five tests — the five pinned prose sites IMPL-1 keeps: tests.test_finding_guard `AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated` (the reader enumeration in `effective_attempted_cards`'s docstring, one backticked `path.py::name` per line), `FindingGuardTests.test_analyze_states_its_contract_and_its_one_mutation` (`artifact.decisions` in the docstrings of `analyze` and `_strip_decisions`) and `FindingGuardTests.test_the_swallow_docstring_records_no_mitigation_the_code_lacks` (the words 15 `SKILL.md` in `_swallowed_lifecycle`'s docstring); tests.test_probe_runner `RefusalVocabularyTests.test_every_refusal_code_is_both_documented_and_emitted` (`tools/probe_runner.py`'s module docstring names every refusal code it emits); tests.test_skill_behaviour `FindingVocabularyTests.test_product_prefix_migration_retains_the_legacy_prefix_permanently` (four subtests: the comment in the four lines above `FINDING_TOKEN =`). tests.test_round_close, tests.test_round_close_2, tests.test_skill_payload_budget, tests.test_version_consistency, tests.test_falsifiable_card_contract, tests.test_measurement_corrections and 36 other readers stayed green. The same reading's negative control — `TARGET_BYTES = 48_001` in the clone — printed `[True, True, True, False]`.
5. **Context families** (recorded equals live; `python3 tools/context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`; `headroom_rule_fraction` 0.1): `review` 194,524 B (`redo-code-review`) of 214,000 B, 9.10 % headroom, carries a `headroom_acknowledgement`; `delivery` 240,373 B (`impl-verify`) of 266,000 B, 9.63 %, acknowledgement; `experience` 147,658 B (`conversion-review`) of 164,000 B, 9.96 %, acknowledgement; `memory` 105,558 B (`vault-review`) of 123,000 B, 14.18 %, none. `headroom_acknowledgement_defects` requires an acknowledgement below 10 % headroom and refuses one at or above it, so a family's 10 % line is `review` 192,600 B, `delivery` 239,400 B (973 B below the base) and `experience` 147,600 B (58 B below the base). CLAUDE.md's family one-liner prints `(19476, 'review')` for `redo-code-review/SKILL.md`, `references/review-areas.md` and `references/runtime-execution.md`, `(16342, 'experience')` for `references/review-lifecycle.md` and `(95962, 'review')` for `extended-code-review/SKILL.md`. Mandatory-path reach: `references/review-areas.md` sits on review-family paths only; `references/runtime-execution.md` on `redo-code-review` and on `impl-guide`, `start-impl` and `impl-verify`; `references/review-lifecycle.md` on the maximum of all four families. `redo-code-review` reads 10 files and `extended-code-review` 12.
6. **The wave-1 re-record, simulated on a scratch clone.** A committed 1,942 B trim of `references/runtime-execution.md` (review 192,582 B, delivery 238,431 B) reddened tests.test_skill_behaviour (8 subtests on recorded figures) and tests.test_context_budget_rerecord (21 failures, 1 error) and left tests.test_version_consistency green. `python3 tools/context_budget_rerecord.py apply --advance-provenance` then refused while the `review` and `delivery` acknowledgements stood (`… still carries a headroom_acknowledgement. A stale acknowledgement on a family that recovered headroom is a defect, not a harmless leftover: remove it`), and refused again when their removal was committed after the trim (`review: --since maximum (192582, 'redo-code-review'); recorded maximum (194524, 'redo-code-review')`), because `--since` defaults to the fixture's last commit. With the removal left as an uncommitted fixture edit — the fixture is not a measurement input — pass 1 wrote `CLAUDE.md`, the fixture and `tests/test_skill_behaviour.py`, pass 2 verified the provenance, and `check` printed `context budget: check OK; 0 files changed`; the three modules then passed except one prose-pinned test the arbitrary trim had cut (`RuntimeExecutionLaunchPreconditionsCitationTests.test_both_sections_cite_the_tool_by_exact_path`).
7. **What a non-final close selects.** `gate_depth.test_reach` over wave 1's paths selects 138 default-layout and 10 new-layout modules; `references/finding_guard.py` and `tools/skill_payload_budget.py` each reach tests.test_skill_behaviour and tests.test_context_budget_rerecord, while the three references and `CLAUDE.md` reach none. A non-final `close-round` skips `context` and `commit` (`not the final wave; close-round --final runs this step`), so wave 1's close reads the figures IMPL-2 moves before any `context` step could re-record them (`## Open at planning`).
8. **Readers that pin what wave 2 changes (relation 3).**
   - IMPL-3 and IMPL-4: tests.test_lightweight_contract `ReviewFactsWiringContractTests` requires the one paragraph of each full review that runs `tools/review_facts.py` to name exactly the packet's top-level keys minus `readability_outliers_total`, so a new packet key reddens it until both skills name it and a named key reddens it until the packet carries it; tests.test_review_facts pins the key set and the empty packet in `SECTIONS` and `EMPTY`; tests.test_lifecycle_path_census classifies `tools/review_facts.py:_text` as the packet's one read sink; tests.test_skill_behaviour `ReviewClusterCoverageTests`, `AgentRecoveryBriefTests` and `AgentBriefBoundaryTests` read both skills' launch briefs (the `full-prefix` command ahead of `expected base`, `references/untrusted-content.md` named).
   - IMPL-6: `PostCloseSequenceTests` (tests.test_wave_driver_2) pins exactly five numbered steps and four commands, and `test_a_final_close_that_failed_before_collect_still_hands_it_over` the four subcommands.
   - IMPL-8: `ExternalWriterTmpdirTests.test_prefers_a_writable_temp_directory_outside_the_repository` (tests.test_writer_checks) pins `<temp>/plumbrule-writer`; `CleanRemeasurementFixSkipTests.test_the_integrator_brief_re_runs_a_failed_card_s_checks` (tests.test_workflow_codex) pins the "End your return with exactly one line …" sentence together with the sentence after it, and `StageBriefTests` (tests.test_delegated_pipeline_integrity) pins both with `assertIn`.
   - IMPL-5: no test asserts the strict-subset case either way; `NegativeControlKeyCoverageTests.test_the_documented_worked_row_carries_no_defect` reads the worked effects block of `references/review-lifecycle.md`.
   - IMPL-7: every `tests/test_report_kit.py` fixture writes `launch-input.json` without `agents`, and the final close's handover passes every wave's collection with its one run directory.
9. **The cards' own readings at the base.** IMPL-1 `0 False`, `[True, True, True, True]`, `OK`, `0 False 4324000 48000`, `0 0`, `660 0`, `[]`; IMPL-2 `0 False`, three `(True, True, True, True)` tuples, `3 True`, `[]`, `context budget: check OK; 0 files changed`, the four ceilings, `True True`, `356 0`, `[]`; IMPL-3 `FAILED (errors=1)`, `OK`, `False True`, `OK`, `30 0`, `[]`; IMPL-4 `0`, `[10, 12] True`, `False True`, `FAILED (errors=1)`, `OK`, `0 0`, `137 0`, `[]`; IMPL-5 `FAILED (errors=2)`, `OK`, `True False`, guard exit 0, `[0]`, `740 0`, `[]`; IMPL-6 `5`, four commands, `None None`, `OK`, `[0]`, `380 0`, `[]`; IMPL-7 `FAILED (errors=1)`, `OK`, `[0]`, `22 0`, `[]`; IMPL-8 `False`, `FAILED (errors=2)`, `OK`, `[0, 0]`, `143 0`, `[]`. Each `FAILED (errors=n)` names test classes that do not exist yet.
10. **The executor act and this session.** `docs/audits/operator-decisions-20261210-0815-b9-codex-delegation.md#X-12` binds `claude-code:93bdd680-c7fc-4365-8201-c6f1f958769b`; this planning run's environment carries that session id (`CLAUDE_CODE_SESSION_ID`), and `CLAUDE_CODE_EFFORT_LEVEL` is unset, so no session override sits below a requested effort.
11. **Whole-tree baseline.** The coordinator's run of `tools/plumbrule-env python3 tools/concurrent_test_run.py` at the base printed `Ran 7091 tests in 413.2s across 192 modules (0 failed)`, an empty `Failing records:` set and `LANE modules=11 differential=0 held=0 stale=0 flaky=0`, exit 0 (`.plumbrule/tmp.noindex/b9/baseline-ba14631a.log`). Its seconds size the run and are never a threshold. `python3 references/finding_guard.py check --root . --base HEAD` prints `finding guard: ok (2074 findings, 1872 cards, 86 open)` and exits 0.

## Triage notes

Decisions this guide relies on, never restated as new decisions:
- **B-01..B-08** fix each finding's requested outcome and acceptance.
- **B-09**: everything stays in `/Users/botmateusz/workspaces/claude/claude-skills-b9` on `claude/b9-headroom-root-cause-and-cycle-ergonomics-20261210`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push. `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B), `TARGET_BYTES` (48,000 B) and every family ceiling (review 214,000, delivery 266,000, experience 164,000, memory 123,000) stay as they are; every `SKILL.md` stays at or under 48,000 B with no `headroom:` line; legacy three-stage compatibility holds; no test is deleted. `P2-6` and `P2-7` stay deferred to B-10 (E-01). A writer never runs `rm -rf` on an unguarded shell variable: literal paths, `${VAR:?}` or `shutil.rmtree`.
- **`docs/audits/operator-decisions-20261210-0815-b9-codex-delegation.md#X-12`**: economy and standard implementation under the invocation `claude-code:93bdd680-c7fc-4365-8201-c6f1f958769b` runs on Codex Luna (`gpt-6-luna`, the newest release the live catalogue offers) through the `v16.12.83` direct runner; `high` cards, integration, report signing, verification and outcome measurement stay with Claude under `references/runtime-execution.md` → `### Delegated capability floor`.
- **G-426** (blocker mode) and **G-435** (consumer repositories are read only): no card or test reads, copies or changes a consumer repository. `docs/plumbrule/repo-conventions.md` does not exist in this repository, and no card creates a module. Memory was not read: this planning stage runs from a Plumbrule stage brief, and the cycle coordinator owns memory.

Choices this guide makes:
1. **One card per finding**, IMPL-n for OP-0n, so each card's guide-time reading prints keys that card moves.
2. **Headroom first, then six cards in parallel.** Wave 1 is IMPL-1 and IMPL-2, as B-01 and B-02 order; wave 2 is IMPL-3..IMPL-8 in five file-disjoint agents. Every card is `standard`, so both waves are delegated to Codex Luna under X-12 and each wave is one run of one executor: `WAVE_DRIVER_MIXED_WAVE` never fires and no wave needs a `--with-run` sibling.
3. **IMPL-3 and IMPL-4 share one agent, IMPL-3 first.** `ReviewFactsWiringContractTests` reads the packet's key set (IMPL-3) against both skills' facts paragraphs (IMPL-4) as one value (base item 8): either card alone reddens it, and ordered waves would leave the intermediate close red.
4. **IMPL-2 leaves `redo-code-review/SKILL.md` to IMPL-4.** One writer per file gives both cards an exact byte reading at the result commit; the three references on `redo-code-review`'s path hold the reclamation (B-02 names the four files "and/or").
5. **The integration owner re-records the context figures at the wave-1 boundary.** IMPL-2's trims move them, a non-final close has no `context` step, and wave 1's close reaches tests.test_skill_behaviour and tests.test_context_budget_rerecord through IMPL-1's paths (base item 7). The re-record removes each acknowledgement the trims make stale as an uncommitted fixture edit before pass 1, because a committed removal moves `--since` past the base (base item 6). The final close's `context` step re-records IMPL-4's growth.
6. **Budgets with margins.** IMPL-1 reclaims at least 42,000 B against at most 8,012 B of wave-2 Python growth (`## Code budget`), leaving the package at most 4,287,571 B, 2,429 B inside OP-01's target. IMPL-2 reclaims at least 6,024 B against at most 1,500 B of IMPL-4 growth (`## Context budget`), leaving `redo-code-review` at most 190,000 B, 500 B inside OP-02's target.
7. **Dependencies declared both ways.** IMPL-1 blocks every wave-2 card that adds Python (IMPL-3, IMPL-5, IMPL-6, IMPL-7, IMPL-8): 2,441 B of room cannot hold 8,012 B of growth. IMPL-2 blocks IMPL-4: the window is 21 B at the base. IMPL-3 blocks IMPL-4: the facts paragraph names IMPL-3's key.
8. **Tiers.** Every card is `standard`. None is `high`: no subject has a failed or partial attempt, and none is a new shared mechanism other cards depend on or a contract rewrite across modules. None is `economy`: IMPL-1, IMPL-2, IMPL-5 and IMPL-8 span four or more files; IMPL-3 leaves import resolution and its 1,012 B fit to the writer; IMPL-4 leaves the skill wording; IMPL-6 composes three CLIs' placeholders; IMPL-7 normalises two card-ID forms and owes the report-kit end-to-end modules.
9. **Step 7 of the handover carries both `observe` and `resume`,** as two fenced commands, so the reading of record (OP-06) and the coordinator's replay sit in one step.
10. **No card edits `references/worker-execution-protocol.md`.** B-04 names the two full reviews only; the briefs keep the `full-prefix` command verbatim and order the agent to read the saved stdout first (`## Open at planning`).
11. **No consumer and no `docs/` history is touched.** `CLAUDE.md` changes only by IMPL-2's one `## Current state` sentence and by the re-records' figure sentence; its `- Version:` line stays.

## Open at planning

- **The wave-1 boundary re-record (integration owner).** IMPL-2's trims move the `review` maximum, the `delivery` maximum when `references/runtime-execution.md` shrinks, and all four maxima when `references/review-lifecycle.md` does. The first `close-round 1` is expected to fail its reach step on tests.test_skill_behaviour and tests.test_context_budget_rerecord over recorded figures alone (base items 6 and 7); any other failure is a card's. Then, on the integrated head: remove, as an uncommitted edit of the context fixture, the `headroom_acknowledgement` of every family the trims lifted to at least 10 % headroom (`apply` names each stale one; a family left below 10 % keeps its acknowledgement, whose figure the re-record moves); run `python3 tools/context_budget_rerecord.py apply --advance-provenance`, stage the three outputs and commit them through `python3 tools/lifecycle_gate_dispatch.py --root . --path <each output> --commit-index --message-file <message>`; run it again (pass 2) and commit the fixture the same way; read `python3 tools/context_budget_rerecord.py check` as `context budget: check OK; 0 files changed`; rerun `close-round 1` declaring `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` and `tests/test_skill_behaviour.py` each as `--integration-path P --integration-repair 'P=context_budget_rerecord.py apply --advance-provenance'`. The final close names the same three pairs again (`CLAUDE.md` → `## Gotchas`, multi-wave closing mechanics).
- **Which acknowledgements fall.** `review` loses its acknowledgement at wave 1 and stays at or above 10 % after IMPL-4. `delivery` loses its own only if IMPL-2 takes at least 973 B from `references/runtime-execution.md` and `references/review-lifecycle.md` together; `experience` only if `references/review-lifecycle.md` shrinks by at least 58 B. The final close's `context` step refuses the same way if wave 2 leaves one stale; the integration owner removes it the same way.
- **The worker-execution protocol's opening sentence.** `references/worker-execution-protocol.md` says every generated worker brief starts with the exact stdout of `full-prefix`; after IMPL-4, both full reviews' briefs start with that stdout's saved path and the order to read it in full before anything else, as B-04 decides for those two skills. The command text, its position before volatile data and the recovery contract stay where the readers of base item 8 look. If the verifier or the closing outcome reads that sentence as contradicted, amending the protocol is the operator's call for a later package; no card here edits it.
- **The package totals at the result commit.** OP-01's and OP-02's readings are measured once, at the round's result commit, over bytes wave 2 also changes. A breach is repaired inside the round — trimming the round's own code or more prose in IMPL-1's or IMPL-2's files on a repair — never by raising a cap or a ceiling.
- **IMPL-4's window.** IMPL-4 may grow `redo-code-review/SKILL.md` by at most 1,500 B and may add no `references/*.md` citation that would join the mandatory path (`references/worker-execution-protocol.md` alone is 28,945 B). If the three rules cannot fit, the card reports the overflow as a deviation and stops; raising the `review` ceiling is an operator decision B-09 forecloses.
- **The final close renders its handover with the module it loaded.** `close-round` loads `tools/wave_driver.py` before integrating its writers (`CLAUDE.md` → `## Gotchas`), so a first final close renders today's five steps and IMPL-6's eight appear from the next `close-round` invocation, a rerun included. Until then the coordinator takes `observe`, `resume` and `launch-outcome` from `CLAUDE.md`'s `## Current state`, as today.
- **IMPL-7 runs live at this round's report step.** After the final close, `round_close.py report-kit` runs IMPL-7's check; the handover's command passes wave 1's and wave 2's `collect.json`, so the round's own kit is admitted. A kit started with fewer collections now refuses by name, which is the change.
- **Writer sandboxes.** Until IMPL-8 lands nothing changes for this round's writers. A writer of IMPL-2 or IMPL-4 sees tests.test_skill_behaviour and tests.test_context_budget_rerecord fail on recorded figures, and IMPL-2's writer sees tests.test_implementation_authorship refuse `REPORT_CONTRACT_IDENTITY` while `references/runtime-execution.md` is uncommitted (measured for B-8's `IMPL-7`); each lists these under `Pending integration checks` for the integrator.
- **Coverage floors.** A floor read below its threshold at the final integration is a gate failure for the round's repair; no floor is lowered. `tools/*` (83 %) and `references/finding_guard.py` (91 %) count only code exercised in-process, so IMPL-6's and IMPL-7's new branches need in-process tests.
- **Blocker mode** (`G-426`). Before each wave, the final close or the verifier, check whether a hotfix is in flight; while one is, start none of them.
- **No release step.** `version.txt`, `CHANGELOG.md`, the `CLAUDE.md` `- Version:` line, merge to `main`, `./install.sh` and push stay with the operator (B-09).

**Outside this guide's scope, named so their absence is not read as completion:** every other open ref of the open set at emission (78 of 86), the six refs of `docs/audits/operator-findings-20261205-1416-speed-defaults-16171.md` included; `P2-6` and `P2-7` (B-10); raising any ceiling, cap or `TARGET_BYTES`; compacting any orchestration module other than the four OP-01 names; editing `references/worker-execution-protocol.md`; streaming per-workstream integrators; cleaning up `<temp>/plumbrule-writer` directories left by earlier runs; removing legacy three-stage compatibility; editing `CLAUDE.md`'s `## Gotchas`.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-01` | IMPL-1 compacts prose in four modules every gate imports; `measure_orchestration_code`, run by `python3 tools/skill_payload_budget.py` in the published block, reads the total | `OP-01`'s reading at the result commit; IMPL-1's readings | Orchestrator integration owner, reading the package total once |
| `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-02` | IMPL-2 trims three references on `redo-code-review`'s mandatory path, which every `/redo-code-review` run reads and `invocation_bytes` measures | `OP-02`'s reading at the result commit, IMPL-4 included; IMPL-2's readings | Orchestrator integration owner: the wave-1 re-record and the final close's `context` step |
| `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-03` | IMPL-3 adds `import_cycles` to `facts`, which both full reviews run once (`python3 <resolved-toolkit>/tools/review_facts.py --root .`) | `OP-03`'s reading; IMPL-3's tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-04` | IMPL-4 changes both full reviews' report template, synthesis, facts routing and launch briefs | `OP-04`'s reading; IMPL-4's contract tests | Orchestrator integration owner, with the final close's `context` step |
| `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-05` | IMPL-5 widens `negative_control_key_coverage_defect`, which `draft_errors` (`round_close.py preflight`, every report publication) and `_proxy_reading_errors` (`finding_guard.py check`) call | `OP-05`'s reading; IMPL-5's tests | Orchestrator integration owner |
| `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-06` | IMPL-6 extends the `handover.md` that `close-round --final` writes | `OP-06`'s reading; IMPL-6's readings | Orchestrator integration owner; the next final close renders it |
| `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-07` | IMPL-7 adds the coverage check to `generate`, which `round_close.py report-kit` runs | `OP-07`'s reading; IMPL-7's tests | Orchestrator integration owner; this round's own report step runs it |
| `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-08` | IMPL-8 changes `run_check`'s external `TMPDIR`, which every delegated writer check runs through, and the integrator brief `prepare` renders | `OP-08`'s reading; IMPL-8's readings | Orchestrator integration owner |

## Code budget

| File | Card and its share | Bound over the planning base |
|---|---|---|
| `references/finding_guard.py`, `tools/round_close.py`, `tools/probe_runner.py`, `tools/skill_payload_budget.py` | IMPL-1 | shrink by at least 42,000 B in total |
| `tools/review_facts.py` | IMPL-3 | grow by at most 1,012 B: 12,000 B in all (B-03) |
| `tools/report_preflight.py` | IMPL-5 | grow by at most 800 B |
| `tools/wave_driver.py` | IMPL-6 | grow by at most 2,500 B |
| `tools/report_kit.py` | IMPL-7 | grow by at most 3,000 B |
| `tools/writer_checks.py` | IMPL-8 | grow by at most 300 B |
| `tools/workflow_codex.py` | IMPL-8 | grow by at most 400 B |
| Total orchestration code | | at most 4,321,559 − 42,000 + 8,012 = 4,287,571 B: at least 2,429 B inside OP-01's 4,290,000 B and 36,429 B under the 4,324,000 B cap |

Reuse is the budget's premise: `_text`, `_python`, `facts`, `expected_effect_rows`, `_literal_dicts`, `UNREACHED_KEYS_CLAUSE`, `collection_parts`, `collect_flags`, `REPORT_CAPTURE_OWNER`, `round_close.CARD_HEADING`, `round_close.canonical_ref`, `attempt_identity.record_value`, `next_step`, `_git_toplevel` and `cleared` are called, never copied. Test modules and Markdown do not count.

## Context budget

| Path | Card and its share | Bound over the planning base |
|---|---|---|
| `references/review-areas.md`, `references/review-lifecycle.md`, `references/runtime-execution.md` | IMPL-2 | shrink by at least 6,024 B in total: `redo-code-review` at most 188,500 B at wave 1's integration head |
| `redo-code-review/SKILL.md` | IMPL-4 | grow by at most 1,500 B, adding no mandatory reference |
| `extended-code-review/SKILL.md` | IMPL-4 | at most 48,000 B; off `redo-code-review`'s path |
| `redo-code-review`'s mandatory path at the result commit | | at most 190,000 B: 500 B inside OP-02's 190,500 B; all four ceilings unchanged |

## Cards

### IMPL-1: Orchestration code drops by at least 42,000 B through compacted historical comments and multi-paragraph docstrings in `references/finding_guard.py`, `tools/round_close.py`, `tools/probe_runner.py` and `tools/skill_payload_budget.py`, with an unchanged AST and every test-pinned comment and docstring kept

**Source:** `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — orchestration-code headroom
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 7,091 tests across 192 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `ba14631ae57183f6f7db96f218a117c48c4cb98c` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_finding_guard 39.6 s, tests.test_finding_guard_2 33.1 s, tests.test_probe_runner 21.9 s, tests.test_skill_behaviour 9.4 s, tests.test_skill_payload_budget 0.5 s, tests.test_round_close 76.9 s, tests.test_round_close_2 163.3 s

#### Context

Orchestration code sits 2,441 B under its cap (base item 2) while 258,459 B of the four named modules are comments and docstrings (base item 3), much of it multi-paragraph history — measured anecdotes, retired designs, round and finding provenance — that restates what the code and the lifecycle references already say. OP-01's target, at most 4,290,000 B, is read at the round's result commit, after wave 2 adds up to 8,012 B (`## Code budget`), so this card reclaims at least 42,000 B. The simulation of base item 4 reclaimed 233,091 B by cruder means while reddening only five pinned tests, so the target is reachable without touching a pinned line. Tier `standard` (`## Triage notes`, choice 8).

#### Reading at guide time

`docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-01` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import skill_payload_budget as SPB;n=SPB.measure_orchestration_code(P.Path('.'));print(n<=4290000,SPB.ORCHESTRATION_CODE_CAP_BYTES==4324000)"` — from the toolkit root

Value at emission: `False True` at `46df23bc`; target: `True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It imports `tools/skill_payload_budget.py` and prints whether `measure_orchestration_code` — every `*.py` byte under `tools/` and `references/`, 4,321,559 B at the base — is at most 4,290,000 B, and whether `ORCHESTRATION_CODE_CAP_BYTES` is still 4,324,000 B. Re-run at the planning base it prints the value at emission. Its first key moves when this card's reclamation covers wave 2's growth; its second must stay `True`.

#### What to do

1. Compact redundant multi-paragraph historical comments and docstrings in `references/finding_guard.py`, `tools/round_close.py`, `tools/probe_runner.py` and `tools/skill_payload_budget.py` into concise one-line why-comments or docstrings, until the four files shrink by at least 42,000 B in total; only the total is read, and a split near the files' prose share (base item 3) keeps any one file's diff reviewable. Change no code token: the four ASTs with docstrings removed stay identical to the base, so behaviour, every refusal string and legacy three-stage compatibility are untouched. Keep each docstring's first line unless it is itself the redundant prose, every directive comment (`noqa`, `type:`, `pragma`, `fmt:`) and the shebang.
2. Keep the five pinned prose sites of base item 4 exactly as their tests read them: the reader enumeration in `effective_attempted_cards`'s docstring, one backticked `path.py::name` per line; `artifact.decisions` in the docstrings of `analyze` and `_strip_decisions`; the words 15 `SKILL.md` in `_swallowed_lifecycle`'s docstring, and none of its three retired phrases; "`PR` remains permanent", "target repositories", "superset of every class" and "ever emitted" in the four lines above `FINDING_TOKEN =`; and every refusal code the module emits named in `tools/probe_runner.py`'s module docstring. Before shortening any other comment or docstring, run `git grep -n -F '<distinctive fragment>' -- tests tools references` and keep it on any hit outside its own file.
3. In `tools/skill_payload_budget.py`, keep `ORCHESTRATION_CODE_CAP_BYTES`, `TARGET_BYTES`, `HARD_CAP_BYTES` and `TARGET_EXEMPTIONS` with a one-line statement of each rule beside it — the cap's `x 1.02` derivation under `G-451`, and the target's `43,350 * 1.10 = 47,685 -> 48,000` line that `CLAUDE.md` cites as the derivation recorded beside `TARGET_BYTES`; the raise history above it may shrink to one line naming its decision refs.
4. Change no test file: every test passes as it stands, and a test that reddens names a pinned line to restore, never a test to edit. Make no change to `tools/review_facts.py`, `tools/report_preflight.py`, `tools/wave_driver.py`, `tools/report_kit.py`, `tools/writer_checks.py` or `tools/workflow_codex.py`: wave 2's cards write them.

Reuse: `git grep -n -F '<fragment>' -- tests tools references` → whether a comment or docstring is read; `python3 -c "import ast,sys;t=ast.parse(open(sys.argv[1],encoding='utf-8').read());print(sum(len(ast.get_docstring(n,clean=False) or '') for n in ast.walk(t) if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))))" <file>` → a file's docstring bytes; `grep -n "^FINDING_TOKEN\|def effective_attempted_cards\|def _swallowed_lifecycle\|^def analyze\|^def _strip_decisions" references/finding_guard.py` → the pinned sites.

#### Scope
- Files: `references/finding_guard.py`, `tools/round_close.py`, `tools/probe_runner.py`, `tools/skill_payload_budget.py`
- New files: none
- Dependencies: none
- `OP-01`'s `Area` names these four ("etc."): they hold 258,459 B of comments and docstrings against a 42,000 B target, and keeping to them leaves every file wave 2 writes untouched.
- Whole-tree readers this change reaches, run by name: tests.test_finding_guard, tests.test_finding_guard_2, tests.test_probe_runner, tests.test_skill_behaviour, tests.test_skill_payload_budget, tests.test_version_consistency, tests.test_round_close, tests.test_round_close_2, tests.test_falsifiable_card_contract, tests.test_measurement_corrections, tests.test_launch_preconditions, tests.test_lightweight_contract, tests.test_lifecycle_path_census, tests.test_dependency_contract, tests.test_refusal_route_census.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tools import skill_payload_budget as SPB;n=SPB.measure_orchestration_code(P.Path('.'));print(n<=4290000,SPB.ORCHESTRATION_CODE_CAP_BYTES==4324000)"` prints `True True` at the round's result commit; the planning base prints `False True`.
- [ ] **Reclaimed.** reading: `python3 -c "import pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=('references/finding_guard.py','tools/round_close.py','tools/probe_runner.py','tools/skill_payload_budget.py');r=sum(len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout)-len(P.Path(f).read_bytes()) for f in fs);print(r,r>=42000)"` prints an integer of at least 42000, then `True`, at the round's result commit; the planning base prints `0 False`.
- [ ] **Zero behaviour change.** reading: `python3 -c "import ast,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=('references/finding_guard.py','tools/round_close.py','tools/probe_runner.py','tools/skill_payload_budget.py');D=(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef);d=lambda x:isinstance(x,D) and bool(x.body) and isinstance(x.body[0],ast.Expr) and isinstance(x.body[0].value,ast.Constant) and isinstance(x.body[0].value.value,str);n=lambda s:(lambda t:([setattr(x,'body',x.body[1:]) for x in list(ast.walk(t)) if d(x)],ast.dump(t))[1])(ast.parse(s));print([n(S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout)==n(open(f,encoding='utf-8').read()) for f in fs])"` prints `[True, True, True, True]` at the round's result commit, as at the planning base.
- [ ] **Pinned prose kept.** reading: `python3 -m unittest tests.test_finding_guard.AttemptedCardSubsetHistoryTests.test_every_reader_of_the_attempted_contract_is_enumerated tests.test_finding_guard.FindingGuardTests.test_analyze_states_its_contract_and_its_one_mutation tests.test_finding_guard.FindingGuardTests.test_the_swallow_docstring_records_no_mitigation_the_code_lacks tests.test_probe_runner.RefusalVocabularyTests.test_every_refusal_code_is_both_documented_and_emitted tests.test_skill_behaviour.FindingVocabularyTests.test_product_prefix_migration_retains_the_legacy_prefix_permanently 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Package total and caps.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tools import skill_payload_budget as b;m=b.measure_orchestration_code(Path('.'));print(m-4321559,m<=4290000,b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"` prints an integer of at most -31559, then `True 4324000 48000`, at the round's result commit; the planning base prints `0 False 4324000 48000`.
- [ ] **Skill payload.** reading: `python3 -c "import subprocess as S,sys;r=S.run([sys.executable,'tools/skill_payload_budget.py'],capture_output=True,text=True);print(r.returncode,r.stdout.count('headroom:'))"` prints `0 0` at the round's result commit, as at the planning base.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=['tests/test_finding_guard.py','tests/test_probe_runner.py','tests/test_skill_behaviour.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `660 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **No test file in this card.** judgment: this card's commits change no path under `tests/`.
- [ ] **Coverage.** judgment: the run of record's `references/finding_guard.py` floor (91 %) and `tools/*` floor (83 %) hold.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A comment carrying `noqa`, `type: ignore`, `pragma: no cover` or `fmt:` stays verbatim: removing one changes what `ruff`, `mypy` or the coverage floors read, and the lint, type and coverage bullets fail on it.
- A module docstring that `argparse` prints as `description=__doc__` keeps its first line, so each tool's `--help` first line is unchanged.
- `probe_runner_pre_measurement_refusal_codes` in tests.test_falsifiable_card_contract, which reads `inspect.getsource` of `validate_probe_content` and `command_argv`, still collects every refusal code the lifecycle names (green under base item 4's strip).
- Every reader `attempted_contract_readers()` finds keeps its backticked `path.py::name` line in `effective_attempted_cards`'s docstring.
- A function whose body is only a docstring keeps a one-line docstring, never an empty body.

#### Test scenarios
- **Unit:** deleting the comment above `FINDING_TOKEN` reddens tests.test_skill_behaviour `FindingVocabularyTests.test_product_prefix_migration_retains_the_legacy_prefix_permanently` in four subtests (base item 4); changing `TARGET_BYTES = 48_000` to `48_001` turns the "Zero behaviour change" reading's last entry `False` (its measured negative control).
- **Integration:** the round's whole-tree run at the result commit passes with the four files at least 42,000 B smaller and the package at most 4,290,000 B.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3, IMPL-5, IMPL-6, IMPL-7, IMPL-8

### IMPL-2: `redo-code-review`'s mandatory path reclaims at least 6,024 B of non-normative prose from `references/review-areas.md`, `references/review-lifecycle.md` and `references/runtime-execution.md`, every heading, inline code span, fence and table row kept, its stale `CLAUDE.md` headroom sentence rewritten, and the figures it moves re-recorded at the wave-1 boundary with all four ceilings unchanged

**Source:** `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-02`
**Severity/Priority:** high
**Workstream:** B — review-window headroom
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 7,091 tests across 192 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `ba14631ae57183f6f7db96f218a117c48c4cb98c` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_skill_behaviour 9.4 s, tests.test_context_budget_rerecord 26.1 s, tests.test_version_consistency 0.5 s, tests.test_runtime_execution_contract 7.9 s, tests.test_falsifiable_card_contract 5.3 s, tests.test_lightweight_contract 14.1 s, tests.test_goal_loop_contract 1.0 s, tests.test_implementation_authorship 15.0 s

#### Context

`redo-code-review` reads 194,524 B on its mandatory path, 21 B under the 194,545 B that the `review` ceiling's 1.10 floor allows, so one-line edits in B-7 and B-8 cost integration repairs and four `chore(context)` commits (E-03). OP-02's target, at most 190,500 B, holds at the result commit only if this card's reclamation covers IMPL-4's additions to `redo-code-review/SKILL.md` (`## Context budget`), so it reclaims at least 6,024 B from the three references on that path (base item 5): `references/review-areas.md` moves only the `review` family, `references/runtime-execution.md` also `delivery`, `references/review-lifecycle.md` all four families' maxima. `redo-code-review/SKILL.md` is left to IMPL-4 (`## Triage notes`, choice 4). The figures these trims move are re-recorded by the integration owner at the wave-1 boundary, stale acknowledgements included (base item 6). Tier `standard` (choice 8).

#### Reading at guide time

`docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-02` — Read how: `python3 -c "import json,pathlib as P,sys;sys.path.insert(0,'.');from tests import test_skill_behaviour as TSB;n=TSB.invocation_bytes('redo-code-review');b=json.loads(P.Path('tests/fixtures/skill-behaviour/context-budget.json').read_text(encoding='utf-8'));c=b['families']['review']['ceiling_bytes'];print(n<=190500,c==214000)"` — from the toolkit root

Value at emission: `False True` at `46df23bc`; target: `True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It sums `invocation_bytes('redo-code-review')` — `redo-code-review/SKILL.md` plus the mandatory references it reads, `references/review-areas.md`, `references/review-lifecycle.md` and `references/runtime-execution.md` among them — and prints whether that is at most 190,500 B and whether the fixture's `review` ceiling is still 214,000 B. Re-run at the planning base it prints the value at emission (194,524 B). Its first key moves with this card's reclamation net of IMPL-4's growth; its second must stay `True`.

#### What to do

1. Trim redundant, repetitive or historical non-normative prose — measured anecdotes, retired-design narrative, a rule restated where the same file already states it — from `references/runtime-execution.md` and `references/review-areas.md`, and from `references/review-lifecycle.md` only if those two cannot yield it, until the three files shrink by at least 6,024 B in total. Prefer `references/review-areas.md` (review family only), then `references/runtime-execution.md` (also `delivery`); `references/review-lifecycle.md` moves all four families' maxima, `experience` 58 B from its 10 % line.
2. Keep every heading (same list, same order), every distinct inline code span of each file, every fenced block byte for byte, every table row, every normative rule and every sentence a test, tool or reference reads: before cutting a sentence, run `git grep -n -F '<distinctive fragment>' -- tests tools references` and keep it on any hit outside its own file. In `references/runtime-execution.md`, the `## Advisory calibration (measured ` heading and the `**Report drafter reason:**` and `**Planning effort reason:**` lines stay byte-identical (`tools/launch_preconditions.py` and `tools/implementation_authorship.py` parse them); in `references/review-lifecycle.md`, the `## Expected effects` bullet obliging a negative control to reach every printed key and the worked effects block stay.
3. Rewrite the `CLAUDE.md` `## Current state` sentence that begins "The `review` context family has **zero** headroom" (it quotes 194,527 B and the 194,545 B bound) so it names no figure this round moves — for example that Package B-9's `OP-02` reclaimed the `review` window and that the family one-liner under `## Gotchas` reads the live window before a mandatory-path edit. Make no change to the context-ledger sentence that `context_budget_rerecord.py` renders, to any other `CLAUDE.md` line, or to its `- Version:` line.
4. Make no change to `redo-code-review/SKILL.md`: IMPL-4 is its one writer this round.
5. Make no change to `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`, and run `python3 tools/context_budget_rerecord.py apply` in no form: the integration owner re-records the figures this card moves at the wave-1 boundary and removes each acknowledgement the trims make stale (`## Open at planning`). In the writer's worktree, tests.test_skill_behaviour (8 figure subtests) and tests.test_context_budget_rerecord (21 failures, 1 error) failures that name only recorded figures are expected, and tests.test_implementation_authorship refuses `REPORT_CONTRACT_IDENTITY` while `references/runtime-execution.md` is uncommitted; list them under `Pending integration checks`. Any other failure is this card's.

Reuse: `git grep -n -F '<fragment>' -- tests tools references` → whether a sentence is read; the `CLAUDE.md` family one-liner over each trimmed file → its live window; `grep -n "Report drafter reason\|Planning effort reason\|^## Advisory calibration" references/runtime-execution.md` → the parsed lines.

#### Scope
- Files: `references/review-areas.md`, `references/review-lifecycle.md`, `references/runtime-execution.md`, `CLAUDE.md`
- New files: none
- Dependencies: none
- `OP-02`'s `Area` names three more paths, each omitted from this card: `redo-code-review/SKILL.md` is IMPL-4's in wave 2 (one writer per file); `tests/fixtures/skill-behaviour/context-budget.json` and `tests/test_skill_behaviour.py` change only through the integration owner's re-records, as integration repairs.
- Whole-tree readers this change reaches, run by name: tests.test_runtime_execution_contract, tests.test_gate_reader_scope_contract, tests.test_skill_behaviour, tests.test_context_budget_rerecord, tests.test_version_consistency, tests.test_lightweight_contract, tests.test_falsifiable_card_contract, tests.test_finding_guard, tests.test_finding_guard_2, tests.test_goal_loop_contract, tests.test_tests_review_contract, tests.test_review_cycle_change_brief_contract, tests.test_report_content_contract, tests.test_report_content_contract_2, tests.test_lifecycle_gate_dispatch, tests.test_implementation_authorship, tests.test_launch_preconditions, tests.test_add_to_cycle_contract, tests.test_naming_ceiling_contract, tests.test_full_measurements_contract.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import json,pathlib as P,sys;sys.path.insert(0,'.');from tests import test_skill_behaviour as TSB;n=TSB.invocation_bytes('redo-code-review');b=json.loads(P.Path('tests/fixtures/skill-behaviour/context-budget.json').read_text(encoding='utf-8'));c=b['families']['review']['ceiling_bytes'];print(n<=190500,c==214000)"` prints `True True` at the round's result commit, IMPL-4's growth included; the planning base prints `False True`.
- [ ] **Reclaimed.** reading: `python3 -c "import pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=('references/review-areas.md','references/review-lifecycle.md','references/runtime-execution.md');r=sum(len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout)-len(P.Path(f).read_bytes()) for f in fs);print(r,r>=6024)"` prints an integer of at least 6024, then `True`, at the round's result commit; the planning base prints `0 False`.
- [ ] **Normative surface kept.** reading: `python3 -c "import subprocess as S;from markdown_it import MarkdownIt;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=('references/review-areas.md','references/review-lifecycle.md','references/runtime-execution.md');md=MarkdownIt();H=lambda k:[k[i+1].content for i,t in enumerate(k) if t.type=='heading_open'];C=lambda k:{c.content for t in k if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};F=lambda k:[t.content for t in k if t.type=='fence'];R=lambda s:{l for l in s.splitlines() if l.lstrip().startswith('|')};o=[S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout for f in fs];n=[open(f,encoding='utf-8').read() for f in fs];print([(H(md.parse(a))==H(md.parse(b)),C(md.parse(a))<=C(md.parse(b)),F(md.parse(a))==F(md.parse(b)),R(a)<=R(b)) for a,b in zip(o,n)])"` prints `[(True, True, True, True), (True, True, True, True), (True, True, True, True)]` at the round's result commit, as at the planning base.
- [ ] **Parsed lines kept.** reading: `python3 -c "import subprocess as S,pathlib as P;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';f='references/runtime-execution.md';o=S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout;n=P.Path(f).read_text(encoding='utf-8');p=('**Report drafter reason:**','**Planning effort reason:**','## Advisory calibration (measured ');k=lambda t:[l for l in t.splitlines() if l.startswith(p)];print(len(k(o)),k(o)==k(n))"` prints `3 True` at the round's result commit, as at the planning base.
- [ ] **Acknowledgements match the live figures.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from tests import test_skill_behaviour as T;b=T.load_fixture('context-budget.json');f=T.load_fixture('families.json')['families'];x=b['families'];print(sorted(n for n,p in f.items() if ((x[n]['ceiling_bytes']-max(T.invocation_bytes(s) for s in p['skills']))/x[n]['ceiling_bytes']>=b['headroom_rule_fraction'])==bool(x[n].get('headroom_acknowledgement'))))"` prints `[]` at the round's result commit, after both re-records, as at the planning base.
- [ ] **Context figures re-recorded.** reading: `python3 tools/context_budget_rerecord.py check 2>&1 | tail -1` prints `context budget: check OK; 0 files changed` at the round's result commit, after the final close's `context` step, as at the planning base.
- [ ] **Ceilings unchanged.** reading: `python3 -c "import json;d=json.load(open('tests/fixtures/skill-behaviour/context-budget.json'));print(sorted((k,v['ceiling_bytes']) for k,v in d['families'].items()))"` prints `[('delivery', 266000), ('experience', 164000), ('memory', 123000), ('review', 214000)]` at the round's result commit, as at the planning base.
- [ ] **Stale ledger sentence rewritten.** reading: `python3 -c "t=open('CLAUDE.md',encoding='utf-8').read();print('**zero** headroom' in t,'194,545 B bound' in t)"` prints `False False` at the round's result commit; the planning base prints `True True`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=['tests/test_skill_behaviour.py','tests/test_context_budget_rerecord.py','tests/test_version_consistency.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `356 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Its own wave.** judgment: at wave 1's integration head, after the wave-1 re-record, the fixture's `review` `measured_max_bytes` is at most 188,500 and `close-round 1`'s reach step passes.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`), tests.test_finding_guard (`FindingGuardTests.test_no_line_a_reader_is_shown_is_quoted`, `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`, `FindingGuardTests.test_no_quoted_range_overlaps_or_runs_past_the_document`, `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`), tests.test_gate_reader_scope_contract (`ContractTextTests.test_the_rule_has_exactly_one_home`) and tests.test_review_cycle_change_brief_contract (`ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`) pass in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A cut sentence that a test reads by fragment reddens that test: base item 6's arbitrary cut in `## Isolated workspace` reddened `RuntimeExecutionLaunchPreconditionsCitationTests.test_both_sections_cite_the_tool_by_exact_path`, so a fragment hit keeps the sentence.
- `NegativeControlKeyCoverageTests` still finds exactly one rule bullet and a defect-free worked row in `references/review-lifecycle.md`.
- A family the trims leave under 10 % headroom keeps its acknowledgement, whose leading figure the re-record moves; one lifted to 10 % or more carries none.
- `redo-code-review/SKILL.md` is byte-identical at this card's last commit, and the mandatory-path membership of every skill is unchanged: membership is read from `SKILL.md` text alone.
- The `CLAUDE.md` context-ledger sentence and its `- Version:` line are byte-identical at this card's last commit.

#### Test scenarios
- **Unit:** dropping one heading from `references/runtime-execution.md` turns the third tuple's first entry of the "Normative surface kept" reading `False`; removing a table row turns its fourth entry `False`.
- **Integration:** after the wave-1 re-record, tests.test_skill_behaviour, tests.test_context_budget_rerecord and tests.test_version_consistency pass at wave 1's integration head, and `close-round 1`'s reach step passes.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-4

### IMPL-3: `tools/review_facts.py` prints `import_cycles` — the sorted strongly connected components of two or more tracked files over Python module-level and function-local imports and resolvable relative imports in JS/TS/Swift/Dart/Go/Rust — and stays at or under 12,000 B

**Source:** `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-03`
**Severity/Priority:** high
**Workstream:** C — import cycles and root-cause clusters
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 7,091 tests across 192 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `ba14631ae57183f6f7db96f218a117c48c4cb98c` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_review_facts 5.0 s, tests.test_lightweight_contract 14.1 s, tests.test_lifecycle_path_census 1.4 s

#### Context

In `ab-test-diagnosis`'s `code-review-report-v2.md`, cluster C1 wrote an ad-hoc AST script to find the 8-module import cycle around `scripts/readout.py` (`CR-15`, E-04), because the facts packet has no import graph. `tools/review_facts.py` is 10,988 B against its 12,000 B bound (B-03), so the section must fit in 1,012 B or pay for itself by condensing this file's own code. The packet's key set is pinned by tests.test_review_facts' `SECTIONS` and `EMPTY` and read by `ReviewFactsWiringContractTests` against both full reviews (base item 8); IMPL-4, which this agent runs next, names the new key there. Tier `standard` (`## Triage notes`, choice 8).

#### Reading at guide time

`docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-03` — Read how: `python3 -c "import json,pathlib as P,subprocess as S,sys,tempfile as T;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name);S.run(['git','init','-q'],cwd=d,check=True);(d/'pkg').mkdir();(d/'pkg/a.py').write_text('import b'+N,encoding='utf-8');(d/'pkg/b.py').write_text('def f():'+N+' import a'+N,encoding='utf-8');(d/'pkg/c.py').write_text('x=1'+N,encoding='utf-8');S.run(['git','add','.'],cwd=d,check=True);r=S.run([sys.executable,'tools/review_facts.py','--root',str(d)],capture_output=True,text=True,check=True);data=json.loads(r.stdout);cyc=data.get('import_cycles');has_cyc=isinstance(cyc,list) and any({'pkg/a.py','pkg/b.py'}.issubset(set(g)) for g in cyc);no_c=isinstance(cyc,list) and not any({'pkg/c.py'}.issubset(set(g)) for g in cyc);sz=P.Path('tools/review_facts.py').stat().st_size;td.cleanup();print(has_cyc,no_c,sz<=12000)"` — from the toolkit root

Value at emission: `False False True` at `46df23bc`; target: `True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It builds a fresh repository holding `pkg/a.py` (`import b`), `pkg/b.py` (`import a` inside a function) and an unrelated `pkg/c.py`, runs `tools/review_facts.py --root` on it, and prints whether `import_cycles` lists a component holding `pkg/a.py` and `pkg/b.py`, whether no component holds `pkg/c.py`, and whether the tool is at most 12,000 B. Re-run at the planning base it prints the value at emission: there is no `import_cycles` key yet. Its first two keys move with this card; its third must stay `True`.

#### What to do

1. Add `import_cycles` to the packet `facts` returns in `tools/review_facts.py`. Build its graph over the tracked source files `facts` already reads (`texts`), so `_text` stays the packet's one read sink: Python edges come from every `import` and `from … import` anywhere in a module (`ast.walk`, so a function-local import counts; a relative `from . import x` resolves against the module's own package), resolved to one tracked `.py` file by dotted path (`a/b.py` or `a/b/__init__.py`), else by that stem in the importer's own directory, else by the one tracked `.py` of that stem anywhere; JS/TS, Swift, Dart, Go and Rust edges come only from relative or path-like specifiers that name exactly one tracked file under the language's usual extensions and index files. Anything unresolvable, ambiguous or third-party adds no edge, never a guess.
2. Emit every strongly connected component of two or more files as a sorted list of tracked paths, the components sorted, computed without recursion (an iterative Tarjan or Kosaraju over the sorted node list), so depth never depends on repository size; a self-import is no cycle, and an empty repository prints `[]`.
3. Keep the file stdlib-only and at or under 12,000 B. If the section does not fit in the 1,012 B left, condense this file's own code without changing any other section's output.
4. Update `SECTIONS` and `EMPTY` in `tests/test_review_facts.py` in place for the new key, deleting no test, and add `ImportCycleTests` there: a two-module Python cycle whose back-edge is a function-local import is one component; an acyclic third module sits in none; a three-module cycle beside a separate two-module cycle prints two sorted components in a stable order; a JS cycle through `./a` and `./b` is found; an unresolvable or third-party import adds no edge; two runs print byte-identical packets. Compare exact values with `assertEqual`.

Reuse: `grep -n "^def facts\|^def _text\|^def _python\|texts\[path\]\|\"module_test_map\"" tools/review_facts.py` → the packet and its one reader; `grep -n "^SECTIONS\|^EMPTY\|def packet" tests/test_review_facts.py` → the pinned key set and the fixture helper.

#### Scope
- Files: `tools/review_facts.py`, `tests/test_review_facts.py`
- New files: none
- Dependencies: none
- `OP-03`'s `Area` names both files.
- Whole-tree readers this change reaches, run by name: tests.test_review_facts, tests.test_lightweight_contract (`ReviewFactsWiringContractTests` passes only once IMPL-4 names the key, in this agent), tests.test_lifecycle_path_census, tests.test_dependency_contract.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import json,pathlib as P,subprocess as S,sys,tempfile as T;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name);S.run(['git','init','-q'],cwd=d,check=True);(d/'pkg').mkdir();(d/'pkg/a.py').write_text('import b'+N,encoding='utf-8');(d/'pkg/b.py').write_text('def f():'+N+' import a'+N,encoding='utf-8');(d/'pkg/c.py').write_text('x=1'+N,encoding='utf-8');S.run(['git','add','.'],cwd=d,check=True);r=S.run([sys.executable,'tools/review_facts.py','--root',str(d)],capture_output=True,text=True,check=True);data=json.loads(r.stdout);cyc=data.get('import_cycles');has_cyc=isinstance(cyc,list) and any({'pkg/a.py','pkg/b.py'}.issubset(set(g)) for g in cyc);no_c=isinstance(cyc,list) and not any({'pkg/c.py'}.issubset(set(g)) for g in cyc);sz=P.Path('tools/review_facts.py').stat().st_size;td.cleanup();print(has_cyc,no_c,sz<=12000)"` prints `True True True` at the round's result commit; the planning base prints `False False True`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_review_facts.ImportCycleTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Existing facts tests.** reading: `python3 -m unittest tests.test_review_facts 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **This repository's packet.** reading: `python3 tools/review_facts.py --root . | python3 -c "import json,sys;d=json.load(sys.stdin);c=d.get('import_cycles');print(isinstance(c,list) and c==sorted(c) and all(len(g)>=2 and g==sorted(g) for g in c),len(json.dumps(d,sort_keys=True,separators=(',',':')))<65536)"` prints `True True` at the round's result commit; the planning base prints `False True`.
- [ ] **One read sink.** reading: `python3 -m unittest tests.test_lifecycle_path_census 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=['tests/test_review_facts.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `30 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** judgment: `tools/review_facts.py` is at most 12,000 B, which OP-03's third key reads.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- An import of a standard-library or third-party module adds no edge.
- A stem shared by two tracked files, neither in the importer's directory, adds no edge.
- A module that does not parse is skipped, as `_python` skips it, and the run still exits 0.
- A self-import is no cycle; a component holds two or more files.
- A repository with no tracked file prints `"import_cycles":[]` inside `EMPTY`.
- Two runs over one tree print byte-identical packets.

#### Test scenarios
- **Unit:** reading top-level imports only drops the function-local back-edge and reddens the two-module test and OP-03's first key.
- **Integration:** OP-03's synthetic repository prints `[["pkg/a.py","pkg/b.py"]]` as `import_cycles`.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: IMPL-4

### IMPL-4: `extended-code-review` and `redo-code-review` require a `## Root-cause clusters` table, route `import_cycles` to C1, and hand each semantic agent the saved `full-prefix` stdout by file path, with contract tests, each `SKILL.md` under 48,000 B and the `review` window inside 190,500 B

**Source:** `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-04`
**Severity/Priority:** high
**Workstream:** C — import cycles and root-cause clusters
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 7,091 tests across 192 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `ba14631ae57183f6f7db96f218a117c48c4cb98c` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_lightweight_contract 14.1 s, tests.test_skill_behaviour 9.4 s, tests.test_skill_payload_budget 0.5 s, tests.test_context_budget_rerecord 26.1 s

#### Context

`ab-test-diagnosis`'s `code-review-report-v2.md` carried 38 flat `CR-nn` rows in 256 KB, and its reviewer deviated from the brief to hand `full-prefix` by path (`c5f117cf`, E-05). Both skills have `### Root-cause consolidation` (B-4) but no table that orders roots before symptoms, route the facts packet's sections without `import_cycles`, and hand every semantic agent `full-prefix`'s 29 KB stdout inline — five times for five clusters. The launch briefs, the facts paragraphs and the mandatory paths are read by the tests of base item 8; this card's `redo-code-review/SKILL.md` growth is bounded by `## Context budget`. Tier `standard` (`## Triage notes`, choice 8).

#### Reading at guide time

`docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-04` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;md=MarkdownIt();H=lambda p:{toks[i+1].content.strip() for toks in [md.parse(P.Path(p).read_text(encoding='utf-8'))] for i,t in enumerate(toks) if t.type=='heading_open' and i+1<len(toks)};C=lambda p:{w for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline' for w in c.content.split()};F=lambda p:{l.strip() for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='fence' for l in t.content.splitlines()};e='extended-code-review/SKILL.md';r='redo-code-review/SKILL.md';e_rc={'Root-cause clusters'}.issubset(H(e)) or {'## Root-cause clusters'}.issubset(F(e));r_rc={'Root-cause clusters'}.issubset(H(r)) or {'## Root-cause clusters'}.issubset(F(r));ic={'import_cycles'}.issubset(C(e)) and {'import_cycles'}.issubset(C(r));print(e_rc,r_rc,ic)"` — from the toolkit root

Value at emission: `False False False` at `46df23bc`; target: `True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It parses `extended-code-review/SKILL.md` and `redo-code-review/SKILL.md` with `markdown-it` and prints whether each carries a `Root-cause clusters` heading or a fenced `## Root-cause clusters` line, and whether both carry `import_cycles` as a word of an inline code span. Re-run at the planning base it prints the value at emission; all three keys move with this card.

#### What to do

1. In each skill's report template (the fenced block holding `## Findings (sorted by severity)`), add a `## Root-cause clusters` section after the findings table with the header `| Cluster | Root cause | Findings | Fix-first order | Blast radius |`, and in each `### Root-cause consolidation` require synthesis to fill it: one row per systemic root naming the `CR-nn` rows it explains, the order `/impl-guide` fixes roots before symptoms, and the blast radius; a review with no shared root writes one row saying so. A cluster is named `RC1`, `RC2`…, never a shape the guard reads as a finding identity.
2. Route `import_cycles` to C1 in each skill's facts paragraph — the one block that runs `python3 <resolved-toolkit>/tools/review_facts.py --root .` — beside `layout` and `file_sizes`, as an inline code span, so `ReviewFactsWiringContractTests` reads IMPL-3's key in both skills.
3. In each launch brief, replace the first item ("first, the exact stdout of `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>`, validated before any volatile field") with the file-path form: the orchestrator runs that command once, validates its stdout, saves it to one file outside the target's tracked tree, and each agent's brief starts with that file's path and the order to read it in full before anything else. The command text stays verbatim in the brief, before `expected base`, beside `references/untrusted-content.md`, as `ReviewClusterCoverageTests`, `AgentRecoveryBriefTests` and `AgentBriefBoundaryTests` read it.
4. Add `RootCauseClusterContractTests` to `tests/test_lightweight_contract.py`: for each skill, the template carries `## Root-cause clusters` with that exact header row, the facts paragraph names `import_cycles`, and the launch brief names the saved prefix file by path ahead of `expected base`; each read structurally (headings, fence lines, inline code spans, the derived launch brief) and compared with `assertEqual`, plus a test that removing each requirement reddens its own reading, as `ReviewFactsWiringContractTests` does; declare the class `@gate_scope(WHOLE_TREE_SCOPE)`, as that class is, because its subject is the two skills and never a staged artifact.
5. Keep `redo-code-review/SKILL.md`'s growth at or under 1,500 B and each skill at or under 48,000 B, and name in either skill no `references/*.md` file it does not already read: an unconditional citation joins the mandatory path. Run `python3 tools/context_budget_rerecord.py apply` in no form: the final close's `context` step re-records the figures this card moves, and tests.test_skill_behaviour or tests.test_context_budget_rerecord failures in the writer's worktree that name only recorded figures are expected; list them under `Pending integration checks`.

Reuse: `grep -n "review_facts.py\|full-prefix\|Root-cause consolidation\|## Findings (sorted" extended-code-review/SKILL.md redo-code-review/SKILL.md` → the four sites; `grep -n "class ReviewFactsWiringContractTests\|def named_sections\|def _code_spans_and_headings" tests/test_lightweight_contract.py` → the pattern to follow; `grep -n "^def agent_launch_briefs\|^FULL_PREFIX_COMMAND\|^FANOUT_VOLATILE_ANCHORS" tests/test_skill_behaviour.py` → the brief readers.

#### Scope
- Files: `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `tests/test_lightweight_contract.py`
- New files: none
- Dependencies: none
- `OP-04`'s `Area` names all three.
- Whole-tree readers this change reaches, run by name: tests.test_lightweight_contract, tests.test_skill_behaviour, tests.test_skill_payload_budget, tests.test_context_budget_rerecord, tests.test_version_consistency, tests.test_goal_loop_contract, tests.test_falsifiable_card_contract, tests.test_runtime_execution_contract, tests.test_tests_review_contract, tests.test_review_cycle_change_brief_contract, tests.test_report_content_contract_2, tests.test_artifact_roots, tests.test_lifecycle_gate_dispatch.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;md=MarkdownIt();H=lambda p:{toks[i+1].content.strip() for toks in [md.parse(P.Path(p).read_text(encoding='utf-8'))] for i,t in enumerate(toks) if t.type=='heading_open' and i+1<len(toks)};C=lambda p:{w for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline' for w in c.content.split()};F=lambda p:{l.strip() for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='fence' for l in t.content.splitlines()};e='extended-code-review/SKILL.md';r='redo-code-review/SKILL.md';e_rc={'Root-cause clusters'}.issubset(H(e)) or {'## Root-cause clusters'}.issubset(F(e));r_rc={'Root-cause clusters'}.issubset(H(r)) or {'## Root-cause clusters'}.issubset(F(r));ic={'import_cycles'}.issubset(C(e)) and {'import_cycles'}.issubset(C(r));print(e_rc,r_rc,ic)"` prints `True True True` at the round's result commit; the planning base prints `False False False`.
- [ ] **Its growth.** reading: `python3 -c "import pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';f='redo-code-review/SKILL.md';print(len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout))"` prints an integer of at most 1500 at the round's result commit; the planning base prints `0`.
- [ ] **Mandatory paths unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_files as I;print([len(I(s)) for s in ('redo-code-review','extended-code-review')],[sorted(p.name for p in I(s)) for s in ('redo-code-review','extended-code-review')]==[['SKILL.md','artifact-roots.md','memory-schema.md','post-report-apply.md','review-areas.md','review-lifecycle.md','runtime-execution.md','suggested-updates-template.md','untrusted-content.md','version-display.md'],['SKILL.md','artifact-roots.md','memory-schema.md','ponytail-audit.md','ponytail-integration.md','post-report-apply.md','quality-feedback-loop.md','review-areas.md','review-lifecycle.md','suggested-updates-template.md','untrusted-content.md','version-display.md']])"` prints `[10, 12] True` at the round's result commit, as at the planning base.
- [ ] **The review window.** reading: `python3 -c "import json,pathlib as P,sys;sys.path.insert(0,'.');from tests import test_skill_behaviour as TSB;n=TSB.invocation_bytes('redo-code-review');b=json.loads(P.Path('tests/fixtures/skill-behaviour/context-budget.json').read_text(encoding='utf-8'));c=b['families']['review']['ceiling_bytes'];print(n<=190500,c==214000)"` prints `True True` at the round's result commit, with IMPL-2's reclamation; the planning base prints `False True`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_lightweight_contract.RootCauseClusterContractTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Wiring and briefs kept.** reading: `python3 -m unittest tests.test_lightweight_contract.ReviewFactsWiringContractTests tests.test_skill_behaviour.ReviewClusterCoverageTests tests.test_skill_behaviour.AgentRecoveryBriefTests tests.test_skill_behaviour.AgentBriefBoundaryTests 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Skill payload.** reading: `python3 -c "import subprocess as S,sys;r=S.run([sys.executable,'tools/skill_payload_budget.py'],capture_output=True,text=True);print(r.returncode,r.stdout.count('headroom:'))"` prints `0 0` at the round's result commit, as at the planning base.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=['tests/test_lightweight_contract.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `137 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Context figures re-recorded.** reading: `python3 tools/context_budget_rerecord.py check 2>&1 | tail -1` prints `context budget: check OK; 0 files changed` at the round's result commit, after the final close's `context` step, as at the planning base.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`), tests.test_finding_guard (`FindingGuardTests.test_no_line_a_reader_is_shown_is_quoted`, `FindingGuardTests.test_both_parsers_read_every_tracked_document_identically`, `FindingGuardTests.test_no_quoted_range_overlaps_or_runs_past_the_document`, `FindingGuardTests.test_every_tracked_artifact_agrees_with_the_rendered_document`), tests.test_gate_reader_scope_contract (`ContractTextTests.test_the_rule_has_exactly_one_home`) and tests.test_review_cycle_change_brief_contract (`ReviewCycleChangeBriefContractTests.test_the_source_report_template_has_exactly_one_non_docs_owner`) pass in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- Each facts paragraph names exactly the packet's keys minus `readability_outliers_total` once IMPL-3's key exists; `ReviewFactsWiringContractTests` fails while either side lags.
- Each launch brief keeps `<resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root <resolved-toolkit>` before `expected base` and names `references/untrusted-content.md`.
- Neither skill gains a mandatory reference: the "Mandatory paths unchanged" reading prints the base membership.
- A review that finds no shared root still writes one `## Root-cause clusters` row saying so: not testable beyond the template instruction, because no review runs in this round.
- No cluster identifier takes a finding token's shape (`CR-`, `OP-`, `IV-`…), so the guard reads no new identity from the table.

#### Test scenarios
- **Unit:** deleting `## Root-cause clusters` from either template reddens `RootCauseClusterContractTests` and OP-04's first or second key.
- **Integration:** with IMPL-3 integrated, `ReviewFactsWiringContractTests` passes with `import_cycles` in both facts paragraphs, and `redo-code-review`'s mandatory path reads at most 190,500 B.

#### Dependencies
- Blocked by: IMPL-2, IMPL-3
- Blocks: nothing

### IMPL-5: `negative_control_key_coverage_defect` reads a strict-subset control — every printed key the control omits or leaves at its value at emission must be named in `unreached: {…}`, and `unreached: {}` names none — enforced prospectively by `draft_errors` and `finding_guard.py check`, committed history exempt

**Source:** `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-05`
**Severity/Priority:** high
**Workstream:** D — strict-subset negative controls
**Wave:** 2
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_falsifiable_card_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 7,091 tests across 192 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `ba14631ae57183f6f7db96f218a117c48c4cb98c` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_report_preflight 41.6 s, tests.test_finding_guard 39.6 s, tests.test_finding_guard_2 33.1 s, tests.test_falsifiable_card_contract 5.3 s

#### Context

`negative_control_key_coverage_defect` returns `None` whenever the control's key set differs from the emission's, so a control printing `{"b": False}` against `{"a": True, "b": True}` — even with `unreached: {}` — passes `draft_errors` and the guard, and the closing outcome then emits Class C `EFF-01` (`ab-test-diagnosis` `v0.13.0` `OP-05`, E-06). `_proxy_reading_errors` in `references/finding_guard.py` already calls `negative_control_key_coverage_defects` (B-8's `IMPL-3`), so the guard follows the reader with no change of its own. Tier `standard` (`## Triage notes`, choice 8).

#### Reading at guide time

`docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-05` — Read how: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile as T;sys.path.insert(0,'.');from tools import report_preflight as RP;N=chr(10);B=chr(124);Q=chr(96);A=chr(8594);bad=N.join(['# Operator findings','','## Findings','',B+' ID '+B+' Severity '+B+' Area '+B+' Finding '+B,B+'---'+B+'---'+B+'---'+B+'---'+B,B+' OP-01 '+B+' high '+B+' app '+B+' Gap '+B,'','## Expected effects','',B+' Finding '+B+' Observable '+B+' Read how '+B+' Value at emission '+B,B+'---'+B+'---'+B+'---'+B+'---'+B,B+' '+Q+'docs/audits/op.md#OP-01'+Q+' '+B+' x '+B+' '+Q+'python3 -c 1'+Q+' — proxy: keys; negative control: alt '+A+' {\"b\": False}; unreached: {} '+B+' {\"a\": True, \"b\": True} '+B,'','## Handoff','- Source: operator','- Scope: '+Q+'OP-01'+Q,'- State: '+Q+'reviewed'+Q,'- Evidence: '+Q+'abc'+Q,'- Next: '+Q+'/impl-guide docs/audits/op.md'+Q,'']);ok_doc=bad.replace('unreached: {}','unreached: {a}');errs_bad=RP.draft_errors(bad,artifact_path='docs/audits/op.md',role='source');errs_ok=RP.draft_errors(ok_doc,artifact_path='docs/audits/op.md',role='source');pref_bad=any(any(w=='control' for w in e.split()) for e in errs_bad);pref_ok=not any(any(w=='control' for w in e.split()) for e in errs_ok);print(pref_bad,pref_ok)"` — from the toolkit root

Value at emission: `False True` at `46df23bc`; target: `True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It hands `tools/report_preflight.py`'s `draft_errors` (role `source`, no root, so strict) a new source report whose one row declares a negative control printing `{"b": False}` against a value at emission of `{"a": True, "b": True}` with an empty `unreached: {}`, then the same report naming `unreached: {a}`, and prints whether the first draws an error carrying the word `control` and whether the second draws none. Re-run at the planning base it prints the value at emission; the first key moves with this card, the second must stay `True`.

#### What to do

1. In `tools/report_preflight.py`'s `negative_control_key_coverage_defect`, keep the subject's one literal dict on each side and at least two printed keys, and widen it from equal key sets to a non-empty control whose keys are a subset of the emission's (`bool(control_dict) and set(control_dict) <= set(emission_dict)`); its unreached keys are then every emission key absent from the control or equal in value to its value at emission. Keep the named-key parse and the `remaining` check, so `unreached: {}` names nothing, and keep the defect text's shape: "declared negative control never moved" followed by each key in backticks. A control holding a key the emission lacks, or an empty control, stays outside the subject. Update the docstring's subject sentence.
2. Make no change to `references/finding_guard.py`: `draft_errors` (new source reports, `_committed_history` exemption) and `_proxy_reading_errors` (the guard, `_active_at_head` exemption) already route through the function, so the history exemption carries over unchanged.
3. Add `StrictSubsetNegativeControlTests` to `tests/test_report_preflight.py` and `StrictSubsetNegativeControlGuardTests` to `tests/test_finding_guard.py`, each `@gate_scope(WHOLE_TREE_SCOPE)` over synthetic fixtures: a strict-subset control with no `unreached` clause is refused with the word `control`; the same with `unreached: {}` is refused; naming the uncovered key as `unreached: {a}` is admitted; a control holding an extra key stays outside the subject; the refused text at a committed path is admitted (a `root` for `draft_errors`, a commit for the guard). Drive the guard in-process with `run_guard_in_process`, so `references/finding_guard.py` stays at or above 91 %, and once as a real subprocess with the repository root filtered out of `PYTHONPATH`.
4. Keep `NegativeControlKeyCoverageTests` in `tests/test_falsifiable_card_contract.py` passing unchanged; it is listed in Scope because its module re-exports the reader, and it changes only if a re-export needs it.

Reuse: `grep -n "^def negative_control_key_coverage_defect\|^UNREACHED_KEYS_CLAUSE\|^def _literal_dicts\|negative_control_key_coverage_defects(text)" tools/report_preflight.py` → the rule and its callers; `grep -n "class ProspectiveNegativeControlTests\|class ProspectiveNegativeControlGuardTests\|def run_guard_in_process" tests/test_report_preflight.py tests/test_finding_guard.py` → the B-8 patterns to follow.

#### Scope
- Files: `tools/report_preflight.py`, `tests/test_report_preflight.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none
- `OP-05`'s `Area` names all but `tests/test_finding_guard_2.py`, the `_2` shard owned with its base module, which changes only if a moved name it uses needs re-pointing.
- Whole-tree readers this change reaches, run by name: tests.test_report_preflight, tests.test_finding_guard, tests.test_finding_guard_2, tests.test_falsifiable_card_contract, tests.test_report_content_contract, tests.test_report_content_contract_2, tests.test_report_content_contract_3, tests.test_lifecycle_gate_dispatch, tests.test_refusal_route_census, tests.test_skill_payload_budget.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile as T;sys.path.insert(0,'.');from tools import report_preflight as RP;N=chr(10);B=chr(124);Q=chr(96);A=chr(8594);bad=N.join(['# Operator findings','','## Findings','',B+' ID '+B+' Severity '+B+' Area '+B+' Finding '+B,B+'---'+B+'---'+B+'---'+B+'---'+B,B+' OP-01 '+B+' high '+B+' app '+B+' Gap '+B,'','## Expected effects','',B+' Finding '+B+' Observable '+B+' Read how '+B+' Value at emission '+B,B+'---'+B+'---'+B+'---'+B+'---'+B,B+' '+Q+'docs/audits/op.md#OP-01'+Q+' '+B+' x '+B+' '+Q+'python3 -c 1'+Q+' — proxy: keys; negative control: alt '+A+' {\"b\": False}; unreached: {} '+B+' {\"a\": True, \"b\": True} '+B,'','## Handoff','- Source: operator','- Scope: '+Q+'OP-01'+Q,'- State: '+Q+'reviewed'+Q,'- Evidence: '+Q+'abc'+Q,'- Next: '+Q+'/impl-guide docs/audits/op.md'+Q,'']);ok_doc=bad.replace('unreached: {}','unreached: {a}');errs_bad=RP.draft_errors(bad,artifact_path='docs/audits/op.md',role='source');errs_ok=RP.draft_errors(ok_doc,artifact_path='docs/audits/op.md',role='source');pref_bad=any(any(w=='control' for w in e.split()) for e in errs_bad);pref_ok=not any(any(w=='control' for w in e.split()) for e in errs_ok);print(pref_bad,pref_ok)"` prints `True True` at the round's result commit; the planning base prints `False True`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_report_preflight.StrictSubsetNegativeControlTests tests.test_finding_guard.StrictSubsetNegativeControlGuardTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=2)`.
- [ ] **Existing coverage tests kept.** reading: `python3 -m unittest tests.test_falsifiable_card_contract.NegativeControlKeyCoverageTests tests.test_report_preflight.ProspectiveNegativeControlTests tests.test_finding_guard.ProspectiveNegativeControlGuardTests 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **History exempt.** reading: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tools import report_preflight as RP;p='docs/audits/operator-findings-20260907-1003-round-13-package.md';t=P.Path(p).read_text(encoding='utf-8');w=lambda es:any('negative control never moved' in e for e in es);print(w(RP.draft_errors(t,artifact_path=p,role='source')),w(RP.draft_errors(t,artifact_path=p,role='source',root=P.Path('.'))))"` prints `True False` at the round's result commit, as at the planning base.
- [ ] **The guard over this repository.** reading: `python3 references/finding_guard.py check --root . --base HEAD` exits 0 at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** reading: `python3 -c "import pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=('tools/report_preflight.py',);print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"` prints one integer of at most 800 at the round's result commit; the planning base prints `[0]`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=['tests/test_report_preflight.py','tests/test_finding_guard.py','tests/test_finding_guard_2.py','tests/test_falsifiable_card_contract.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `740 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Coverage.** judgment: the run of record's `references/finding_guard.py` floor (91 %) and `tools/*` floor (83 %) hold.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A control whose keys equal the emission's reads exactly as at the base.
- A control holding a key the emission lacks, or an empty control, returns `None`.
- `unreached: {}` names no key, so every unreached key stays a defect.
- A report committed before this card lands is admitted by both enforcement points.
- The defect text keeps `declared negative control never moved` with each key in backticks, so `NegativeControlKeyCoverageTests` keeps its exact expected list.

#### Test scenarios
- **Unit:** dropping the "absent from the control" half leaves `{"b": False}` against `{"a": True, "b": True}` defect-free and reddens OP-05's first key and `StrictSubsetNegativeControlTests`.
- **Integration:** `finding_guard.py check` over a fresh repository holding the strict-subset report untracked exits non-zero with `control` in its output, and admits it once the row names `unreached: {a}`.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-6: `close-round --final`'s `## Post-close sequence` appends three post-verification steps — commit the verification report through the staged-role dispatcher, `round_close.py observe` then `resume`, and `wave_driver.py launch-outcome` with every collection plus `launch-verify/collect-final.json` — leaving `## Next command` and steps 1–5 as they are

**Source:** `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-06`
**Severity/Priority:** high
**Workstream:** E — post-verification handover steps
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 7,091 tests across 192 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `ba14631ae57183f6f7db96f218a117c48c4cb98c` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_wave_driver 133.7 s, tests.test_wave_driver_2 245.7 s, tests.test_wave_driver_routes 20.8 s

#### Context

The final close's handover stops at "Launch the verifier." (E-07), so coordinators re-derived `launch-outcome`'s flags five to nine times per cycle (`B-7 Entry 1`). `launch-outcome` requires `--source`, `--verification`, `--guide`, `--head`, `--model`, `--effort`, `--run-nonce`, `--target` and `--out`; `observe` requires `--ledger`, `--iter`, `--delivery-round`, `--phase`, `--guide`, `--round-cost`, `--gate`, `--terminator` and exactly one of `--progress` or `--progress-render`; `resume` requires `--guide`, `--verification` and `--ledger`. `PostCloseSequenceTests` pins five steps and four commands (base item 8). Tier `standard` (`## Triage notes`, choice 8).

#### Reading at guide time

`docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-06` — Read how: `python3 -c "import shlex,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tests import test_wave_driver_2 as TW2;c=TW2.CloseRoundTests('test_close_round_isolated_mode_carries_neither_shared_flag');c.setUp();N=chr(10);fl='--final';cr='close-round';hm='handover.md';u='utf-8';hd='## Post-close sequence';h2=N+'## ';ft='fence';lv='launch-verify';ob='observe';lo='launch-outcome';exec(N.join(['try:',' c.close_round(fl)',' txt=(c.run_dir/cr/hm).read_text(encoding=u)',' sec=txt.split(hd+N,1)[1].split(h2,1)[0]',' flat={w for t in MarkdownIt().parse(sec) if t.type==ft for w in shlex.split(t.content.strip())}',' print({lv}.issubset(flat),{ob}.issubset(flat),{lo}.issubset(flat))','finally:',' c.doCleanups()']))"` — from the toolkit root

Value at emission: `True False False` at `46df23bc`; target: `True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It borrows tests.test_wave_driver_2's `CloseRoundTests` fixture, runs `close-round --final` through `tools/wave_driver.py`, cuts the rendered `handover.md`'s `## Post-close sequence` and prints whether its fenced commands carry the words `launch-verify`, `observe` and `launch-outcome`. Re-run at the planning base it prints the value at emission; its first key must stay `True`, the other two move with this card.

#### What to do

1. In `tools/wave_driver.py`, extend the final close's `sequence` after "Launch the verifier." with three numbered steps: (6) "Commit the verification report." with one fenced command, `python3 <tools>/lifecycle_gate_dispatch.py --root <root> --path <verification report path> --execute --then-commit --message-file <verification commit message> --capture-base <verification capture base> --capture-output <verification capture.json>`; (7) "Observe the round and replay the chain; continue only when the target subset is empty." with two fenced commands, `python3 <tools>/round_close.py observe --root <root> --ledger <ledger> --iter <n> --delivery-round <round> --phase <phase> --guide <guide> --target-subset <each open target ref> --round-cost <cost> --progress-render --gate <gate> --terminator <terminator> --previous <previous observation snapshot>` and then `python3 <tools>/round_close.py resume --root <root> --guide <guide> --verification <verification report path> --ledger <ledger>`; (8) "Launch the closing outcome review." with one fenced command, `python3 <tools>/wave_driver.py launch-outcome --root <root> --guide <guide> --source <source report> --verification <verification report path> --head <verification commit> <every --collection step 5 hands launch-verify> --collection <step 5's --out>/collect-final.json --model <family alias> --effort <effort> --run-nonce <nonce> --target <clean checkout at the verification commit> --out <outcome directory>`. `<tools>` is the toolkit's tools directory step 5 already names; fill `--root`, `--guide` and the collections exactly as steps 1 and 5 fill them (`collection_parts`), and the `collect-final.json` directory from step 5's own `--out`; keep every other value a `<placeholder>`.
2. Leave `## Next command` and steps 1–5 byte for byte, and render no `## Post-close sequence` for a non-final close.
3. Update `PostCloseSequenceTests` in `tests/test_wave_driver_2.py` in place: eight numbered steps; eight fenced commands in order (`report-kit`, `report-author`, `report`, `launch-verify`, the dispatcher, `observe`, `resume`, `launch-outcome`); the dispatcher carrying `--path`, `--execute`, `--then-commit`, `--message-file`, `--capture-base` and `--capture-output`; `observe` and `resume` carrying their required flags; `launch-outcome` carrying every required flag, `report-kit`'s `--root`, `--guide` and collections, and `collect-final.json` under step 5's `--out`; and `test_a_final_close_that_failed_before_collect_still_hands_it_over` reading the eight subcommands. Delete or rename no test.

Reuse: `grep -n "OP-03: the whole post-close route\|Launch the verifier\|collection_parts\|REPORT_CAPTURE_OWNER" tools/wave_driver.py` → the sequence and its filled values; `grep -n "class PostCloseSequenceTests\|def assert_sequence\|def sections" tests/test_wave_driver_2.py` → the pinned assertions.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`
- New files: none
- Dependencies: none
- `OP-06`'s `Area` names `tools/wave_driver.py` and `tests/test_wave_driver_2.py`; `tests/test_wave_driver.py` is that shard's base module, owned with it (plan admission), and changes only if a handover text it pins needs it.
- Whole-tree readers this change reaches, run by name: tests.test_wave_driver, tests.test_wave_driver_2, tests.test_wave_driver_routes, tests.test_refusal_route_census, tests.test_lifecycle_path_census, tests.test_delivery_flow_e2e.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import shlex,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tests import test_wave_driver_2 as TW2;c=TW2.CloseRoundTests('test_close_round_isolated_mode_carries_neither_shared_flag');c.setUp();N=chr(10);fl='--final';cr='close-round';hm='handover.md';u='utf-8';hd='## Post-close sequence';h2=N+'## ';ft='fence';lv='launch-verify';ob='observe';lo='launch-outcome';exec(N.join(['try:',' c.close_round(fl)',' txt=(c.run_dir/cr/hm).read_text(encoding=u)',' sec=txt.split(hd+N,1)[1].split(h2,1)[0]',' flat={w for t in MarkdownIt().parse(sec) if t.type==ft for w in shlex.split(t.content.strip())}',' print({lv}.issubset(flat),{ob}.issubset(flat),{lo}.issubset(flat))','finally:',' c.doCleanups()']))"` prints `True True True` at the round's result commit; the planning base prints `True False False`.
- [ ] **The handed-over sequence.** reading: `python3 -c "import pathlib as P,shlex,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;from tests import test_wave_driver_2 as TW2;c=TW2.CloseRoundTests('test_close_round_isolated_mode_carries_neither_shared_flag');c.setUp();N=chr(10);fl='--final';cr='close-round';hm='handover.md';u='utf-8';hd='## Post-close sequence';h2=N+'## ';ft='fence';li='list_item_open';lo='launch-outcome';cf='collect-final.json';fx='--collection';need=('--root','--guide','--source','--verification','--head','--model','--effort','--run-nonce','--target','--out');exec(N.join(['try:',' c.close_round(fl)',' txt=(c.run_dir/cr/hm).read_text(encoding=u)',' sec=txt.split(hd+N,1)[1].split(h2,1)[0]',' toks=MarkdownIt().parse(sec)',' cmds=[shlex.split(t.content.strip()) for t in toks if t.type==ft]',' out=[w for w in cmds if w[2]==lo]',' miss=sorted(set(need)-set(out[0])) if out else None',' fin=any(a==fx and b.endswith(cf) for a,b in zip(out[0],out[0][1:])) if out else None',' print(sum(t.type==li for t in toks),[(P.Path(w[1]).name,w[2]) for w in cmds],miss,fin)','finally:',' c.doCleanups()']))"` prints `8`, then `[('round_close.py', 'report-kit'), ('round_close.py', 'report-author'), ('round_close.py', 'report'), ('wave_driver.py', 'launch-verify'), ('lifecycle_gate_dispatch.py', '--root'), ('round_close.py', 'observe'), ('round_close.py', 'resume'), ('wave_driver.py', 'launch-outcome')]`, then `[] True`, at the round's result commit; the planning base prints `5 [('round_close.py', 'report-kit'), ('round_close.py', 'report-author'), ('round_close.py', 'report'), ('wave_driver.py', 'launch-verify')] None None`.
- [ ] **Updated tests.** reading: `python3 -m unittest tests.test_wave_driver_2.PostCloseSequenceTests 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** reading: `python3 -c "import pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=('tools/wave_driver.py',);print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"` prints one integer of at most 2500 at the round's result commit; the planning base prints `[0]`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=['tests/test_wave_driver.py','tests/test_wave_driver_2.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `380 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Coverage.** judgment: the run of record's `tools/*` floor (83 %) holds.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- `## Next command` stays step 5's `launch-verify`, word for word.
- A non-final close writes no `## Post-close sequence`.
- A final close that failed before `collect` still hands over all eight steps, its heads as `<integrated head>` placeholders.
- `launch-outcome`'s collections equal `report-kit`'s plus `collect-final.json` under step 5's `--out`.

#### Test scenarios
- **Unit:** dropping step 8 reddens OP-06's third key, the "handed-over sequence" reading and the updated `PostCloseSequenceTests`.
- **Integration:** a final close rendered by the fixture hands over eight steps in order, each command carrying its required flags.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-7: `tools/report_kit.py`'s `generate` refuses, through `verify_collections_cover_runs`, a run directory whose declared or required-reading cards no passed `--collection` receipt covers, naming the missing cards and the `--collection <run-dir>/collect.json` route

**Source:** `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-07`
**Severity/Priority:** high
**Workstream:** F — report-kit collection coverage
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 7,091 tests across 192 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `ba14631ae57183f6f7db96f218a117c48c4cb98c` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_report_kit 1.2 s, tests.test_refusal_route_census 4.4 s, tests.test_delivery_flow_e2e 208.1 s, tests.test_attempt_context_identity_e2e 111.6 s, tests.test_attempt_identity_chain_e2e 96.7 s, tests.test_agy_delivery_e2e 91.6 s, tests.test_same_wave_redispatch_chain_e2e 86.5 s, tests.test_with_run_chain_e2e 54.0 s, tests.test_inner_redispatch 42.6 s

#### Context

In `ab-test-diagnosis` `v0.13.0` R1, passing only the final wave's `--collection` silently narrowed `card_ids` from six cards to three and produced a signer brief that `report-author --role signer` later refused (E-08): `generate` builds its predicted outcome map from the collections alone and never checks them against the run directories it was given. Tier `standard` (`## Triage notes`, choice 8).

#### Reading at guide time

`docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-07` — Read how: `python3 -c "import json,pathlib as P,sys,tempfile as T;sys.path.insert(0,'.');from tools import report_kit as RK,round_close as RC;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name);g=d/'g.md';g.write_text('# Guide'+N+'### IMPL-1: a'+N+'### IMPL-2: b'+N,encoding='utf-8');r1=d/'w1';r1.mkdir();(r1/'launch-input.json').write_text(json.dumps({'agents':[{'cards':['IMPL-1']}]}),encoding='utf-8');r2=d/'w2';r2.mkdir();(r2/'launch-input.json').write_text(json.dumps({'agents':[{'cards':['IMPL-2']}]}),encoding='utf-8');c2=r2/'collect.json';c2.write_text(json.dumps({'receipts':[{'cards':['IMPL-2'],'terminal_state':'complete'}]}),encoding='utf-8');refused=False;fn=getattr(RK,'verify_collections_cover_runs',None);exec(N.join(['if callable(fn):',' try:','  fn(d,g,[r1,r2],[c2],None)',' except RC.RoundCloseError:','  refused=True']));td.cleanup();print(callable(fn),refused)"` — from the toolkit root

Value at emission: `False False` at `46df23bc`; target: `True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It writes a two-card guide, two run directories whose `launch-input.json` declare `IMPL-1` and `IMPL-2`, and only wave 2's `collect.json`, then prints whether `tools/report_kit.py` exports a callable `verify_collections_cover_runs` and whether calling it raises `RoundCloseError`. Re-run at the planning base it prints the value at emission; both keys move with this card.

#### What to do

1. Add the public `verify_collections_cover_runs(root: Path, guide_path: Path, run_paths: Sequence[Path], collection_paths: Sequence[Path], attempt_context_cards: set[str] | None) -> None` to `tools/report_kit.py`. Expected cards are each run's `launch-input.json` `agents[*].cards` and its `close-round/required-readings.json` `card` refs, kept only when they name a card of the guide at `guide_path` (`round_close.CARD_HEADING`) and, when `attempt_context_cards` is given, one it holds (`round_close.canonical_ref`); covered cards are the `cards` of every receipt in the passed collections, in any terminal state. Compare both sides in one normal form — launch inputs carry bare `IMPL-n`, required readings `guide#IMPL-n`. A missing input file contributes nothing. Raise `round_close.RoundCloseError` naming the missing cards in guide order and the route to pass every wave's `--collection <run-dir>/collect.json`, ending with `next_step(KIT_COMMAND)` as every kit refusal does.
2. Call it in `generate` once `collection_paths` and `attempt_context_cards` are known and before the predicted map narrows `card_ids`, so a kit with an omitted wave writes no file.
3. Add `CollectionCoverageTests` to `tests/test_report_kit.py`: wave 1's card omitted from the collections refuses and names it, and `generate` writes no kit file; every wave's collection passed is admitted; a required-readings card no collection covers refuses; an attempt context excluding the uncovered card admits; run directories without `launch-input.json` or without `agents` keep today's behaviour. Assert the refusal and the card IDs it names, never its English wording (`CLAUDE.md` → `## Gotchas`, anti-bloat rule). Keep every existing test passing unchanged.

Reuse: `grep -n "^def generate\|launch-input.json\|required-readings.json\|attempt_context_cards\|predicted\[" tools/report_kit.py` → the inputs `generate` already reads; `grep -n "^def canonical_ref\|^CARD_HEADING" tools/round_close.py` → the normal forms; `grep -n "class ReportKitRefusalRouteTests" tests/test_report_kit.py` → the route contract.

#### Scope
- Files: `tools/report_kit.py`, `tests/test_report_kit.py`
- New files: none
- Dependencies: none
- `OP-07`'s `Area` names both files.
- Whole-tree readers this change reaches, run by name: tests.test_report_kit, tests.test_refusal_route_census, tests.test_admission_parity_census, tests.test_delivery_flow_e2e, tests.test_attempt_context_identity_e2e, tests.test_attempt_identity_chain_e2e, tests.test_agy_delivery_e2e, tests.test_same_wave_redispatch_chain_e2e, tests.test_with_run_chain_e2e, tests.test_inner_redispatch.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import json,pathlib as P,sys,tempfile as T;sys.path.insert(0,'.');from tools import report_kit as RK,round_close as RC;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name);g=d/'g.md';g.write_text('# Guide'+N+'### IMPL-1: a'+N+'### IMPL-2: b'+N,encoding='utf-8');r1=d/'w1';r1.mkdir();(r1/'launch-input.json').write_text(json.dumps({'agents':[{'cards':['IMPL-1']}]}),encoding='utf-8');r2=d/'w2';r2.mkdir();(r2/'launch-input.json').write_text(json.dumps({'agents':[{'cards':['IMPL-2']}]}),encoding='utf-8');c2=r2/'collect.json';c2.write_text(json.dumps({'receipts':[{'cards':['IMPL-2'],'terminal_state':'complete'}]}),encoding='utf-8');refused=False;fn=getattr(RK,'verify_collections_cover_runs',None);exec(N.join(['if callable(fn):',' try:','  fn(d,g,[r1,r2],[c2],None)',' except RC.RoundCloseError:','  refused=True']));td.cleanup();print(callable(fn),refused)"` prints `True True` at the round's result commit; the planning base prints `False False`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_report_kit.CollectionCoverageTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Existing tests and routes.** reading: `python3 -m unittest tests.test_report_kit tests.test_refusal_route_census 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** reading: `python3 -c "import pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=('tools/report_kit.py',);print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"` prints one integer of at most 3000 at the round's result commit; the planning base prints `[0]`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=['tests/test_report_kit.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `22 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **End-to-end report kits.** judgment: tests.test_delivery_flow_e2e, tests.test_attempt_context_identity_e2e, tests.test_attempt_identity_chain_e2e, tests.test_agy_delivery_e2e, tests.test_same_wave_redispatch_chain_e2e, tests.test_with_run_chain_e2e and tests.test_inner_redispatch pass in the round's integrated whole-tree run.
- [ ] **Coverage.** judgment: the run of record's `tools/*` floor (83 %) holds.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A run directory without `launch-input.json`, or whose launch input carries no `agents`, adds no expected card.
- A card outside the guide or outside the attempt context is never expected.
- A receipt in any terminal state covers its cards.
- The refusal writes no kit file.
- `IMPL-1` from a launch input and `docs/…#IMPL-1` from required readings are the same expected card.

#### Test scenarios
- **Unit:** removing the call from `generate` keeps OP-07's reading `True True` but lets a kit with an omitted wave write its brief, reddening `CollectionCoverageTests`' `generate` case.
- **Integration:** OP-07's two-wave fixture refuses naming `IMPL-1` and is admitted once wave 1's collection is passed.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-8: `_external_writer_tmpdir` gives each worktree its own `plumbrule-writer/<16 hex digits of the toplevel's SHA-256>` directory, and the integrator brief states that `REMEASUREMENT=PASS` after an executor-declared `FAILED` card needs an `Exit` 0 `test` row for each such card

**Source:** `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-08`
**Severity/Priority:** medium
**Workstream:** G — per-worktree writer TMPDIR and the PASS clause
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 7,091 tests across 192 modules, 0 failed, `tools/plumbrule-env python3 tools/concurrent_test_run.py`, measured at `ba14631ae57183f6f7db96f218a117c48c4cb98c` (the planning base) on this host by the coordinator; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines, retained only to size the run. modules: tests.test_writer_checks 9.2 s, tests.test_workflow_codex 118.1 s, tests.test_delegated_pipeline_integrity 4.4 s, tests.test_workflow_codex_reports 7.1 s

#### Context

Two B-8 review residues (E-09): `_external_writer_tmpdir(toplevel)` returns one flat `<temp>/plumbrule-writer` for every worktree, so parallel writers share temporary files; and the integrator brief ties `REMEASUREMENT=PASS` to re-run checks without saying what `cleared()` requires for a `FAILED` card — a `test` row at `Exit` 0 for each such card, and no non-zero `Exit`. Tier `standard` (`## Triage notes`, choice 8).

#### Reading at guide time

`docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-08` — Read how: `python3 -c "import pathlib as P,sys,tempfile as T;sys.path.insert(0,'.');from tools import writer_checks as WC;td=T.TemporaryDirectory();base=P.Path(td.name).resolve();a=base/'repo-a';b=base/'repo-b';a.mkdir();b.mkdir();ta=WC._external_writer_tmpdir(a);tb=WC._external_writer_tmpdir(b);distinct=ta is not None and tb is not None and ta!=tb;td.cleanup();print(distinct)"` — from the toolkit root

Value at emission: `False` at `46df23bc`; target: `True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It calls `tools/writer_checks.py`'s `_external_writer_tmpdir` for two distinct directories and prints whether both return a directory and the two differ. Re-run at the planning base it prints the value at emission: both return the one shared `<temp>/plumbrule-writer`.

#### What to do

1. In `tools/writer_checks.py`'s `_external_writer_tmpdir(toplevel)`, use `Path(tempfile.gettempdir()) / "plumbrule-writer" / hashlib.sha256(str(toplevel).encode()).hexdigest()[:16]`, keeping the `mkdir`, `resolve`, inside-toplevel refusal, writability probe and their `None` fallbacks as they are.
2. In `tools/workflow_codex.py`'s integrator brief, append one sentence right after "A `blocked` executor or the FAIL line starts the fix stage; a passing `FAILED` card does not.": `REMEASUREMENT=PASS` after an executor-declared `FAILED` card is legal only when `.integration.md` records a `test` row with `Exit` 0 for each such card and no row with a non-zero `Exit`; otherwise end with `REMEASUREMENT=FAIL` — the rule `cleared()` applies. Keep both pinned sentences and their order byte for byte (base item 8).
3. Update `ExternalWriterTmpdirTests.test_prefers_a_writable_temp_directory_outside_the_repository` in `tests/test_writer_checks.py` in place for the per-worktree path, and add `PerWorktreeWriterTmpdirTests` there (two distinct toplevels give distinct directories; one toplevel twice gives one directory; the directory's name is the first 16 hex digits of the toplevel's SHA-256) and `RemeasurementPassClauseTests` to `tests/test_workflow_codex.py` (the rendered integrator brief carries the clause as one sentence after the pinned pair, compared with `assertEqual`).

Reuse: `grep -n "^def _external_writer_tmpdir\|^def _git_toplevel\|^def run_check" tools/writer_checks.py` → the one helper; `grep -n "^def cleared\|a passing .FAILED. card does not" tools/workflow_codex.py` → the rule and the anchor sentence; `grep -n "class ExternalWriterTmpdirTests\|class CleanRemeasurementFixSkipTests" tests/test_writer_checks.py tests/test_workflow_codex.py` → the fixtures to build on.

#### Scope
- Files: `tools/writer_checks.py`, `tools/workflow_codex.py`, `tests/test_writer_checks.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none
- `OP-08`'s `Area` names all four.
- Whole-tree readers this change reaches, run by name: tests.test_writer_checks, tests.test_workflow_codex, tests.test_delegated_pipeline_integrity, tests.test_workflow_codex_reports, tests.test_direct_runner_e2e, tests.test_lifecycle_path_census.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P,sys,tempfile as T;sys.path.insert(0,'.');from tools import writer_checks as WC;td=T.TemporaryDirectory();base=P.Path(td.name).resolve();a=base/'repo-a';b=base/'repo-b';a.mkdir();b.mkdir();ta=WC._external_writer_tmpdir(a);tb=WC._external_writer_tmpdir(b);distinct=ta is not None and tb is not None and ta!=tb;td.cleanup();print(distinct)"` prints `True` at the round's result commit; the planning base prints `False`.
- [ ] **Per-worktree name.** reading: `python3 -c "import hashlib,pathlib as P,sys,tempfile as T;sys.path.insert(0,'.');from tools import writer_checks as WC;td=T.TemporaryDirectory();a=P.Path(td.name).resolve()/'repo-a';a.mkdir();t=WC._external_writer_tmpdir(a);h=hashlib.sha256(str(a).encode()).hexdigest()[:16];td.cleanup();print(t is not None and t.name==h and t.parent.name=='plumbrule-writer')"` prints `True` at the round's result commit; the planning base prints `False`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_writer_checks.PerWorktreeWriterTmpdirTests tests.test_workflow_codex.RemeasurementPassClauseTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=2)`.
- [ ] **Pinned sentences kept.** reading: `python3 -m unittest tests.test_workflow_codex.CleanRemeasurementFixSkipTests tests.test_delegated_pipeline_integrity 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Inside its budget.** reading: `python3 -c "import pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=('tools/writer_checks.py','tools/workflow_codex.py');print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in fs])"` prints two integers, at most 300 and at most 400, at the round's result commit; the planning base prints `[0, 0]`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='ba14631ae57183f6f7db96f218a117c48c4cb98c';fs=['tests/test_writer_checks.py','tests/test_workflow_codex.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `143 0` at the round's result commit, as at the planning base.
- [ ] **Lane census unchanged.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests import artifact_layout as A;print(A.unplaced_modules(Path('.')))"` prints `[]` at the round's result commit, as at the planning base.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- Two distinct toplevels map to two directories; one toplevel maps to one directory every time.
- An unwritable temp root, or one inside the toplevel, still falls back to the in-worktree scratch, and no scratch to no override.
- The two pinned integrator sentences keep their bytes and order, and `cleared()` is unchanged.
- The clause appears once in the rendered brief.

#### Test scenarios
- **Unit:** hashing a constant instead of the toplevel makes two worktrees share a directory and reddens OP-08 and `PerWorktreeWriterTmpdirTests`.
- **Integration:** a delegated wave's rendered integrator brief carries the clause once, right after the pinned pair.

#### Dependencies
- Blocked by: IMPL-1
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| An `import_cycles` section of the review facts packet: sorted strongly connected components over resolved tracked imports | IMPL-3 | `tools/review_facts.py` | IMPL-4 (both full reviews route it to C1); every later full review |
| A `## Root-cause clusters` report table that orders systemic roots before their `CR-nn` symptoms | IMPL-4 | `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md` (report templates) | full-review synthesis; later `/impl-guide` runs over those reports |

IMPL-3 creates its section before IMPL-4 routes it, inside one agent.

## Execution plan

**Internal redispatch limit:** 1

**Routing receipt:** executor act `docs/audits/operator-decisions-20261210-0815-b9-codex-delegation.md#X-12` — cycle invocation `claude-code:93bdd680-c7fc-4365-8201-c6f1f958769b`, execution runtime `codex`, delegation scope `economy+standard`, status `approved` — routes both waves to Codex Luna; no card is `high`, so no native writer runs.

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, and a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Each agent runs its cards at one tier; tier is an agent property and adds no wave boundary.

Both waves are delegated: every agent runs through the Claude Workflow delegated pipeline on Codex Luna, the newest Luna release the live catalogue offers, at the effort `standard` calibrates to, and its `integrator` and `fix` Claude stages run at the card's own tier pair. Each wave is one run of one executor, so no run mixes native and delegated writers.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: orchestration-code headroom** — IMPL-1 — files: `references/finding_guard.py`, `tools/round_close.py`, `tools/probe_runner.py`, `tools/skill_payload_budget.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: review-window headroom** — IMPL-2 — files: `references/review-areas.md`, `references/review-lifecycle.md`, `references/runtime-execution.md`, `CLAUDE.md` — complexity: M — reasoning: standard

### Guide execution wave 2 (parallel; after wave 1)
- Relation forced by: dependency — IMPL-3, IMPL-5, IMPL-6, IMPL-7 and IMPL-8 need IMPL-1's orchestration-code headroom and IMPL-4 needs IMPL-2's `review` window (B-01 and B-02: reclaim first); a card's edit moves a value recorded elsewhere — IMPL-2's trims move the context figures the integration owner re-records at this boundary, before wave 2 prepares
- **Agent 3 — Workstream C: import cycles and root-cause clusters** — IMPL-3, IMPL-4 — files: `tools/review_facts.py`, `tests/test_review_facts.py`, `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, `tests/test_lightweight_contract.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: strict-subset negative controls** — IMPL-5 — files: `tools/report_preflight.py`, `tests/test_report_preflight.py`, `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_falsifiable_card_contract.py` — complexity: S — reasoning: standard
- **Agent 5 — Workstream E: post-verification handover steps** — IMPL-6 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py` — complexity: S — reasoning: standard
- **Agent 6 — Workstream F: report-kit collection coverage** — IMPL-7 — files: `tools/report_kit.py`, `tests/test_report_kit.py` — complexity: S — reasoning: standard
- **Agent 7 — Workstream G: per-worktree writer TMPDIR and the PASS clause** — IMPL-8 — files: `tools/writer_checks.py`, `tools/workflow_codex.py`, `tests/test_writer_checks.py`, `tests/test_workflow_codex.py` — complexity: S — reasoning: standard

**Wave relations, derived pair by pair.** File ownership: each wave's file sets are disjoint, every `_2` shard sits with its base module (`with_test_shards`), and no path is owned in both waves, so ownership forces no order. Dependencies, declared on both sides: IMPL-1 blocks IMPL-3, IMPL-5, IMPL-6, IMPL-7 and IMPL-8 (2,441 B of code room cannot hold 8,012 B of growth); IMPL-2 blocks IMPL-4 (21 B of window at the base); IMPL-3 blocks IMPL-4 (the facts paragraph names IMPL-3's key), inside one agent. Relation 1 (a measurement over a sibling's bytes): inside wave 1, IMPL-2 changes no Python under `tools/` or `references/` and IMPL-1 no Markdown, so neither measures a concurrent sibling's bytes; inside wave 2, IMPL-4's window reading reads only its own file and wave 1's references, and every budget reading reads only its own card's files; across waves, IMPL-1's and IMPL-2's at-target readings are read at the result commit over bytes wave 2 also adds, and B-01 and B-02 put those measuring cards first, so the relation is discharged by the per-card budget readings that keep wave 2 inside `## Code budget` and `## Context budget`. Relation 2 (extending a sibling's artifact): no card creates a lifecycle artifact. Relation 3 (a value recorded elsewhere), derived by running each reader (base items 4–8): IMPL-2's trims move the context figures — re-recorded at the wave-1 boundary by the integration owner, because wave 1's close reaches tests.test_skill_behaviour and tests.test_context_budget_rerecord through IMPL-1's paths; IMPL-4's growth moves them again — re-recorded by the final close's `context` step; the packet's key set (IMPL-3) and both facts paragraphs (IMPL-4) are one value under `ReviewFactsWiringContractTests`, so they share Agent 3 rather than ordered waves, which would leave the intermediate close red; `SECTIONS` and `EMPTY` move with IMPL-3, `PostCloseSequenceTests` with IMPL-6 and the pinned writer path with IMPL-8, each in its own card's file; IMPL-1, IMPL-5 and IMPL-7 move no recorded value (the five pinned prose sites stay; no test asserts the subset case and committed reports are exempt; no report-kit fixture declares `agents`). Relation 4 (a post-removal subject): no card removes a path. Claims: no two Definitions of Done are mutually unsatisfiable — IMPL-1's at most 4,290,000 B and wave 2's growth fit by `## Code budget`, IMPL-2's at most 190,500 B and IMPL-4's growth fit by `## Context budget`, and IMPL-3's and IMPL-4's wiring claim holds only jointly, inside one agent.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|-------|--------|-------|------------|-----------|---------------|---------------|--------------------|-----------|-----------|-----------|
| 1 | 2 | 2 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b9` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 5 | 6 | M | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills-b9` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lane cells are this repository's declaration (`references/gate-depth.md`, `tools/gate_depth.py`): no gate point defaults to a shallower depth, and no recall comparison has admitted a `fast` or `wave` selection, so both read `full`.

**Worker targeted commands.** A worker runs its card's own readings, each in its own invocation and each test module in its own process, plus the modules its Scope names by name and `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` over its files. A delegated writer runs them through `writer_checks.py` and reports a check its sandbox refuses under `Pending integration checks`, verbatim; the integrator re-runs those outside the sandbox.

**Not in a worker:** the whole suite; `python3 tools/context_budget_rerecord.py apply` in any form; a change to the orchestration-code cap, `TARGET_BYTES` or any context-budget ceiling; `./install.sh`; any change to `version.txt`, `CHANGELOG.md` or the `CLAUDE.md` `- Version:` line; any other repository, the consumers and other worktrees included; a real `codex`, `claude` or `agy` (the test modules' fake executors stand in); `rm -rf` on an unguarded shell variable; any push or remote call.

**Environment.** Run every reading from the repository root through `tools/plumbrule-env` (or with `PYTHONPATH` and `VIRTUAL_ENV` unset and `/Users/botmateusz/.claude/skills-runtime/bin` then `/opt/homebrew/bin` first on `PATH`), so `python3` is the skills-runtime interpreter, `shellcheck` resolves, and `node` is the host default.

**Runs and integration.** The coordinator names the records root and run IDs at `prepare`; this guide fixes none.
- Each wave is prepared with `--cards` naming exactly its cards and `--executor-choice docs/audits/operator-decisions-20261210-0815-b9-codex-delegation.md#X-12 --cycle-invocation claude-code:93bdd680-c7fc-4365-8201-c6f1f958769b --orchestrator-runtime claude-code`. A `prepare` under another session id refuses `EXECUTOR_INVOCATION_MISMATCH`; the coordinator then needs a fresh executor act, or prepares those agents natively at their tier. Run each delegated wave's `executor_runner` (`workflow_codex.py run-wave --run-dir <run_dir>`) as a background shell command first, then launch the script it renders with Workflow args `{"launchedAt": <epoch milliseconds>}`. Run `tools/claude_models.py refresh` before each `prepare`, `report-kit`, `launch-verify` and `launch-outcome`.
- Wave 1 closes with `close-round 1 <run>`, then the integration owner's wave-1 re-record and a rerun of `close-round 1` with the three integration pairs (`## Open at planning`); wave 2 prepares only on that re-recorded, closed head.
- The final integration owns, in order: integrating wave 2's writers; `close-round 2 <run> --final` with `--collection` for wave 1's `collect.json` and the wave-1 re-record's three `--integration-path`/`--integration-repair` pairs, whose `context` step re-records the figures IMPL-4 moves and whose `commit` step lands them; `python3 tools/context_budget_rerecord.py check` and `python3 tools/skill_payload_budget.py` over the integrated tree, with every cap and ceiling unchanged and the package total read once; the round's integrated whole-tree run, once, at the final integration commit, under the host gate lock on a quiet host with the host's default `node`; and `CLAUDE.md`'s published quality block. Then follow the close's `handover.md` `## Post-close sequence` (`## Open at planning` names which module renders it).
- The protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. At the closing verification-chain head, the owner of the source report re-runs the eight readings, and Business-verify reads the Goal doc's BC-1 to BC-12.

## Handoff
- Source: `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md`
- Scope: `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-01`, `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-02`, `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-03`, `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-04`, `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-05`, `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-06`, `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-07`, `docs/audits/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics.md#OP-08`
- State: `planned`
- Evidence: `uncommitted`; planned at `ba14631ae57183f6f7db96f218a117c48c4cb98c`, where every planning reading ran
- Next: `/start-impl docs/impl-guides/operator-findings-20261210-0805-b9-headroom-root-cause-and-cycle-ergonomics-impl-guide-20261210-0820.md`
