# Implementation guide — Package B-5: the six guide-content readers back in the staged gate and a modification reader that reads a parenthetical locator as a citation, a protected-role preflight that refuses a hidden or missing admission, report-kit placeholders instead of pre-answered identity values, close-round integration inputs refused before any step, and non-blocking `low` friction queued as `backlog-intake` (OP-01..OP-05)

**Toolkit version:** 16.12.79
**Source:** `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md`
**Generated:** 2026-12-09 08:45:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy-impl-guide-20261209-0845-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy-impl-guide-20261209-0845.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261209-0845.md`
**Acceptance sweep:** none

## Subject history and triage

- **Lineage.** The source is the operator's Package B-5 of 2026-12-09, promoted from the committed specification `docs/specs/b5-guardian-fixes-staged-scope-and-policy-20261209-0825.md` (E-01) with every decision final (`G-DECISION` cleared). One line per prior cycle that named a subject:
  - OP-01 (T1, the six readers' gate class): Package B-3's `docs/impl-guides/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics-impl-guide-20261208-1450.md#IMPL-1` (commit `73c4269b`) moved them to `whole-tree` while carding a different subject, staged-gate speed, and closed `verified` — the origin of this defect, not an attempt on it. No card restored them: not attempted. B-3's session learnings recorded the defective-subject rule as Entry 4; learnings are evidence-only and card nothing: not attempted.
  - OP-01 (T2, the modification reader): `docs/audits/operator-findings-20260908-0227-round-17-package.md#OP-03` created the reader, `docs/audits/operator-findings-20260908-0614-round-19-package.md#OP-02` added the cite and do-not-touch relations, `docs/audits/operator-findings-20260908-0802-round-20-package.md#OP-01` admitted the emphasised negation; each closed — converged. No card addressed a parenthetical locator: not attempted.
  - OP-02: `docs/audits/pragmatic-review-report-v146.md#CR-01` (the class's prior fix, relation c) closed `landed` (`docs/audits/operator-decisions-20261129-2003-v147-landed.md`) — converged. Guardian's `v169 CR-01` (`c341ef19`) is a review on the parked `guardian/preflight-admission-20261209` branch that no guide carded: not attempted.
  - OP-03 and OP-04: Guardian's `v168` cycle carded both on the parked `guardian/reportkit-prevhead-20261209` branch — `IMPL-1` (`v168 CR-01`) and `IMPL-2` (`v168 CR-02`) of `docs/impl-guides/pragmatic-review-report-v168-impl-guide-20261209-0314.md` — and executed them (`09307d6b`, `7d4d8b57`); no report recorded an outcome, because the round stopped at its whole-tree gate on T2 over its own guide (6,882 of 6,883, E-03), a defect of the toolkit rather than of either subject. Counted conservatively as one attempt each, blocked by the toolkit: **attempted = 1** for OP-03 and for OP-04.
  - OP-05: no guide carded a triage path for non-blocking friction. The guardian-mode cycle (`docs/audits/operator-findings-20261126-0005-guardian-mode.md`) and the toolkit-repair cycle (`docs/audits/operator-findings-20261203-1439-toolkit-repair.md`) built the route this card refines and named other subjects: not attempted.

  No subject reaches three attempted cycles, and none has two attempted cycles that each ended with a fresh finding, so the convergence gate does not fire.
- **Paperwork gate.** Every prior cycle above changed a tool, test or skill file (B-3 `73c4269b`, the round-17/19/20 reader commits, Guardian's `09307d6b` and `7d4d8b57`), so no subject has a paperwork run: zero.
- **Triage.** All five findings clear the `low` floor and each becomes one card. No rejection, `landed` row or recurrence `Source` ref is proposed, and no card needs an operator decision: every boundary is decided in the source (B-01..B-06). `docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-02` and `#OP-04`, still open, concern guardian start-up and the Codex route, not triage, so they are not re-cited and stay open in their own report.
- **Guardian's lifecycle reports stay off this branch.** By the specification's out-of-scope note, `docs/audits/pragmatic-review-report-v168.md` and `docs/audits/pragmatic-review-report-v169.md` are not merged here; their proven code is ported through this source, and every ported reference to them names this branch's source ref instead (IMPL-3, IMPL-4).

## Planning base and evidence

- **Base.** `3093d90651c9dd4c38d94e6e8028669c01b0b46f` on `claude/b5-guardian-fixes-staged-scope-and-policy-20261209`, `version.txt` `16.12.79`. It is the source's read commit `1af64b758ad728262264e4aa03a7c411dcc5b480` plus the source report alone (`git diff --name-only 1af64b75 3093d906` names one file), on top of Package B-4's terminal `1f28aa78`.
- **Environment.** Every reading ran from the repository root through `tools/plumbrule-env`: `PYTHONPATH` and `VIRTUAL_ENV` unset, `/Users/botmateusz/.claude/skills-runtime/bin` then `/opt/homebrew/bin` first on `PATH`, `python3` the skills-runtime interpreter.
- **Source cells.** Each card copies its finding's `Read how` and `Value at emission` cells byte for byte. SHA-256 of each command followed by one newline: OP-01 `f0a5f1b8ea17387bddd45331b48663d94499814984e7e9482f80d80493901f3f`, OP-02 `e71496217db1c6d60f95dc33c944ea7dc08411d4f8183e3e57ca23c8ed302b79`, OP-03 `94fa84e26a6bd7f86092f29fa30096aa18747442876770c89ce6be945445c84b`, OP-04 `7b22f733cf34901d7df083ec6f75dad7ce85a6a3b491328e9fe86c8b8ea1d183`, OP-05 `0cae896ccda5be234a43628d58c9e3dcd07325ef42d702f99c655e17a8e91ccf`.

### What the base reads

1. **The five source readings** each exit 0 at the base and print their value at emission unchanged: `0 False True`, `False False`, `True True True`, `False True False False` and `False False`.
2. **The cards' own readings** (their Definitions of Done) print at the base: IMPL-1 `FAILED (errors=5)` for its new tests, `False 1` for the rule's word, `[]` for the moved declarations, `OK (skipped=1)` for the censuses and `346 0` for its kept tests; IMPL-2 `FAILED (errors=1)`, `OK` for its three modules (281 tests), `4 0` for the `draft_errors` calls and `281 0`; IMPL-3 `OK` for its module, `FAILED (errors=1)` for its new test, `[] [] []` for the seed and `21 0`; IMPL-4 `FAILED (errors=1)`, `[] [] []`, `OK` for B-4's two script tests, `OK` for the chains and the census (54 tests) and `408 0`; IMPL-5 `OK` for its module, `FAILED (errors=1)` for its new tests, `OK` for the readers of the two files (150 tests), `True (239909, 'impl-verify') True True` for its budgets and `158 0`. Each `FAILED (errors=n)` is a test name that does not exist yet.
3. **The two Guardian ports apply.** `tools/report_kit.py` and `tests/test_report_kit.py` are byte-identical between `09307d6b^` and the base, and `git diff 09307d6b^ 09307d6b | git apply --check` exits 0. `git diff 7d4d8b57^ 7d4d8b57 | git apply --check` exits 0 with offsets only (`tools/wave_driver.py` hunks at +36, +36, +54 and +56 lines; `tests/test_wave_driver_2.py` +70; `tests/test_with_run_chain_e2e.py` −5); `tests/test_consumer_chain_e2e.py` is byte-identical between `7d4d8b57^` and the base. No hunk touches B-4's `VERIFY_SCRIPT_NAME`, `OUTCOME_SCRIPT_NAME`, `render_judgment_script`, the two `*.workflow.js` writes or the caller-prefixed gap wrappers. Guardian's `v169` branch carries a review and no code, so OP-02 is built from its recommendation.
4. **Class-history seeds.** Guardian's two censuses, run over the files of a given commit, report: at Guardian's seed `95db4774858fb541bc3d0afe852582730a67e331`, `tools/report_kit.py:122`, `:129`, `:157` and `tools/wave_driver.py:4578`, `:7083`; at the planning base, `tools/report_kit.py:122`, `:129`, `:157` and `tools/wave_driver.py:4614`, `:7137` (`def close(` and `def close_round(`); after Guardian's fixes, none. `95db4774` is present in this repository's object store but is no ancestor of the base (`git merge-base --is-ancestor` exits 1): it lives only on the parked Guardian branch, so a seed naming it stops resolving the day that branch is pruned. `tests.test_class_history` replays every seed against the current tree with the seed's paths overlaid.
5. **The receipt-role census.** Simulated in memory with OP-01's six declarations flipped (`tests.test_round_evidence.receipt_role_census` over the edited module source), the census classifies none of the six tests (they read guides through `tracked_guide_additions`, which it skips) and still needs both `RECEIPT_ROLE_EXEMPTIONS` entries of `tests/test_runtime_execution_contract.py` (`ExecutionPlanTierTests`, `ManagedProbeWorkspaceContractTests`), so the flip moves no recorded entry.
6. **Context budgets.** `references/guardian-mode.md` sits on `review-cycle`'s mandatory path (215,496 B) and `toolkit-repair/SKILL.md` on `toolkit-repair`'s (21,204 B), both in the `delivery` family, whose recorded maximum is `impl-verify` at 239,909 B under a 266,000 B ceiling. Grown by 2,000 B each in a snapshot of the base's measurement inputs, `tools/context_budget_rerecord.py`'s own `measure` moves only those two skills' bytes: every family maximum and the mandated delivery round (871,837 B and 424,499 B) stay as recorded, so OP-05's edit owes no context re-record. No other card changes a `SKILL.md` or a `references/*.md` file. `python3 tools/context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`.
7. **Skill and code budgets.** `python3 tools/skill_payload_budget.py` exits 0 with no `headroom:` line: largest `impl-verify` 46,173 B (above the 45,455 B floor the live re-derivation needs), `toolkit-repair` 12,608 B, against the 48,000 B target. Orchestration code (`tools/**/*.py` and `references/**/*.py`) is 4,270,343 B against the 4,324,000 B cap (53,657 B of room).
8. **A pinned legacy fingerprint.** `tests/test_artifact_roots.py` pins `toolkit-repair/SKILL.md`'s legacy-path records as `EXPECTED_LEGACY_EXAMPLE_FINGERPRINTS` (8 records); a record is a line holding `docs/audits` or `docs/impl-guides` with its neighbouring non-blank lines. `references/guardian-mode.md` is no skill and is not fingerprinted. Only `tests/test_toolkit_repair_contract.py` reads `references/guardian-mode.md` by path: its §8 reader needs items 1, 2 and 3 each to name `toolkit-repair`, and a mutation test removes item 3's ", which is `toolkit-repair`'s hand-back" and expects item 3 alone named.
9. **The probe.** In a scratch shared clone of the base under the ignored `.plumbrule/tmp.noindex/evidence/`, IMPL-2's three edits as the `v169 CR-01` recommendation states them, Guardian's `09307d6b` and Guardian's `7d4d8b57` were applied together and `python3 tools/concurrent_test_run.py` printed `Ran 6912 tests in 462.7s across 190 modules (2 failed)`: the 6,906 base tests plus Guardian's six, and exactly the two exact-list assertions IMPL-2 step 4 brings to the new list (`CardCellReaderPreflightTests.test_the_preflight_cli_runs_the_readers_in_script_mode` and `MechanicalReportDraftTests.test_a_repair_recommendation_is_refused_unless_it_equals_admission`), each now reading its existing refusal followed by the admission refusal. Every other module passed — the two chains, tests.test_refusal_route_census (no recorded entry moved), tests.test_class_history (Guardian's seeds replay while `95db4774` is in the object store), tests.test_agy_delivery_e2e and every module that calls the `preflight` subcommand. In that clone OP-02's, OP-03's and OP-04's readings print `True True`, `False False False` and `True True True True`; with both seeds re-seeded on the base at the sites of item 4, tests.test_class_history passes and the two seed readings print what IMPL-3's and IMPL-4's Definitions of Done state; orchestration code reads 4,272,832 B (+2,489 B, 51,168 B of room). The clone is scratch: no byte of it reaches the branch.
10. **Whole-tree baseline.** The planner's run of `python3 tools/concurrent_test_run.py` at the base, outside the agent shell's sandbox, printed `Ran 6906 tests in 676.8s across 190 modules (0 failed)`, an empty `Failing records:` set and `LANE modules=11 differential=0 held=0 stale=0 flaky=0`, exit 0; its 190 module records in `~/.local/state/plumbrule/gate-timings.jsonl` all carry `returncode` 0 at `jobs` 18 and depth `full` (9,751.2 module-seconds). A first run inside the sandbox ended with exit 1 and seven modules refused on `[Errno 1] Operation not permitted` — writes under the primary checkout's `.plumbrule/tmp.noindex/scratch/` and reads from children the sandbox confines: tests.test_admission_parity_e2e_4_2, tests.test_delivery_flow_e2e, tests.test_delivery_flow_e2e_5, tests.test_in_artifact_reader_e2e, tests.test_source_reports_correction_e2e, tests.test_terminal_effect_branch and tests.test_terminal_owner. That run is an environment refusal, not a reading: a writer meeting it records those checks as pending through `tools/writer_checks.py`, and the integration owner's run of record is made outside the sandbox. These seconds size the run and are never a threshold.

## Triage notes

Decisions this guide relies on, never restated as new decisions:
- **B-01..B-05** fix each finding's requested outcome and acceptance; B-02's `require_admission: bool = False` design with `render_draft` and `round_close.py draft` unchanged, B-04's preserved B-4 `verify.workflow.js` / `outcome.workflow.js` emission and caller-voiced refusal naming the complete `close-round` route, and B-05's kept autonomous route for blocking defects are copied into the cards unchanged.
- **B-06**: everything stays on `claude/b5-guardian-fixes-staged-scope-and-policy-20261209`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push. No card reads or writes `/Users/botmateusz/workspaces/claude/shortcuts_cheatsheet`, `/Users/botmateusz/workspaces/claude/ab-test-diagnosis*`, Guardian's parked worktrees under `.plumbrule/tmp.noindex/worktrees/`, measurement repair (`measurement_repair`, `supplement`, `references/measurement-corrections.md`), `tools/claude_models.py` or the Claude table of `references/runtime-execution.md`. `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) and `TARGET_BYTES` (48,000 B) are never raised, and with them no context-budget family ceiling. Every `SKILL.md` stays at or under 48,000 B with no `headroom:` warning, the largest at or above 45,455 B, and no test is deleted.

Choices this guide makes:
1. **One card per finding**, IMPL-n for OP-0n. A finding split across two cards would leave each card a guide-time reading with keys it cannot move.
2. **One wave, five agents, one card each.** The five file sets are disjoint, shard ownership included, and the four relations below find no pair that must share an agent or wait for another (`## Execution plan`).
3. **Port, then adapt only where this branch differs.** IMPL-3 and IMPL-4 apply Guardian's hunks as they stand and change three things only: each `CLASS_HISTORY_SEEDS` row is re-seeded on the planning base, a commit this branch keeps (base item 4), with the sites measured there; every reference to a Guardian report not on this branch names this branch's source ref; and IMPL-4 keeps every B-4 line its hunks do not touch.
4. **IMPL-2 follows the `v169 CR-01` recommendation exactly**: one keyword on `draft_errors`, one widened guard reusing `admission_payload`'s own refusal, one keyword passed by the `preflight` subcommand. Variant 1 of that review (no keyword) was measured there to break the Antigravity draft and twenty fixtures, so the default stays `False` for every other caller.
5. **IMPL-1's guard on its own future.** It adds one census test that pins the six readers' class, because nothing read it when B-3 moved them; the parenthetical rule is narrowed to a locator inside a parenthesis the lead opened, so a bare path after a change verb, or a locator outside any parenthesis, still derives the change.
6. **IMPL-5 keeps the route and adds a door before it.** Blocking defects, hard-invariant violations and explicit operator direction keep the ten-step route; non-blocking `low` friction stops at intake as `backlog-intake` with a reply. The rule is stated once in `toolkit-repair/SKILL.md` step 1, and guardian §8 points to it.
7. **Tiers.** Every card is `standard`: no subject has a failed or partial attempt (OP-03's and OP-04's one attempt was blocked by a toolkit defect, not by the work), and none is a new shared mechanism another card of this guide depends on.
8. **No context re-record, one cap reading.** Only IMPL-5 changes mandatory-path files, and the base measurement shows no recorded figure moves (base item 6). The orchestration-code cap and `python3 tools/skill_payload_budget.py` are read once, at the integration commit.
9. **No consumer and no `docs/` history is touched.** No card or test reads a consumer repository, and no committed artifact under `docs/` changes.

## Open at planning

- **The orchestration-code cap, at the final integration.** IMPL-2, IMPL-3 and IMPL-4 change Python under `tools/` (53,657 B of room; their code measured together in the probe adds 2,489 B, base item 9). `python3 tools/skill_payload_budget.py` runs once at the integration commit; a breach is repaired by trimming the round's own code, never by raising `ORCHESTRATION_CODE_CAP_BYTES` (B-06).
- **Context figures.** None is expected to move (base item 6). The integration owner still runs `python3 tools/context_budget_rerecord.py check` at the integration commit; a non-zero reading is a defect of the round, repaired through the final close's own `context` step, never by a ceiling change.
- **The restored readers' first live subject.** Once IMPL-1 is integrated, the next guide staged through the dispatcher — an IV or EFF replan of this cycle, if one is owed — is read by the six readers before its commit.
- **The wall clock is an observation, not a criterion.** The integration owner reports the run of record's `Ran … in …` line beside the base's (base item 10); no Definition of Done compares seconds.
- **Coverage floors.** A floor read below its threshold at the final integration is a gate failure for the round's repair; no floor is lowered.
- **Blocker mode** (`G-426`). Before the wave, the final close or the verifier, check whether a hotfix is in flight; while one is, start none of them.
- **No release step.** `version.txt`, `CHANGELOG.md`, the `CLAUDE.md` `- Version:` line, merge to `main`, `./install.sh` and push stay with the operator (B-06).

**Outside this guide's scope, named so their absence is not read as completion:** every other open ref of the open set at emission, `docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-02` and `#OP-04` included; Guardian's `v168` and `v169` reports and guide, and its parked branches and worktrees; measurement repair (P2); Claude Code routing; deriving the verification-chain head inside `report-kit` (OP-03's out-of-scope cell); changing `round_close.py draft` or `render_draft`, or a second outcome staged reader (OP-02's); moving genuinely synthetic or self-audit tests back to the staged gate (OP-01's); B-4's `verify.workflow.js` / `outcome.workflow.js` emission (OP-04's); removing Guardian's autonomous route for blocking defects (OP-05's).

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-01` | IMPL-1 changes the declarations `tools/lifecycle_gate_dispatch.py`'s `markdown-runtime-reader` selects for a staged guide (`staged-artifact` selector, `tests/gate_scope.py`'s `SCOPE_GATES`) and the modification reader that gate and the whole-tree gate run over the newest guide | `OP-01`'s reading; IMPL-1's tests | Orchestrator integration owner; the next guide staged through the dispatcher is the first live subject |
| `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-02` | IMPL-2 changes `draft_errors`, which the `round_close.py preflight` subcommand runs for every protected owner's dry run (`--staged-gate`, G-399) and for the host's publication preflight in `tools/wave_driver.py` | `OP-02`'s reading; IMPL-2's CLI tests | Orchestrator integration owner; this round's verifier and outcome owner run the changed preflight |
| `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-03` | IMPL-3 changes `_facts_template`, which `round_close.py report-kit` hands the signer in every final close's post-close sequence | `OP-03`'s reading; IMPL-3's skeleton tests | Orchestrator integration owner; this round's own report-kit is the first live use |
| `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-04` | IMPL-4 changes `close`, `close_round` and `launch_verify` in `tools/wave_driver.py`, which every wave close and every verifier launch run | `OP-04`'s reading; IMPL-4's integration-input tests | Orchestrator integration owner, whose own `close-round --final` is the first live use |
| `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-05` | IMPL-5 edits the guardian contract `review-cycle` loads and the skill a toolkit-defect report invokes | `OP-05`'s reading; IMPL-5's contract tests | Orchestrator integration owner |

## Cards

### IMPL-1: the six newest-guide readers declare `corpus-sweep` again, `tests/gate_scope.py` states the defective-subject rule beside `whole-tree`, and the modification reader reads a locator inside a parenthesis as a citation

**Source:** `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — guide-reader gate scope
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_runtime_execution_contract.py`, `tests/test_gate_reader_scope_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,906 tests across 190 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `3093d90651c9dd4c38d94e6e8028669c01b0b46f` (the planning base) on this host by the planner; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines (`jobs` 18), retained only to size the run. modules: tests.test_runtime_execution_contract 10.7 s, tests.test_gate_reader_scope_contract 4.3 s, tests.test_gate_scope 0.6 s, tests.test_round_evidence 167.5 s, tests.test_lifecycle_gate_dispatch 93.4 s

#### Context

`73c4269b` (B-3 IMPL-1) re-declared six guide-content readers `@gate_scope(WHOLE_TREE_SCOPE)`; `SCOPE_GATES` maps that class to the whole-tree gate alone, so the staged gate never reads a staged guide with them and a defective guide fails only after it is committed and immutable (E-02, T1). Separately, `MODIFICATION_TARGET` lets a change verb reach a backticked path across a parenthesis, and `modification_relation` reads `makes (`…`, `…:653`)` as a change, so the card is told to own a file it only cites (E-03, T2; Guardian's `v168` guide failed the whole-tree gate on exactly that). B-3's session learnings Entry 4 asked `tests/gate_scope.py` to say that a test leaves the staged gate only after a run over a defective subject of its role, which the module does not yet say.

#### Reading at guide time

`docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-01` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tests import test_runtime_execution_contract as R;q=chr(96);n=chr(10);pairs=[(R.RuntimeExecutionContractTests,'test_the_newest_guide_satisfies_the_header_contract'),(R.RuntimeExecutionContractTests,'test_the_newest_guide_declares_no_inverted_wave_dependency'),(R.RuntimeExecutionContractTests,'test_the_newest_guides_readings_name_an_owned_path'),(R.ExecutionPlanTierTests,'test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template'),(R.RequiredRemovalPathTests,'test_the_newest_guide_satisfies_both_removal_readers'),(R.RequiredModificationPathTests,'test_the_newest_guide_satisfies_the_modification_reader')];nc=sum(1 for cls,m in pairs if getattr(getattr(cls,m),'lifecycle_gate_scopes',None)==('corpus-sweep',));w=q+'tools/wave_driver.py'+q;rc=q+'tools/round_close.py:653'+q;rcp=q+'tools/round_close.py'+q;guide=n.join(['### IMPL-2: Close-round','#### What to do','1. Use the read '+q+'round_close.integrate'+q+' already makes ('+q+'git_changed_paths(root)'+q+', '+rc+').','#### Scope','- Files: '+w,'## Execution plan','- Agent 1: IMPL-2 (files: '+w+')','']);bad=n.join(['### IMPL-2: Close-round','#### What to do','1. Update '+rcp+' directly.','#### Scope','- Files: '+w,'## Execution plan','- Agent 1: IMPL-2 (files: '+w+')','']);print(nc,not R.card_required_modification_path_defects(guide),bool(R.card_required_modification_path_defects(bad)))"` — from the toolkit root

Value at emission: `0 False True` at `1af64b75`; target: `6 True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It counts the six named tests of `tests/test_runtime_execution_contract.py` whose declaration is exactly `('corpus-sweep',)`, then runs `card_required_modification_path_defects` over two synthetic one-card guides against the live tracked set: `guide`, whose step cites a `path:line` inside a parenthesis after `makes`, and `bad`, whose step updates an unscoped tracked path directly. Re-run at the planning base it prints the value at emission. Of this card's Scope the reading reads `tests/test_runtime_execution_contract.py` alone; `tests/gate_scope.py` and `tests/test_gate_reader_scope_contract.py` are read by the card's own Definition of Done.

#### What to do

1. In `tests/test_runtime_execution_contract.py`, declare exactly these six tests `@gate_scope(CORPUS_SWEEP_SCOPE)` again, as they were before `73c4269b`: `RuntimeExecutionContractTests.test_the_newest_guide_satisfies_the_header_contract`, `RuntimeExecutionContractTests.test_the_newest_guide_declares_no_inverted_wave_dependency`, `RuntimeExecutionContractTests.test_the_newest_guides_readings_name_an_owned_path`, `ExecutionPlanTierTests.test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template`, `RequiredRemovalPathTests.test_the_newest_guide_satisfies_both_removal_readers` and `RequiredModificationPathTests.test_the_newest_guide_satisfies_the_modification_reader`. Each already selects its subject through `newest_guide_subjects` or `gate_document_subjects` with `staged_subject_paths()`, so a staged guide is read and any other staged subject skips by name. Every other `@gate_scope(WHOLE_TREE_SCOPE)` that `73c4269b` wrote stays as it is.
2. Add `test_the_newest_guide_readers_run_in_the_staged_gate` to `RuntimeExecutionContractTests`, declared `@gate_scope(WHOLE_TREE_SCOPE)` (its subject is this module's own declarations): for the six tests above, `declared_gate_scopes` reads exactly `('corpus-sweep',)` and `gate_scopes_running` holds both gates, compared with `assertEqual`, so the next move of any of them to `whole-tree` reddens by name.
3. In `tests/gate_scope.py`, beside the `WHOLE_TREE_SCOPE` constant (and in the module docstring's `whole-tree` bullet), state that a test moves out of the staged gate only after a run over a defective subject of its role shows its outcome does not depend on the bound subject: skip behaviour over clean subjects proves nothing, because a validator that passes vacuously on a foreign subject never skips (B-3 Entry 4). The word `defective` appears in that statement; no constant or function in the module changes.
4. Narrow the modification relation, in `tests/test_runtime_execution_contract.py`, for one shape: a path span that carries a locator (`path:N`, `path:N-M` or `path::name`) and sits inside a parenthesis the lead opened after the verb and did not close is a citation. Count parentheses only outside backticked spans, so a span such as `git_changed_paths(root)` neither opens nor closes one. Keep the four pre-verb lookbehinds, `POST_VERB_NEGATION`, `CITATION_CONNECTIVE` and `CITED_SPAN_OF` as they are; a bare path inside a parenthesis, a locator outside any parenthesis and a parenthesis closed before the path all stay change obligations.
5. Add four tests to `ModificationRelationTests`, each `@gate_scope(WHOLE_TREE_SCOPE)` and built through the class's own `framed` and `card` helpers. The frame owns the path OP-01's reading cites, and a step naming an owned path cannot fail the defect half of a test, so each step names the class's own `TARGET` path, which the frame does not own, where the reading names its cited path. `test_a_parenthetical_line_citation_requires_no_change`: the reading's cited step (verb `makes`, the non-path span and a `:653` locator inside one parenthesis) with `TARGET` located, for which `required_modification_paths` and `card_required_modification_path_defects` read `[]`; `test_an_unscoped_direct_update_still_derives_its_two_defects`: the reading's direct-update step with `TARGET`, which still reads the two Scope and agent-line defects; `test_a_line_locator_outside_a_parenthesis_is_still_a_change`: a change verb followed directly by `TARGET` with a `:N` locator, which still derives `TARGET`; `test_a_bare_path_inside_a_parenthesis_is_still_a_change`: a change verb whose object names `TARGET`, with no locator, inside a parenthesis, which still derives `TARGET`. Build each step from the reading's own string parts rather than retyping a guide.

Reuse: `grep -n "^MODIFICATION_TARGET\|^def modification_relation\|^POST_VERB_NEGATION\|^CITATION_CONNECTIVE\|^CITED_SPAN_OF\|^class ModificationRelationTests\|^MODIFICATION_PATH_GUIDE_TEMPLATE" tests/test_runtime_execution_contract.py` → the reader and its test frame; `git show 73c4269b -- tests/test_runtime_execution_contract.py` → the six declarations to restore and the ones to keep; `grep -n "^WHOLE_TREE_SCOPE\|^### The three declared classes\|whole-tree" tests/gate_scope.py` → where the rule goes.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/test_runtime_execution_contract.py`, `tests/gate_scope.py`, `tests/test_gate_reader_scope_contract.py`
- New files: none
- Dependencies: none
- `OP-01`'s `Area` names all three. The gate-reader scope module is owned for its two censuses of this module's declarations (`misdeclared_corpus_sweeps`, `StagedGuideAdmissionTests`) and stays byte-unchanged unless one of them reads a changed declaration. `tests.test_round_evidence`'s `ReceiptRoleCensusTests` is read, never changed: the flip moves no classification (base item 5).
- Whole-tree readers this change reaches, run by name: tests.test_runtime_execution_contract, tests.test_gate_reader_scope_contract, tests.test_gate_scope, tests.test_round_evidence (`ReceiptRoleCensusTests`), tests.test_lifecycle_gate_dispatch (the vocabulary-drift reader of `tests/gate_scope.py`).

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from tests import test_runtime_execution_contract as R;q=chr(96);n=chr(10);pairs=[(R.RuntimeExecutionContractTests,'test_the_newest_guide_satisfies_the_header_contract'),(R.RuntimeExecutionContractTests,'test_the_newest_guide_declares_no_inverted_wave_dependency'),(R.RuntimeExecutionContractTests,'test_the_newest_guides_readings_name_an_owned_path'),(R.ExecutionPlanTierTests,'test_newest_tracked_guides_are_inside_the_composed_scope_and_match_template'),(R.RequiredRemovalPathTests,'test_the_newest_guide_satisfies_both_removal_readers'),(R.RequiredModificationPathTests,'test_the_newest_guide_satisfies_the_modification_reader')];nc=sum(1 for cls,m in pairs if getattr(getattr(cls,m),'lifecycle_gate_scopes',None)==('corpus-sweep',));w=q+'tools/wave_driver.py'+q;rc=q+'tools/round_close.py:653'+q;rcp=q+'tools/round_close.py'+q;guide=n.join(['### IMPL-2: Close-round','#### What to do','1. Use the read '+q+'round_close.integrate'+q+' already makes ('+q+'git_changed_paths(root)'+q+', '+rc+').','#### Scope','- Files: '+w,'## Execution plan','- Agent 1: IMPL-2 (files: '+w+')','']);bad=n.join(['### IMPL-2: Close-round','#### What to do','1. Update '+rcp+' directly.','#### Scope','- Files: '+w,'## Execution plan','- Agent 1: IMPL-2 (files: '+w+')','']);print(nc,not R.card_required_modification_path_defects(guide),bool(R.card_required_modification_path_defects(bad)))"` prints `6 True True` at the round's result commit; the planning base prints `0 False True`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_runtime_execution_contract.RuntimeExecutionContractTests.test_the_newest_guide_readers_run_in_the_staged_gate tests.test_runtime_execution_contract.ModificationRelationTests.test_a_parenthetical_line_citation_requires_no_change tests.test_runtime_execution_contract.ModificationRelationTests.test_an_unscoped_direct_update_still_derives_its_two_defects tests.test_runtime_execution_contract.ModificationRelationTests.test_a_line_locator_outside_a_parenthesis_is_still_a_change tests.test_runtime_execution_contract.ModificationRelationTests.test_a_bare_path_inside_a_parenthesis_is_still_a_change 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=5)`.
- [ ] **The rule is written beside `whole-tree`.** reading: `python3 -c "import pathlib as P;t=P.Path('tests/gate_scope.py').read_text(encoding='utf-8');print(sum(1 for w in t.lower().split() if w.strip('.,;:()*')=='defective')>0,t.count('WHOLE_TREE_SCOPE = \"whole-tree\"'))"` prints `True 1` at the round's result commit; the planning base prints `False 1`.
- [ ] **Censuses of this module.** reading: `python3 -m unittest tests.test_round_evidence.ReceiptRoleCensusTests tests.test_gate_reader_scope_contract tests.test_gate_scope 2>&1 | tail -1` prints `OK (skipped=1)` at the round's result commit, as at the planning base (the skip is `StagedGuideAdmissionTests`, which reads only a bound staged subject).
- [ ] **Only six declarations move.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='3093d90651c9dd4c38d94e6e8028669c01b0b46f';f='tests/test_runtime_execution_contract.py';d=lambda s:{(c.name,n.name):tuple(ast.unparse(x) for x in n.decorator_list) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,ast.FunctionDef) and n.name.startswith('test')};b=d(S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout);h=d(P.Path(f).read_text(encoding='utf-8'));print(sorted(k[1] for k in b if k in h and b[k]!=h[k]))"` prints the six restored test names and no other at the round's result commit; the planning base prints `[]`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='3093d90651c9dd4c38d94e6e8028669c01b0b46f';fs=['tests/test_runtime_execution_contract.py','tests/test_gate_reader_scope_contract.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `346 0` at the round's result commit, as at the planning base.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A staged subject that names no guide (an implementation report) makes each of the six readers skip by name; none passes over an empty set.
- A parenthesis closed before the path, a bare path inside a parenthesis and a locator outside any parenthesis each still derive the change obligation.
- A parenthesis character inside a backticked span opens and closes nothing: an unbalanced `f(x` span between a change verb and a located path leaves the change obligation.
- Under a bound staged subject naming a defective guide, each of the six readers fails on the defect rather than skipping — not testable in-process, because the six read this repository's own index and `ROOT`; the verifier's negative control stages one in a managed probe worktree.

#### Test scenarios
- **Unit:** re-declaring any one of the six `@gate_scope(WHOLE_TREE_SCOPE)` reddens `test_the_newest_guide_readers_run_in_the_staged_gate` by that test's name; deleting the parenthesis rule reddens `test_a_parenthetical_line_citation_requires_no_change`; widening it to any parenthesised path reddens `test_a_bare_path_inside_a_parenthesis_is_still_a_change`.
- **Integration:** OP-01's reading over the live tracked set prints `6 True True`, and the staged-role dispatcher over a staged guide runs the six readers.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: `round_close.py preflight` requires one reader-visible `## Protected independent admission` for a `verification` or `outcome` draft, while `render_draft`, `round_close.py draft` and the Antigravity assembly stay as they are

**Source:** `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-02`
**Severity/Priority:** high
**Workstream:** B — protected-role preflight
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,906 tests across 190 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `3093d90651c9dd4c38d94e6e8028669c01b0b46f` (the planning base) on this host by the planner; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines (`jobs` 18), retained only to size the run. modules: tests.test_report_preflight 63.7 s, tests.test_round_close 126.1 s, tests.test_agy_delivery_e2e 125.1 s

#### Context

`draft_errors` reads the admission section only `if ADMISSION_HEADING in headings`, and `headings` comes from `_visible`, which blanks fenced lines. A two-space-indented fence whose content lines sit at column 0 ends its list item and opens a runaway top-level fence past the heading (consumer `ab-test-diagnosis` `f931223`), and a deleted section is simply absent, so `round_close.py preflight` reads `mechanically_valid: true` for both protected roles while `resume`, the chain read, the closing-verification read and the terminal owner refuse the committed report (E-04, `v169 CR-01`). The pre-admission-blocked verification form must not carry the section, and `round_close.py draft` lawfully renders a protected draft before its record exists (the Antigravity member, `tools/wave_driver.py`'s `{}` placeholder).

#### Reading at guide time

`docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-02` — Read how: `python3 -c "import json,pathlib as P,subprocess as S,sys,tempfile as T;F=chr(96)*3;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name);M=[('verification','Verification moment','docs/impl-guides/x-impl-guide-20261209-0300-verify-report-20261209-0301.md'),('outcome','Review moment','docs/audits/outcome-review-x-20261209-0302.md')];res=[];exec('for r,h,a in M:\n p=d/(r+\".md\");p.write_text(N.join([\"# Report\",\"\",\"## \"+h,\"- **Commit:** x\",\"- **Pairs:** reading\",\"  \"+F+\"text\",\"0 collisions\",\"  \"+F,\"\",\"## Protected independent admission\",\"\",F+\"json\",\"{}\",F,\"\",\"## Handoff\",\"- Source: x\",\"\"]),encoding=\"utf-8\")\n out=json.loads(S.run([sys.executable,\"tools/round_close.py\",\"preflight\",\"--draft\",str(p),\"--artifact-path\",a,\"--role\",r],capture_output=True,text=True).stdout)\n res.append(out.get(\"mechanically_valid\") is False and any(any(w==\"reader-visible\" for w in e.split()) for e in out.get(\"errors\",[])))\n');td.cleanup();print(*res)"` — from the toolkit root

Value at emission: `False False` at `1af64b75`; target: `True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It writes one synthetic `verification` and one `outcome` draft whose admission heading sits after an indented runaway fence, runs `tools/round_close.py preflight` on each in script mode, and prints whether each is refused with an error carrying the word `reader-visible`. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `tools/report_preflight.py`, give `draft_errors` a keyword-only `require_admission: bool = False` beside `require_cost_receipt`, documented in its docstring as the publication intent of a protected role, and widen the admission guard to `if ADMISSION_HEADING in headings or (require_admission and role in {"verification", "outcome"} and not pre_admission):`. The survivor is the existing reader: a hidden or missing section is refused by `admission_payload`'s own "expected exactly one reader-visible '## Protected independent admission' section, found 0", no new message text is written, and the pre-admission-blocked form keeps its own grammar.
2. In `tools/round_close.py`, the `preflight` subcommand's `draft_errors` call passes `require_admission=True`; that one call covers plain preflight, the `--staged-gate` dry run and the host's publication preflight. The other two `draft_errors` calls of `tools/round_close.py`, the one inside `render_draft` and every other caller keep the default, so the `draft` subcommand and the Antigravity member's assembly render as today.
3. In `tests/test_report_preflight.py`, add `ProtectedAdmissionPreflightTests`: it runs the `preflight` CLI as a real script-mode subprocess with the repository root filtered out of `PYTHONPATH`, as `test_the_preflight_cli_runs_the_readers_in_script_mode` does (CLAUDE.md's CLI rule). For both `verification` and `outcome`, a hidden section (the reading's runaway-fence shape) and a missing section are each refused with exactly the admission refusal in `errors` and `mechanically_valid` false; an admitted draft, an Antigravity-shaped draft (the heading with a `{}` fence) and a pre-admission-blocked verification draft gain no visibility refusal — compare each control's error list with the same draft's list without `require_admission`, so record errors the control already carries stay as they are.
4. Bring the two exact-list assertions that preflight an unadmitted verification fixture through the CLI to the new list without weakening either: `test_the_preflight_cli_runs_the_readers_in_script_mode` in `tests/test_report_preflight.py` and `test_a_repair_recommendation_is_refused_unless_it_equals_admission` in `tests/test_round_close.py` each expect their existing refusal plus the admission refusal, in the order `draft_errors` emits them. No other assertion changes; a further failure is a finding to report, not an assertion to relax.
5. Run tests.test_agy_delivery_e2e unchanged: `LegacyAgyChainTests` still drives the Antigravity draft through `round_close.py draft` and the host's admission.

Reuse: `grep -n "^def draft_errors\|require_cost_receipt\|^    if ADMISSION_HEADING in headings\|pre_admission = " tools/report_preflight.py` → the signature, the guard and the flag; `grep -n 'elif args.command == "preflight"' tools/round_close.py` → the one call; `grep -n "def test_the_preflight_cli_runs_the_readers_in_script_mode\|def repository\|REFUSAL =" tests/test_report_preflight.py` → the script-mode harness to mirror; `git show c341ef19:docs/audits/pragmatic-review-report-v169.md` → readings R-6, R-7 and R-9 and the recommendation this card follows.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/report_preflight.py`, `tools/round_close.py`, `tests/test_report_preflight.py`, `tests/test_round_close.py`, `tests/test_agy_delivery_e2e.py`
- New files: none
- Dependencies: none
- `OP-02`'s `Area` names all five. The Antigravity end-to-end module is owned for `LegacyAgyChainTests` and stays byte-unchanged. `tools/wave_driver.py` (IMPL-4's) is the caller of the publication preflight and changes nothing here. The functions of `tools/round_close.py` that belong to measurement repair (`measurement_supplement_correction`, `correct_supplement`) are never touched (B-06).
- Whole-tree readers this change reaches, run by name: tests.test_report_preflight, tests.test_round_close, tests.test_round_close_2, tests.test_agy_delivery_e2e, tests.test_admission_parity_census, tests.test_durable_projection, tests.test_implementation_authorship, tests.test_protected_codex_guards, tests.test_round_close_outcome_resume, tests.test_source_reports_admission_e2e, tests.test_verification_checks, tests.test_wave_driver_routes.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import json,pathlib as P,subprocess as S,sys,tempfile as T;F=chr(96)*3;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name);M=[('verification','Verification moment','docs/impl-guides/x-impl-guide-20261209-0300-verify-report-20261209-0301.md'),('outcome','Review moment','docs/audits/outcome-review-x-20261209-0302.md')];res=[];exec('for r,h,a in M:\n p=d/(r+\".md\");p.write_text(N.join([\"# Report\",\"\",\"## \"+h,\"- **Commit:** x\",\"- **Pairs:** reading\",\"  \"+F+\"text\",\"0 collisions\",\"  \"+F,\"\",\"## Protected independent admission\",\"\",F+\"json\",\"{}\",F,\"\",\"## Handoff\",\"- Source: x\",\"\"]),encoding=\"utf-8\")\n out=json.loads(S.run([sys.executable,\"tools/round_close.py\",\"preflight\",\"--draft\",str(p),\"--artifact-path\",a,\"--role\",r],capture_output=True,text=True).stdout)\n res.append(out.get(\"mechanically_valid\") is False and any(any(w==\"reader-visible\" for w in e.split()) for e in out.get(\"errors\",[])))\n');td.cleanup();print(*res)"` prints `True True` at the round's result commit; the planning base prints `False False`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_report_preflight.ProtectedAdmissionPreflightTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Updated lists and the Antigravity chain.** reading: `python3 -m unittest tests.test_report_preflight tests.test_round_close tests.test_agy_delivery_e2e 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Only the `preflight` subcommand asks.** reading: `python3 -c "import ast,pathlib as P;t=ast.parse(P.Path('tools/round_close.py').read_text(encoding='utf-8'));u=ast.parse(P.Path('tools/report_preflight.py').read_text(encoding='utf-8'));c=[n for x in (t,u) for n in ast.walk(x) if isinstance(n,ast.Call) and getattr(n.func,'attr',getattr(n.func,'id',''))=='draft_errors'];print(len(c),sum(1 for n in c if any(k.arg=='require_admission' for k in n.keywords)))"` prints `4 1` at the round's result commit; the planning base prints `4 0`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='3093d90651c9dd4c38d94e6e8028669c01b0b46f';fs=['tests/test_report_preflight.py','tests/test_round_close.py','tests/test_agy_delivery_e2e.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `281 0` at the round's result commit, as at the planning base.
- [ ] **Measurement repair untouched.** judgment: `measurement_supplement_correction` and `correct_supplement` in `tools/round_close.py` are byte-identical to the planning base (B-06).
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A pre-admission-blocked verification draft gains no visibility refusal under `require_admission=True`.
- An implementation or source draft gains no admission refusal under `require_admission=True`.
- A visible admission section yields byte-identical errors with and without the keyword.
- `round_close.py draft` over the Antigravity member's unadmitted facts still renders, and `render_draft` raises nothing new.

#### Test scenarios
- **Unit:** dropping `require_admission=True` from the `preflight` call reddens the hidden and missing cases of `ProtectedAdmissionPreflightTests` for both roles; dropping `not pre_admission` from the guard reddens its blocked-form control.
- **Integration:** tests.test_agy_delivery_e2e's `LegacyAgyChainTests` still assembles and admits the Antigravity verifier's report end to end.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: `report-kit`'s skeleton leaves `Previous verification-chain head`, the second `Source` member and every card outcome as placeholders the signer fills, so an unfilled skeleton is refused instead of pre-answered

**Source:** `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-03`
**Severity/Priority:** medium
**Workstream:** C — report-kit signer skeleton
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,906 tests across 190 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `3093d90651c9dd4c38d94e6e8028669c01b0b46f` (the planning base) on this host by the planner; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines (`jobs` 18), retained only to size the run. modules: tests.test_report_kit 1.8 s, tests.test_class_history 24.8 s

#### Context

`_facts_template` writes `` `none` `` for `Previous verification-chain head`, `"none"` as `sources[1]` and `implemented` in every `Card results` row, values `report-kit` never derived; a signer who keeps them publishes an unverified chain head and outcome (E-05, `v168 CR-01`). Guardian's `09307d6b` replaces all three with placeholders `render_draft` refuses while unfilled, and adds a class census over the template; it applies to the base unchanged (base item 3).

#### Reading at guide time

`docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-03` — Read how: `python3 -c "import json,sys;sys.path.insert(0,'.');from tools import report_kit as RK;d=json.loads(RK._facts_template(guide='g.md',card_ids=['g.md#IMPL-1'],summary_labels=['Source guide','Previous verification-chain head'],sections=['Card results'],card_walk_table=('h','r'),probe_table=('h','r')));sf=d.get('sections',{}).get('Summary',{}).get('fields',{});src=d.get('sources',[]);cr=d.get('sections',{}).get('Card results','');bad_head=sf.get('Previous verification-chain head')==chr(96)+'none'+chr(96);bad_src=len(src)>1 and src[1]=='none';bad_cr=any(w=='implemented' for w in cr.split());print(bad_head,bad_src,bad_cr)"` — from the toolkit root

Value at emission: `True True True` at `1af64b75`; target: `False False False`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It renders the `tools/report_kit.py` facts template for one card and prints whether the chain-head field reads exactly `` `none` ``, whether the second `sources` member is exactly `none`, and whether any `Card results` word is exactly `implemented`. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `tools/report_kit.py`, apply `09307d6b`'s hunk as it stands: `_facts_template` drops the branch that writes `` `none` `` for `Previous verification-chain head`, so that label falls through to `<value>` like every other underived label; each `Card results` row carries `<outcome>` in place of `implemented`; and the second `sources` member is `"<value>"`. `Source guide`, `Attempted card subset` and `Total cards` keep their derived values.
2. In `tests/test_report_kit.py`, apply `09307d6b`'s hunks: `import ast`, `_keeps_text`, `class_history_sites` (the census over `_facts_template`'s summary literals, `sources` list and `|` rows), the skeleton round-trip test that now expects `report_preflight.DraftError` from the unfilled skeleton and renders once the three values are filled, and `test_signer_owned_values_are_not_prefilled_in_the_skeleton`. Adapt one thing: the `CLASS_HISTORY_SEEDS` row names the planning base `3093d90651c9dd4c38d94e6e8028669c01b0b46f`, a commit this branch keeps, with the sites the census reads there, `tools/report_kit.py:122`, `tools/report_kit.py:129` and `tools/report_kit.py:157`, instead of `95db4774…`, which lives only on the parked Guardian branch (base item 4). Check that `identity` and `re` resolve in the module as the hunk uses them.

Reuse: `git show 09307d6b` → both hunks; `grep -n "^def _facts_template\|summary_fields\[label\]\|\"sources\":\|implemented" tools/report_kit.py` → the three literals; `grep -n "^from\|^import\|identity" tests/test_report_kit.py | head` → the module's imports.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/report_kit.py`, `tests/test_report_kit.py`
- New files: none
- Dependencies: none
- `OP-03`'s `Area` names both. `tools/report_preflight.py` (IMPL-2's) is read for `render_draft`'s placeholder refusal and changes nothing here. tests.test_class_history replays the new seed and is read, never changed.
- Whole-tree readers this change reaches, run by name: tests.test_report_kit, tests.test_class_history.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import json,sys;sys.path.insert(0,'.');from tools import report_kit as RK;d=json.loads(RK._facts_template(guide='g.md',card_ids=['g.md#IMPL-1'],summary_labels=['Source guide','Previous verification-chain head'],sections=['Card results'],card_walk_table=('h','r'),probe_table=('h','r')));sf=d.get('sections',{}).get('Summary',{}).get('fields',{});src=d.get('sources',[]);cr=d.get('sections',{}).get('Card results','');bad_head=sf.get('Previous verification-chain head')==chr(96)+'none'+chr(96);bad_src=len(src)>1 and src[1]=='none';bad_cr=any(w=='implemented' for w in cr.split());print(bad_head,bad_src,bad_cr)"` prints `False False False` at the round's result commit; the planning base prints `True True True`.
- [ ] **Module green with the census.** reading: `python3 -m unittest tests.test_report_kit 2>&1 | tail -1` prints `OK` at the round's result commit, and `python3 -m unittest tests.test_report_kit.ReportKitTests.test_signer_owned_values_are_not_prefilled_in_the_skeleton 2>&1 | tail -1` prints `OK`; the planning base prints `FAILED (errors=1)` for the second.
- [ ] **The seed is this branch's own.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests.class_history import discover,seed_failures;r=Path('.').resolve();s=discover(r).get('tests.test_report_kit',());print([x['commit'][:8] for x in s],[x['sites'] for x in s],[f for x in s for f in seed_failures(r,'tests.test_report_kit',x)])"` prints `['3093d906'] [('tools/report_kit.py:122', 'tools/report_kit.py:129', 'tools/report_kit.py:157')] []` at the round's result commit; the planning base prints `[] [] []`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='3093d90651c9dd4c38d94e6e8028669c01b0b46f';fs=['tests/test_report_kit.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `21 0` at the round's result commit, as at the planning base.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- An unfilled skeleton handed to `render_draft` raises `DraftError`; the same facts with the three values filled render and parse to the card set they name.
- A label `report-kit` does derive (`Source guide`, `Attempted card subset`, `Total cards`) keeps its value, and the census reports none of them.
- The seed replay overlays the base's `tools/report_kit.py` onto the current tree and reports exactly the three sites; a site the census stops reporting fails the replay by name.

#### Test scenarios
- **Unit:** restoring `"none"` as the second `sources` member reddens `test_signer_owned_values_are_not_prefilled_in_the_skeleton` with that line's site.
- **Integration:** the skeleton → filled facts → `render_draft` → lifecycle reader round trip reads back both cards.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: `close` and `close-round` refuse an unpaired integration declaration, or an uncommitted declared path without `--message-file`, before any step, in their own voice, naming the complete route — one helper shared with `launch-verify`, on top of B-4's driver

**Source:** `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-04`
**Severity/Priority:** medium
**Workstream:** D — close-round integration inputs
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,906 tests across 190 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `3093d90651c9dd4c38d94e6e8028669c01b0b46f` (the planning base) on this host by the planner; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines (`jobs` 18), retained only to size the run. modules: tests.test_wave_driver 172.4 s, tests.test_wave_driver_2 286.1 s, tests.test_with_run_chain_e2e 75.7 s, tests.test_consumer_chain_e2e 110.4 s, tests.test_refusal_route_census 5.3 s, tests.test_class_history 24.8 s, tests.test_launch_outcome_routes 38.6 s

#### Context

`launch_verify` refuses unpaired `--integration-path` / `--integration-repair` before any step, but `close` and `close_round` read the same declarations unchecked, so `close-round --final --integration-path CLAUDE.md` with neither `--integration-repair` nor `--message-file` stages and fails late, through a child `round_evidence.py capture` route that names neither missing input — three runs of friction in `ab-test-diagnosis` (E-06, `v168 CR-02`). Guardian's `7d4d8b57` moves the check into one helper the three callers run first; it applies to the base with offsets only and touches none of B-4's lines (base item 3).

#### Reading at guide time

`docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-04` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tests import test_wave_driver_2 as T;c=T.CloseRoundTests('test_close_round_isolated_mode_carries_neither_shared_flag');c.setUp();exec('try:\n (c.root/\"CLAUDE.md\").write_text(\"edited\"+chr(10),encoding=\"utf-8\")\n code,res,err=c.close_round(\"--final\",\"--integration-path\",\"CLAUDE.md\")\n staged=T.git(c.root,\"diff\",\"--cached\",\"--name-only\")\n toks=(err+\" \"+str(res)).split()\n has_rep=any(w==\"--integration-repair\" for w in toks)\n has_msg=any(w==\"--message-file\" for w in toks)\n print(code!=0,staged==\"\",has_rep,has_msg)\nfinally:\n c.doCleanups()\n')"` — from the toolkit root

Value at emission: `False True False False` at `1af64b75`; target: `True True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It borrows `tests/test_wave_driver_2.py`'s `CloseRoundTests` fixture, edits `CLAUDE.md` in it, runs `close-round --final --integration-path CLAUDE.md` through `tools/wave_driver.py`, and prints whether the run exits non-zero, whether the fixture's index is still empty, and whether its output names `--integration-repair` and `--message-file` as whole tokens. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `tools/wave_driver.py`, apply `7d4d8b57`'s four hunks at their offsets: `check_integration_inputs` (keyword-only `root`, `prefix`, `route`, `paths`, `repairs`, `takes_message_file`, `message_file`) and `_integration_route` beside `_attempt_writers`; a call in `close` and one in `close_round` right after their `--skip` parsing and before `run_dir` or any step, with prefixes `WAVE_DRIVER_CLOSE` and `WAVE_DRIVER_CLOSE_ROUND`, `takes_message_file=True` and the route built by `_integration_route` for the caller's own command (`--integration-path P --integration-repair 'P=<reason>'` per path, `--final` when given, `--message-file <msg>`); and `launch_verify`'s inline pair check replaced by the helper with prefix `WAVE_DRIVER_VERIFY` and its existing route, asking no `--message-file`. Its two refusals keep their text byte for byte. Keep every B-4 line the hunks do not touch: `VERIFY_SCRIPT_NAME`, `OUTCOME_SCRIPT_NAME`, `render_judgment_script`, the `verify.workflow.js` and `outcome.workflow.js` writes and the caller-prefixed gap wrappers.
2. In `tests/test_wave_driver_2.py`, apply the hunks that add `import ast`, the census `class_history_sites` (module functions reading `inputs.integration_paths` without calling a checker) and `IntegrationInputCheckTests` with its five tests. Adapt: the `CLASS_HISTORY_SEEDS` row names the planning base `3093d90651c9dd4c38d94e6e8028669c01b0b46f` with the sites the census reads there, `tools/wave_driver.py:4614` and `tools/wave_driver.py:7137`, instead of `95db4774…` with `:4578` and `:7083` (base item 4); and the class docstring and comment name this branch's source ref `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-04` where Guardian's name `pragmatic-review-report-v168.md#CR-02`.
3. In `tests/test_with_run_chain_e2e.py` and `tests/test_consumer_chain_e2e.py`, apply the hunks: the run-one refusal inside the with-run cell (exit 2, empty stdout, HEAD and index unchanged) and one more provenance entry on both with-run `CHAIN_MATRIX` cells and on the provenance constant the cell assertion compares. The added entry is `identity("docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-04")`, this branch's evidence report, in place of the `v168` ref, whose report is not on this branch; name the constant for what it holds rather than for `v168`.
4. Run tests.test_refusal_route_census over the result. If the helper's raises, or the two that leave `launch_verify`, move one of its recorded entries (`BASE_UNSWEPT`, `CONSUMER_HITS`), bring that entry to the value the census reads, and record which; never relax an assertion.

Reuse: `git show 7d4d8b57` → every hunk; `git diff 7d4d8b57^ 7d4d8b57 | git apply --check` → exits 0 at the base; `grep -n "^def close(\|^def close_round(\|^def launch_verify(\|^def _attempt_writers\|Refused here, before any step" tools/wave_driver.py` → the hook points; `grep -n "^PROVENANCE\|PROVENANCE_V166" tests/test_with_run_chain_e2e.py` and `grep -n "pragmatic-review-report-v166.md#CR-07" tests/test_consumer_chain_e2e.py` → the provenance the new entry joins.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_with_run_chain_e2e.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_refusal_route_census.py`
- New files: none
- Dependencies: none
- `OP-04`'s `Area` names all six. The base driver module is owned with its `_2` shard and stays byte-unchanged unless a re-exported name moves; the refusal census is owned for an entry the helper's raises move. tests.test_launch_outcome_routes and tests.test_class_history are read, never changed. `tools/round_evidence.py` holds `parse_integration_repairs` and `tools/worker_terminal_record.py` holds `git_changed_paths`; both are imported by the helper and change nothing.
- Whole-tree readers this change reaches, run by name: tests.test_wave_driver, tests.test_wave_driver_2, tests.test_with_run_chain_e2e, tests.test_with_run_chain_e2e_2, tests.test_consumer_chain_e2e, tests.test_refusal_route_census, tests.test_class_history, tests.test_launch_outcome_routes, tests.test_wave_driver_routes, tests.test_integration_gap_e2e.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from tests import test_wave_driver_2 as T;c=T.CloseRoundTests('test_close_round_isolated_mode_carries_neither_shared_flag');c.setUp();exec('try:\n (c.root/\"CLAUDE.md\").write_text(\"edited\"+chr(10),encoding=\"utf-8\")\n code,res,err=c.close_round(\"--final\",\"--integration-path\",\"CLAUDE.md\")\n staged=T.git(c.root,\"diff\",\"--cached\",\"--name-only\")\n toks=(err+\" \"+str(res)).split()\n has_rep=any(w==\"--integration-repair\" for w in toks)\n has_msg=any(w==\"--message-file\" for w in toks)\n print(code!=0,staged==\"\",has_rep,has_msg)\nfinally:\n c.doCleanups()\n')"` prints `True True True True` at the round's result commit; the planning base prints `False True False False`.
- [ ] **New tests.** reading: `python3 -m unittest tests.test_wave_driver_2.IntegrationInputCheckTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **The seed is this branch's own.** reading: `python3 -c "import sys;sys.path.insert(0,'.');from pathlib import Path;from tests.class_history import discover,seed_failures;r=Path('.').resolve();s=discover(r).get('tests.test_wave_driver_2',());print([x['commit'][:8] for x in s],[x['sites'] for x in s],[f for x in s for f in seed_failures(r,'tests.test_wave_driver_2',x)])"` prints `['3093d906'] [('tools/wave_driver.py:4614', 'tools/wave_driver.py:7137')] []` at the round's result commit; the planning base prints `[] [] []`.
- [ ] **B-4's scripts stay.** reading: `python3 -m unittest tests.test_wave_driver_2.LaunchVerifyTests.test_launch_verify_writes_a_runnable_one_agent_workflow tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_a_claude_code_outcome_launch_writes_a_runnable_one_agent_workflow 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Chains and census.** reading: `python3 -m unittest tests.test_with_run_chain_e2e tests.test_consumer_chain_e2e tests.test_refusal_route_census 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='3093d90651c9dd4c38d94e6e8028669c01b0b46f';fs=['tests/test_wave_driver.py','tests/test_wave_driver_2.py','tests/test_with_run_chain_e2e.py','tests/test_consumer_chain_e2e.py','tests/test_refusal_route_census.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `408 0` at the round's result commit, as at the planning base.
- [ ] **Refusal text kept.** judgment: `launch-verify`'s two integration refusals read byte for byte as at the planning base, and every new refusal names `close` or `close-round` with `--integration-repair` and `--message-file` in its `Next:` route.
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`) passes in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A declared path whose bytes are already committed needs no `--message-file`, and its close runs its steps.
- A repair without its path, or a path without its repair, is refused under the caller's own prefix (`WAVE_DRIVER_CLOSE`, `WAVE_DRIVER_CLOSE_ROUND`, `WAVE_DRIVER_VERIFY`) with HEAD and the index unchanged.
- `launch-verify` never asks for `--message-file`, and its refusals keep their route.
- The route's first word after the driver is the caller's own subcommand, and running it as printed closes the round.

#### Test scenarios
- **Unit:** deleting the `close_round` call reddens `test_run_one_s_input_is_refused_before_any_step_and_the_route_runs` for `close-round`, and the census then reports `close_round`'s own line.
- **Integration:** in tests.test_with_run_chain_e2e the with-run chain's run-one input exits 2 with HEAD and index unchanged, and the declared route then closes the round to `terminal`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: guardian §8 and `toolkit-repair` step 1 tell blocking defects from non-blocking `low` friction, which is recorded as `backlog-intake` with a reply and starts no autonomous delivery cycle

**Source:** `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-05`
**Severity/Priority:** medium
**Workstream:** E — guardian triage policy
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_lightweight_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,906 tests across 190 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `3093d90651c9dd4c38d94e6e8028669c01b0b46f` (the planning base) on this host by the planner; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from that run's own per-module lines (`jobs` 18), retained only to size the run. modules: tests.test_toolkit_repair_contract 0.5 s, tests.test_lightweight_contract 19.2 s, tests.test_artifact_roots 1.3 s, tests.test_lifecycle_gate_dispatch 93.4 s, tests.test_skill_behaviour 11.7 s, tests.test_skill_payload_budget 0.4 s

#### Context

`references/guardian-mode.md` §8 sends every report down one route — acknowledge, scoped `/pragmatic-review`, `/add-to-cycle`, delivery — and `toolkit-repair/SKILL.md` step 1 knows only the internal cost threshold (`wontfix — below cost threshold`) for friction met while delivering here. A consumer's non-blocking friction with a lawful workaround (`R1`) therefore bought a whole autonomous overnight cycle (E-07). Both files sit on `delivery` mandatory paths, but neither carries the family maximum (base item 6).

#### Reading at guide time

`docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-05` — Read how: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;md=MarkdownIt();S=lambda p:{c.content for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print({'backlog-intake'}.issubset(S('references/guardian-mode.md')),{'backlog-intake'}.issubset(S('toolkit-repair/SKILL.md')))"` — from the toolkit root

Value at emission: `False False` at `1af64b75`; target: `True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints whether `references/guardian-mode.md` and `toolkit-repair/SKILL.md` each hold an inline code span reading exactly `backlog-intake`. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `toolkit-repair/SKILL.md` step 1 (**Intake.**), state the triage once, after the acknowledgement and before the intake record: a blocking defect — the consumer is blocked, a crash, a refusal that blocks a lawful step, a violation of one of the five hard invariants `tools/refusal_route.py` names, or a staged-gate regression — continues down the ten steps; non-blocking `low` friction, where the consumer is unblocked by a lawful workaround, is recorded as `backlog-intake` (its own code span), the reporter receives the intake reply naming that record, and the route stops there with no autonomous delivery cycle; steps 2 to 10 run only for a blocking defect, a hard-invariant violation, or explicit operator direction. Add that stop to step 1's `Stops when:`. Keep the ten numbered steps, their labels, each `Owner:` and `Stops when:`, the internal cost threshold and its `wontfix — below cost threshold` span, the second-sighting trigger, every rule bullet written once, and `## Consumer side` at ten lines or fewer.
2. In `references/guardian-mode.md` `### 8. Reports and the fix route`, add the guardian's side of that triage inside item 2, as its step after "it answers or acknowledges first": non-blocking `low` friction is recorded as `backlog-intake`, answered with the intake reply, and given no autonomous `toolkit-repair` delivery cycle unless the operator directs one, with `toolkit-repair` step 1 named as the rule's home. Keep items 1 to 4 numbered as they are, each of items 1, 2 and 3 naming `toolkit-repair`, and ", which is `toolkit-repair`'s hand-back" written once, in item 3 (base item 8).
3. In `tests/test_toolkit_repair_contract.py`, add `BacklogIntakeTriageTests`: a pure reader over the two texts that names each file lacking a `backlog-intake` inline code span in its own place (step 1 of `## Toolkit side`; item 2 of guardian §8) and each lacking the clause that limits autonomous delivery to a blocking defect, a hard-invariant violation or explicit operator direction; a shipped-text test asserting `[]`, declared `@assertion_subject(PROSE_CONTRACT_SUBJECT)` as `ProseAssertionSubjectTests` requires; and one mutation test per file, removing the span from a copy and expecting exactly that file named.
4. Keep both files clear of what other readers pin: no `run`, `runs`, `use`, `uses`, `invoke`, `invokes`, `execute` or `executes` before a bare backticked `tools/…py` span in the same sentence (tests.test_lifecycle_gate_dispatch's `InstalledToolkitRecipeSweepTests`); no new `docs/audits/…` or `docs/impl-guides/…` literal in the skill and no edit to a line holding one or next to one — or, where the wording needs one, the skill's `EXPECTED_LEGACY_EXAMPLE_FINGERPRINTS` entry in `tests/test_artifact_roots.py` re-derived from `legacy_literal_records` (base item 8); and no new citation in the skill or in §8 that puts another reference on a mandatory path.

Reuse: `grep -n "^1\. \*\*Intake\|Stops when\|wontfix\|second sighting" toolkit-repair/SKILL.md` → step 1; `grep -n "^### 8\.\|^[0-9]\. \*\*\|answers or acknowledges" references/guardian-mode.md` → §8's items; `grep -n "^def guardian_pointer_defects\|^def steps\|^def step_obligation_defects\|^class ShippedTextTests\|^class MutationTests" tests/test_toolkit_repair_contract.py` → the readers to extend beside; `grep -n "toolkit-repair/SKILL.md\|^def legacy_literal_records" tests/test_artifact_roots.py` → the pinned fingerprint.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `references/guardian-mode.md`, `toolkit-repair/SKILL.md`, `tests/test_lightweight_contract.py`, `tests/test_toolkit_repair_contract.py`, `tests/test_artifact_roots.py`
- New files: none
- Dependencies: none
- `OP-05`'s `Area` names the two documents and the lightweight contract module "(or guardian contract tests)"; `tests/test_toolkit_repair_contract.py` is that guardian contract module, the one test file reading `references/guardian-mode.md` by path, and holds the new tests. The lightweight contract module is owned as the source's floor and stays byte-unchanged unless one of its readers pins a changed sentence. `tests/test_artifact_roots.py` is owned only for the fingerprint item 4 names. `tools/refusal_route.py` is cited, never changed.
- Whole-tree readers this change reaches, run by name: tests.test_toolkit_repair_contract, tests.test_lightweight_contract, tests.test_artifact_roots, tests.test_lifecycle_gate_dispatch, tests.test_skill_behaviour, tests.test_skill_payload_budget, tests.test_context_budget_rerecord, tests.test_review_cycle_change_brief_contract, tests.test_gate_reader_scope_contract.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;md=MarkdownIt();S=lambda p:{c.content for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline'};print({'backlog-intake'}.issubset(S('references/guardian-mode.md')),{'backlog-intake'}.issubset(S('toolkit-repair/SKILL.md')))"` prints `True True` at the round's result commit; the planning base prints `False False`.
- [ ] **Contract tested.** reading: `python3 -m unittest tests.test_toolkit_repair_contract 2>&1 | tail -1` prints `OK` at the round's result commit, and `python3 -m unittest tests.test_toolkit_repair_contract.BacklogIntakeTriageTests 2>&1 | tail -1` prints `OK`; the planning base prints `FAILED (errors=1)` for the second.
- [ ] **Readers of the two files.** reading: `python3 -m unittest tests.test_artifact_roots tests.test_lifecycle_gate_dispatch.InstalledToolkitRecipeSweepTests tests.test_lightweight_contract 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Inside its budgets, no figure moved.** reading: `python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes as B,load_fixture as L;f=L('families.json')['families']['delivery']['skills'];m=max((B(s),s) for s in f);print(len(P.Path('toolkit-repair/SKILL.md').read_bytes())<=47500,m,B('review-cycle')<m[0],B('toolkit-repair')<m[0])"` prints `True (239909, 'impl-verify') True True` at the round's result commit, as at the planning base, and `python3 tools/context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='3093d90651c9dd4c38d94e6e8028669c01b0b46f';fs=['tests/test_toolkit_repair_contract.py','tests/test_lightweight_contract.py','tests/test_artifact_roots.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `158 0` at the round's result commit, as at the planning base.
- [ ] **The blocking route is unchanged.** judgment: a blocking defect, a hard-invariant violation or explicit operator direction still takes all ten steps and guardian §8's route; only non-blocking `low` friction stops at intake (OP-05's out-of-scope cell).
- [ ] **Corpus sweeps over this card's paths.** judgment: tests.test_lightweight_contract (`RepeatableArtifactTests.test_no_tracked_path_component_exceeds_the_write_path_ceiling`), tests.test_review_cycle_change_brief_contract (`test_the_source_report_template_has_exactly_one_non_docs_owner`) and tests.test_gate_reader_scope_contract (`ContractTextTests.test_the_rule_has_exactly_one_home`) pass in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner, with `python3 tools/skill_payload_budget.py` exiting 0 and printing no `headroom:` line.

#### Edge cases
- A `low` report whose refusal blocks a lawful step is a blocking defect, never `backlog-intake`.
- Non-blocking friction the operator explicitly directs to repair takes the full route.
- An internal self-delivery defect below the cost threshold still closes `wontfix — below cost threshold`; the two rules stay separate.
- A second sighting of the same refusal code still makes its intake due before the next wave.

#### Test scenarios
- **Unit:** deleting the `backlog-intake` span from either file reddens `BacklogIntakeTriageTests` naming exactly that file; renumbering guardian §8's items reddens `test_a_guardian_item_without_the_pointer_is_named`.
- **Integration:** tests.test_toolkit_repair_contract's step, rule, consumer-side and pointer readers stay green over both shipped files.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One up-front integration-input check shared by every driver command that takes `--integration-path` | IMPL-4 | `tools/wave_driver.py` (`check_integration_inputs`) | `launch-verify`, `close`, `close-round` |
| A protected-role admission requirement that only the publication preflight asks for | IMPL-2 | `tools/report_preflight.py` (`draft_errors(require_admission=…)`) | `round_close.py preflight` |
| A census that pins the gate class of the newest-guide readers | IMPL-1 | `tests/test_runtime_execution_contract.py` | the staged-role gate of every later guide |
| A triage door before the toolkit-repair route: `backlog-intake` for non-blocking `low` friction | IMPL-5 | `toolkit-repair/SKILL.md` step 1, `references/guardian-mode.md` §8 | the guardian and the coordinator at intake |

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, and a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Each agent runs its card at one tier; tier is an agent property and adds no wave boundary.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: guide-reader gate scope** — IMPL-1 — files: `tests/test_runtime_execution_contract.py`, `tests/gate_scope.py`, `tests/test_gate_reader_scope_contract.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: protected-role preflight** — IMPL-2 — files: `tools/report_preflight.py`, `tools/round_close.py`, `tests/test_report_preflight.py`, `tests/test_round_close.py`, `tests/test_agy_delivery_e2e.py` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: report-kit signer skeleton** — IMPL-3 — files: `tools/report_kit.py`, `tests/test_report_kit.py` — complexity: S — reasoning: standard
- **Agent 4 — Workstream D: close-round integration inputs** — IMPL-4 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_with_run_chain_e2e.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_refusal_route_census.py` — complexity: M — reasoning: standard
- **Agent 5 — Workstream E: guardian triage policy** — IMPL-5 — files: `references/guardian-mode.md`, `toolkit-repair/SKILL.md`, `tests/test_lightweight_contract.py`, `tests/test_toolkit_repair_contract.py`, `tests/test_artifact_roots.py` — complexity: S — reasoning: standard

**Wave relations, derived pair by pair.** File ownership: the five agents' file sets are disjoint, their derived `_2` shards included (`tests/test_round_close_2.py` and `tests/test_agy_delivery_e2e_2.py` go with Agent 2; `tests/test_with_run_chain_e2e_2.py` and `tests/test_consumer_chain_e2e_2.py` with Agent 4, which names `tests/test_wave_driver_2.py` itself), and `round_evidence.py plan-admission --wave 1` reads no refusal. Relation 1 (a measurement over a sibling's bytes): each card's readings measure its own files; IMPL-5's byte reading reads `toolkit-repair/SKILL.md` and the `delivery` invocation paths, which no other card's file joins; the orchestration-code cap and `python3 tools/skill_payload_budget.py`, which read the Python of IMPL-2, IMPL-3 and IMPL-4, belong to the integration owner and are read once at the integration commit. Relation 2 (extending a sibling's artifact): no card creates a file. Relation 3 (a value recorded elsewhere), derived by running each reader that holds one: the context-budget fixture moves for no card (base item 6) and the receipt-role census for none (base item 5); `tests/test_artifact_roots.py`'s fingerprint can move only for IMPL-5 and `tests/test_refusal_route_census.py`'s entries only for IMPL-4, each the card that owns it, and the probe moved neither; the two class-history seeds are separate rows in separate modules, each read by its own card's seed reading; the with-run provenance constant and both `CHAIN_MATRIX` cells are IMPL-4's alone. The probe (base item 9) ran the code of IMPL-2, IMPL-3 and IMPL-4 together over the whole tree and reddened only IMPL-2's own two assertions, so the stricter preflight and the skeleton placeholders reach no other agent's file. IMPL-1 changes test declarations and a reader that reads guides only; IMPL-5 changes two documents no other card's tests read. Relation 4 (a post-removal subject): no card removes a path. Claims: no two cards' Definitions of Done are mutually unsatisfiable.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 5 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b5` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lane cells are this repository's declaration (`references/gate-depth.md`, `tools/gate_depth.py`): no gate point defaults to a shallower depth, and no recall comparison has admitted a `fast` or `wave` selection, so both read `full`.

**Worker targeted commands.** A worker runs its card's own readings, each in its own invocation and each test module in its own process, plus the modules its Scope names by name and `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` over its files.

**Not in a worker:** the whole suite; `python3 tools/context_budget_rerecord.py apply` in any form; a change to the orchestration-code cap, `TARGET_BYTES` or any context-budget ceiling; `./install.sh`; any change to `version.txt`, `CHANGELOG.md` or the `CLAUDE.md` `- Version:` line; any other repository, the consumer and Guardian's worktrees included; a real `agy`, `claude` or `codex`; any push or remote call.

**Environment.** Run every reading from the repository root through `tools/plumbrule-env` (or with `PYTHONPATH` and `VIRTUAL_ENV` unset and `/Users/botmateusz/.claude/skills-runtime/bin` then `/opt/homebrew/bin` first on `PATH`), so `python3` is the skills-runtime interpreter, `shellcheck` resolves, and `node` is the host default.

**Runs and integration.** The coordinator names the records root, run IDs and executor flags at `prepare`; this guide fixes none. The final integration owns, in order: integrating the five writers' commits; `python3 tools/context_budget_rerecord.py check` and `python3 tools/skill_payload_budget.py` over the integrated tree, with the cap and `TARGET_BYTES` unchanged; the round's integrated whole-tree run, once, at the final integration commit, outside the agent shell's sandbox (base item 10), under the host gate lock on a quiet host with the host's default `node`; and `CLAUDE.md`'s published quality block. The protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. At the closing verification-chain head, the owner of the source report re-runs the five readings, and Business-verify reads the Goal doc's BC-1 to BC-9.

## Handoff
- Source: `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md`
- Scope: `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-01`, `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-02`, `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-03`, `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-04`, `docs/audits/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy.md#OP-05`
- State: `planned`
- Evidence: `uncommitted`; planned at `3093d90651c9dd4c38d94e6e8028669c01b0b46f`, where every planning reading ran
- Next: `/start-impl docs/impl-guides/operator-findings-20261209-0825-b5-guardian-fixes-staged-scope-and-policy-impl-guide-20261209-0845.md`
