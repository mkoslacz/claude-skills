# Implementation guide — Package B-3: finish the staged-gate reclassification, auto-admit close-round's own context commits, hand over the whole post-close sequence, and restore SKILL.md headroom (OP-01..OP-04)

**Toolkit version:** 16.12.78
**Source:** `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md`
**Generated:** 2026-12-08 14:50 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics-impl-guide-20261208-1450-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics-impl-guide-20261208-1450.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261208-1450.md`
**Acceptance sweep:** none

## Subject history and triage

- **Lineage.** The source is the operator's Package B-3 of 2026-12-08, promoted directly from final decisions (E-01) with no specification step. OP-01 continues Package B-2's `…-1146-b2-gate-speed-and-direct-iv.md#OP-02`, which moved every reader test whose run read neither bound staged-target variable; that subject closed `achieved` (`docs/audits/outcome-review-operator-findings-20261208-1146-b2-gate-speed-and-direct-iv-20261208-1337.md`). OP-01 is a new requested outcome on the same modules (a stricter rule and a lower ceiling), not a recurrence of an open finding. No guide carded `close()` integration propagation of the context step's own commits (OP-02), a post-close command sequence in `handover.md` (OP-03), or the three skills' 2,000 B headroom (OP-04). Every finding counts **attempted = 0**, so no convergence gate fires.
- **Paperwork gate.** No prior cycle on these subjects, so the run is zero.
- **Triage.** All four findings clear the `low` floor and each becomes one card. No rejection, `landed` row or recurrence `Source` ref is proposed, and no card needs an operator decision: every boundary is decided in the source (B-01..B-05, `G-DECISION` cleared).

## Planning base and evidence

- **Base.** `499eecbd9c9a2602dbeef4bc4386003b6cd97424` on `claude/b3-gate-and-close-round-speedup-20261208`, `version.txt` `16.12.78`. It is the source's read commit `36addf8ae65d77b5785cba910c3a610ed6b6b74c` (release 16.12.78) plus the source report alone (`git diff --name-only 36addf8a 499eecbd` names one file).
- **Environment.** Every reading ran from the repository root with `PYTHONPATH` and `VIRTUAL_ENV` unset and `/Users/botmateusz/.claude/skills-runtime/bin` then `/opt/homebrew/bin` first on `PATH`: `python3` is Python 3.14.10, `node` is the host default `/opt/homebrew/bin/node` (v26.13.1) and `shellcheck` is `/opt/homebrew/bin/shellcheck`.
- **Source cells.** Each card copies its finding's `Read how` and `Value at emission` cells byte for byte. SHA-256 of each command followed by one newline: OP-01 `f3e0683e6b292dc18ec8d7b580b7354001586bb5bc2f0c9a58075e96f6987a1f`, OP-02 `907b71cc1b6902c4da999fdf3ca870b4b3470157f393ffa4e35ceace303e8c40`, OP-03 `4796dc1cf3d9ccf57c7b0cb354b419929a71e2dfc2b3950b983ddc1667f86279`, OP-04 `d370f7106479d6ed4ce0035a685a46cc8112305e3d2adde1f6726a3ef85c4ceb`.

### What the base reads

1. **The four source readings** each exit 0 at the base and print their value at emission unchanged: `True 184 1519 1`, `True False 0`, `True False False False True` and `47952 47667 47614`.
2. **The cards' own readings** (their Definitions of Done) print at the base: IMPL-1's kept-tests reading `1769 0`, its rule reading `keep 52 move 132 failed 2` and `tests.test_round_evidence.ReceiptRoleCensusTests` `OK`; IMPL-2's and IMPL-3's kept-tests reading `344 0` and their new test classes `FAILED (errors=1)` each (absent); IMPL-4's budget reading `0 1` (exit 0, one `headroom:` line).
3. **The staged-artifact rule, which derives IMPL-1's reclassification.** `/Users/botmateusz/workspaces/claude/claude-skills-b3/.plumbrule/tmp.noindex/evidence/b3-20261208/staged_rule.py` (SHA-256 `b1308ac13b67ef85645373d83519f60b341ed5249102e4e2b7d1b21166e8ea29`) drives Package B-2's probe `staged_target_reads.py` beside it (SHA-256 `5a42a7f7eec47d9e89d201cb9c132bc25727fe077631f834eaafd5eb1c647ed5`). It builds three throwaway target repositories, each with one staged subject — `docs/note.md`, the Package B-2 guide, the Package B-2 verification report, copied from HEAD — runs each of the eleven reader modules under `LIFECYCLE_GATE_SCOPE=staged-artifact` against each, and records per staged-selected test whether its run read `LIFECYCLE_GATE_TARGET_ROOT` and whether it skipped. Its rule: a test **stays** staged-selected exactly when (a) `misdeclared_corpus_sweeps` pins it (its own body calls a corpus helper and a `*_errors`/`*_defects` predicate), (b) its class is one of the two `tests/test_gate_reader_scope_contract.py` pins, or (c) its run read `LIFECYCLE_GATE_TARGET_ROOT` **and** it skipped in at least one of the three runs, so its outcome depends on which subject is staged; every other staged-selected test is a synthetic fixture or a `ROOT`-only self-audit. At the base it prints `keep 52 move 132 failed 2`. The 132 by module: `test_report_content_contract` 45, `test_lightweight_contract` 22, `test_report_content_contract_2` 22, `test_runtime_execution_contract` 14, `test_report_content_contract_3` 9, `test_falsifiable_card_contract` 8, `test_finding_guard` 7, `test_goal_loop_contract` 4, `test_review_cycle_change_brief_contract` 1; `test_finding_guard_2` and `test_gate_reader_scope_contract` move none. The 91 `staged-artifact` tests all read both variables (a shared fixture reads them), so B-2's read-neither rule no longer discriminates; the 51 `corpus-sweep` tests that never read `LIFECYCLE_GATE_TARGET_ROOT` are sweeps over this repository's own files. Every class the source names under (a) and (b) of its `Gap` is in the 132, `LifecycleFixtureRoleTests.test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record` included. The two `failed` rows are `test_report_content_contract_3`'s `ProducedReportSectionContractTests.test_each_role_has_a_nonvacuous_clean_post_rule_corpus` (fails in all three throwaway targets, whose corpora are empty) and `BoundDispatchReportTests.test_new_verification_reports_bind_the_actual_dispatch` (fails for the copied verification report only); neither outcome depends on the declaration this round changes. The per-test rows are `…/evidence/b3-20261208/staged-rule-base.json`.
4. **Staged dispatch time.** `…/evidence/b3-20261208/time_dispatch.py 3` times `dispatch_staged()` over a staged `docs/note.md` in three fresh temporary repositories: `10.29 s`, `10.15 s`, `9.90 s` (median `10.15 s`), every run eight gates, all exit 0. A timing sizes the work and is never a threshold.
5. **Recorded values.** `impl-guide/SKILL.md`, `impl-verify/SKILL.md` and `start-impl/SKILL.md` sit on mandatory context paths, so IMPL-4 moves recorded context figures. `python3 tools/context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`. `python3 tools/skill_payload_budget.py` exits 0 with one `headroom:` line (`impl-guide leaves 48 B under the 48000 B target`); orchestration code is 4,256,600 B against the 4,324,000 B cap (67,400 B).
6. **Context packet.** The planner read the source report in full and, at the base, `tests/gate_scope.py`, `misdeclared_corpus_sweeps` and the pinned-class test of `tests/test_gate_reader_scope_contract.py`, `RECEIPT_ROLE_EXEMPTIONS` and `ReceiptRoleCensusTests` of `tests/test_round_evidence.py`, `close()`'s `integrate`, `context`, `commit` and `collect` steps and `close_round()`'s `handover.md` writer in `tools/wave_driver.py`, `CloseSinglePassTests` of `tests/test_wave_driver.py`, `CloseRoundTests.handover()` of `tests/test_wave_driver_2.py`, the `round_close.py report-kit`, `report-author` and `report` argument parsers, and the section maps of the three skills.
7. **Whole-tree baseline.** The 16.12.78 release gate's run of `python3 tools/concurrent_test_run.py` at `36addf8ae65d77b5785cba910c3a610ed6b6b74c` recorded 189 module records in `~/.local/state/plumbrule/gate-timings.jsonl`, every `returncode` 0, 6,869 tests, `jobs` 18, 11,333 core-s of which the 53 E2E modules took 8,368 core-s; E-02 records that run's `Ran 6869 tests in 656.2s`. The base adds one file under `docs/`, so that run is the base's. These seconds size the run and are never a threshold.

## Triage notes

Decisions this guide relies on, never restated as new decisions:
- **B-01..B-04** fix each finding's requested outcome and acceptance; B-01's zero deletion, its untouched pinned classes and its `RECEIPT_ROLE_EXEMPTIONS` route, B-02's repair reason text and B-03's backward-compatible `## Next command` are copied into the cards unchanged.
- **B-05**: everything stays on `claude/b3-gate-and-close-round-speedup-20261208`; no merge to `main`, no `./install.sh`, no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` `- Version:` edit, no push. No card reads or writes `/Users/botmateusz/workspaces/claude/shortcuts_cheatsheet` (`G-435`), measurement repair (`measurement_repair`, `supplement`, `references/measurement-corrections.md`), `tools/claude_models.py` or the Claude table of `references/runtime-execution.md`. `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) and `TARGET_BYTES` (48,000 B) are never raised; every `SKILL.md` stays at or under 48,000 B. `tests/test_gate_reader_scope_contract.py` is not edited.

Choices this guide makes:
1. **One card per finding**, IMPL-n for OP-0n.
2. **One wave, three agents.** OP-02 and OP-03 both change `tools/wave_driver.py` and its two test modules, so IMPL-2 and IMPL-3 run in one agent, IMPL-2 first (relation 2 of `impl-guide/SKILL.md` Step 4: the same file in the same round). IMPL-1 and IMPL-4 each have their own agent; the three file sets are disjoint (`## Execution plan`).
3. **IMPL-1 reclassifies by a measured rule, not by reading test bodies.** Base item 3's rule moves exactly the staged-selected tests whose outcome cannot depend on the staged subject. Competing reading, named: a hand classification by "uses `TemporaryDirectory()`" would also move bound-target validators that build a fixture beside the bound target, which is exactly the class that must stay. A test the rule moves but a census pins stays only with its census named; the source's ceiling of 75 leaves room for that.
4. **IMPL-1 changes declarations only.** No test body, no assertion and no `tests/gate_scope.py` byte changes; a corpus sweep moved to `whole-tree` runs exactly as before in the whole-tree gate, which already ran it.
5. **IMPL-2 updates the run's own record of what it integrated.** The context step's commits are the round's integration, so they join the effective `--integration-path` / `--integration-repair` set and the capture is refreshed before `collect`; nothing relaxes `admitted-state --probe` ownership.
6. **IMPL-4 keeps every tested phrase where it is.** Many test modules — among them the reader modules Agent 1 owns — read the three skills' text, so IMPL-4 moves or tightens only text no test reads, and cites each new reference from its skill on demand. It edits no test.
7. **Recorded values belong to the final integration.** IMPL-4's three skills are on mandatory context paths. The integration re-records the context figures once, through `close-round --final`'s own `context` step (`## Open at planning`).
8. **Tiers.** IMPL-1 is `standard`: a measured, declaration-only move inside test code. IMPL-2 and IMPL-3 are `high` (one agent, one tier): IMPL-2 changes how the final close proves what it integrated, which every later round's readiness depends on. IMPL-4 is `high`: removing 1,600–2,000 B from each of three normative skills without dropping a rule is judgment work.
9. **No consumer and no `docs/` history is touched.** No card or test reads a consumer repository, and no committed artifact under `docs/` changes.

## Open at planning

- **The context re-record, at the final integration.** IMPL-4 changes three mandatory-path skills, so recorded figures move. No writer runs the re-record; a `tests.test_skill_behaviour`, `tests.test_context_budget_rerecord` or `tests.test_version_consistency` failure naming only recorded context figures is expected in Agent 3's own runs. `close-round --final`'s `context` and `commit` steps re-record and commit them (two passes). The running close-round process loaded `tools/wave_driver.py` before IMPL-2 was integrated, so this round's first final close may still fail at `readiness` exactly as E-05 records; the coordinator then re-runs it with the context paths declared, as B-2 did.
- **The orchestration-code cap, at the final integration.** Only IMPL-2 and IMPL-3 add bytes to `tools/*.py` (67,400 B of headroom). `python3 tools/skill_payload_budget.py` runs once at the integration commit; a breach is repaired by trimming the round's own code, never by raising `ORCHESTRATION_CODE_CAP_BYTES` (B-05).
- **The wall clock is an observation, not a criterion.** The integration owner reports the run of record's `Ran … in …` line and module core-seconds beside the base's (base item 7) and a re-run of base item 4's dispatch timing; no Definition of Done compares seconds.
- **Coverage floors.** A floor read below its threshold at the final integration is a gate failure for the round's repair; no floor is lowered.
- **`shellcheck` is installed** (`/opt/homebrew/bin/shellcheck` 0.12.0, E-10), so "the published quality block" is `CLAUDE.md`'s whole block, `shellcheck` line included.
- **Blocker mode** (`G-426`). Before the wave, the final close or the verifier, check whether a hotfix is in flight; while one is, start none of them.
- **No release step.** `version.txt`, `CHANGELOG.md`, the `CLAUDE.md` `- Version:` line, merge to `main`, `./install.sh` and push stay with the operator (B-05).

**Outside this guide's scope, named so their absence is not read as completion:** every other open ref of the open set at emission (none in this source's lineage), measurement repair (P2), and Claude Code routing.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-01` | IMPL-1 changes the `gate_scope` declarations of the reader modules `tools/lifecycle_gate_dispatch.py`'s `GATE_COMMANDS` launches with `LIFECYCLE_GATE_SCOPE=staged-artifact` on every staged commit, and the census exemptions `tests/test_round_evidence.py` reads | `OP-01`'s reading; IMPL-1's kept-tests, rule and census readings | Orchestrator integration owner |
| `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-02` | IMPL-2 changes `close()` in `tools/wave_driver.py`, which `close-round --final` runs before its `readiness` step and its `handover.md` writer | `OP-02`'s reading; IMPL-2's test class | Orchestrator integration owner, whose own final close is the first live use |
| `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-03` | IMPL-3 changes `close_round()`'s `handover.md` writer in `tools/wave_driver.py`, which every final close writes and the next orchestrator session reads | `OP-03`'s reading; IMPL-3's test class | Orchestrator integration owner, whose own final close writes the first such handover |
| `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-04` | IMPL-4 edits the three skills every `/impl-guide`, `/impl-verify` and `/start-impl` invocation loads | `OP-04`'s reading; IMPL-4's budget reading | Orchestrator integration owner, at the final integration for the context re-record |

## Cards

### IMPL-1: finish the staged-gate reclassification — every staged-selected reader test whose outcome cannot depend on the staged subject is declared `whole-tree`, leaving at most 75 staged-selected tests, with no test deleted

**Source:** `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — staged gate scope
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_goal_loop_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_report_content_contract_3.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_runtime_execution_contract.py`
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,869 tests across 189 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `36addf8ae65d77b5785cba910c3a610ed6b6b74c` on this host by the 16.12.78 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_finding_guard 34.2 s, tests.test_finding_guard_2 31.8 s, tests.test_falsifiable_card_contract 5.1 s, tests.test_goal_loop_contract 1.0 s, tests.test_lightweight_contract 13.4 s, tests.test_report_content_contract 25.7 s, tests.test_report_content_contract_2 18.3 s, tests.test_report_content_contract_3 49.6 s, tests.test_review_cycle_change_brief_contract 0.7 s, tests.test_runtime_execution_contract 7.6 s, tests.test_round_evidence 116.6 s, tests.test_gate_scope 0.4 s, tests.test_foreign_repo_gate 27.2 s, tests.test_lifecycle_gate_dispatch 81.2 s

#### Context

`tests/gate_scope.py` defines `whole-tree` as a test whose subject is the reader itself — synthetic fixtures, mutation controls, parser unit tests. After Package B-2, 184 of the eleven reader modules' 1,519 tests are still selected by the staged gate on every staged commit (E-03, E-04), and every E2E `dispatcher_commit()` pays for them (E-02: seven concurrent reader batches of 18–25 s each). Base item 3 measured which of them can speak about the staged subject: 52 do; 132 are synthetic fixtures or sweeps over this repository's own files, and their outcome is the same whatever is staged.

#### Reading at guide time

`docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-01` — Read how: `python3 -c "import os,pathlib as P,subprocess as S,sys,tempfile as T,unittest;sys.path.insert(0,\".\");from tools import lifecycle_gate_dispatch as D;mods=[\"tests.test_finding_guard\",\"tests.test_finding_guard_2\",\"tests.test_falsifiable_card_contract\",\"tests.test_goal_loop_contract\",\"tests.test_lightweight_contract\",\"tests.test_report_content_contract\",\"tests.test_report_content_contract_2\",\"tests.test_report_content_contract_3\",\"tests.test_review_cycle_change_brief_contract\",\"tests.test_runtime_execution_contract\",\"tests.test_gate_reader_scope_contract\"];orig=S.Popen;exec(\"def spy(args,*a,**kw):\\n kw.setdefault(\x27stdout\x27,S.DEVNULL);kw.setdefault(\x27stderr\x27,S.DEVNULL)\\n return orig(args,*a,**kw)\");td=T.TemporaryDirectory();r=P.Path(td.name);S.run([\"git\",\"init\",\"-q\"],cwd=r,check=True);S.run([\"git\",\"config\",\"user.email\",\"t@e\"],cwd=r,check=True);S.run([\"git\",\"config\",\"user.name\",\"t\"],cwd=r,check=True);(r/\"README.md\").write_text(\"hi\\n\");S.run([\"git\",\"add\",\"README.md\"],cwd=r,check=True);S.run([\"git\",\"commit\",\"-q\",\"-m\",\"init\"],cwd=r,check=True);(r/\"docs\").mkdir();(r/\"docs/note.md\").write_text(\"# Note\\n\");S.run([\"git\",\"add\",\"docs/note.md\"],cwd=r,check=True);S.Popen=spy;plan,res=D.dispatch_staged(r);S.Popen=orig;td.cleanup();os.environ.pop(\"LIFECYCLE_GATE_SCOPE\",None);L=unittest.TestLoader();whole=staged=audit_staged=0;exec(\"def walk(s):\\n for x in s:\\n  if isinstance(x,unittest.TestSuite): yield from walk(x)\\n  else: yield x\");exec(\"for m in mods:\\n for t in walk(L.loadTestsFromName(m)):\\n  whole+=1\\n  fn=getattr(t,t._testMethodName)\\n  sc=getattr(fn,\x27lifecycle_gate_scopes\x27,None) or getattr(type(t),\x27lifecycle_gate_scopes\x27,None)\\n  if sc is None or any(v!=\x27whole-tree\x27 for v in sc):\\n   staged+=1\\n   if t._testMethodName==\x27test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record\x27: audit_staged=1\");print(all(x.returncode==0 for x in res) and len(res)==8,staged,whole,audit_staged)"` — from the toolkit root

Value at emission: `True 184 1519 1` at `36addf8a`; target: `True`, staged-selected count at most `75`, whole-tree total at least `1519`, and `audit_staged` equal to `0`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It dispatches a staged note through all eight gates, then counts, over the eleven reader modules, the tests the staged gate selects, all their tests, and whether the named self-audit is still staged-selected. Re-run at the planning base it prints the value at emission.

#### What to do

1. Run base item 3's rule from the repository root: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b3/.plumbrule/tmp.noindex/evidence/b3-20261208/staged_rule.py <out.json>`. Its rows with `"keep": false` are the move set; the base's set is `…/evidence/b3-20261208/staged-rule-base.json`.
2. For every test in the move set, replace its declaration with `@gate_scope(WHOLE_TREE_SCOPE)` — on the method, or on the class when every test the class declares moves (a class-level declaration a method does not override). Change no test body, no assertion and no declaration of a test the rule keeps. Never edit `tests/test_gate_reader_scope_contract.py` and never touch its two pinned classes.
3. Run `python3 -m unittest tests.test_round_evidence.ReceiptRoleCensusTests`. For every whole-tree test it reports `unclassified` because the move put a live `git log` / `git ls-files` read under `whole-tree`, add a `RECEIPT_ROLE_EXEMPTIONS` entry in `tests/test_round_evidence.py` (class-level where every test of the class qualifies) whose reason states why no committed report reaches its assertions — a synthetic record, a fixture repository, or this repository's own files — as Package B-2's integration did (`3a216f68`).
4. Run each module this card owns whole (no selector) and under `LIFECYCLE_GATE_SCOPE=staged-artifact` and `LIFECYCLE_GATE_SCOPE=whole-tree`, plus `tests.test_gate_reader_scope_contract`, `tests.test_gate_scope`, `tests.test_foreign_repo_gate` and `tests.test_lifecycle_gate_dispatch` by name. A census that pins a moved test's class is fixed by updating the figure it asserts — or, when the census exists to keep that test staged, by keeping that one test staged and naming the census in your report. Never delete a test or weaken an assertion.

Reuse: `grep -n "def misdeclared_corpus_sweeps\|CORPUS_SUBJECT_HELPERS =" tests/test_gate_reader_scope_contract.py` → the guard rule (a) reads; `grep -n "^RECEIPT_ROLE_EXEMPTIONS\|class ReceiptRoleCensusTests" tests/test_round_evidence.py` → the census and its exemption table.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_goal_loop_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_report_content_contract_3.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_round_evidence.py`, `tests/test_gate_scope.py`, `tests/test_foreign_repo_gate.py`, `tests/test_lifecycle_gate_dispatch.py`
- New files: none
- Dependencies: none
- `OP-01`'s `Area` names nine of these reader modules and `tests/test_round_evidence.py`; `tests/test_finding_guard_2.py` joins with its parent module, which the plan's ownership check assigns together; the last three are owned only so a census pinning a moved test can be corrected, and stay byte-unchanged otherwise. Module `tests.test_gate_reader_scope_contract` and `tests/gate_scope.py` stay byte-unchanged.
- Whole-tree readers this change reaches, run by name: tests.test_lifecycle_gate_dispatch, tests.test_foreign_repo_gate, tests.test_gate_scope, tests.test_gate_reader_scope_contract, tests.test_round_evidence.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import os,pathlib as P,subprocess as S,sys,tempfile as T,unittest;sys.path.insert(0,\".\");from tools import lifecycle_gate_dispatch as D;mods=[\"tests.test_finding_guard\",\"tests.test_finding_guard_2\",\"tests.test_falsifiable_card_contract\",\"tests.test_goal_loop_contract\",\"tests.test_lightweight_contract\",\"tests.test_report_content_contract\",\"tests.test_report_content_contract_2\",\"tests.test_report_content_contract_3\",\"tests.test_review_cycle_change_brief_contract\",\"tests.test_runtime_execution_contract\",\"tests.test_gate_reader_scope_contract\"];orig=S.Popen;exec(\"def spy(args,*a,**kw):\\n kw.setdefault(\x27stdout\x27,S.DEVNULL);kw.setdefault(\x27stderr\x27,S.DEVNULL)\\n return orig(args,*a,**kw)\");td=T.TemporaryDirectory();r=P.Path(td.name);S.run([\"git\",\"init\",\"-q\"],cwd=r,check=True);S.run([\"git\",\"config\",\"user.email\",\"t@e\"],cwd=r,check=True);S.run([\"git\",\"config\",\"user.name\",\"t\"],cwd=r,check=True);(r/\"README.md\").write_text(\"hi\\n\");S.run([\"git\",\"add\",\"README.md\"],cwd=r,check=True);S.run([\"git\",\"commit\",\"-q\",\"-m\",\"init\"],cwd=r,check=True);(r/\"docs\").mkdir();(r/\"docs/note.md\").write_text(\"# Note\\n\");S.run([\"git\",\"add\",\"docs/note.md\"],cwd=r,check=True);S.Popen=spy;plan,res=D.dispatch_staged(r);S.Popen=orig;td.cleanup();os.environ.pop(\"LIFECYCLE_GATE_SCOPE\",None);L=unittest.TestLoader();whole=staged=audit_staged=0;exec(\"def walk(s):\\n for x in s:\\n  if isinstance(x,unittest.TestSuite): yield from walk(x)\\n  else: yield x\");exec(\"for m in mods:\\n for t in walk(L.loadTestsFromName(m)):\\n  whole+=1\\n  fn=getattr(t,t._testMethodName)\\n  sc=getattr(fn,\x27lifecycle_gate_scopes\x27,None) or getattr(type(t),\x27lifecycle_gate_scopes\x27,None)\\n  if sc is None or any(v!=\x27whole-tree\x27 for v in sc):\\n   staged+=1\\n   if t._testMethodName==\x27test_no_tracked_test_module_commits_an_unclassifiable_lifecycle_record\x27: audit_staged=1\");print(all(x.returncode==0 for x in res) and len(res)==8,staged,whole,audit_staged)"` prints `True`, a staged-selected count of at most `75`, a whole-tree total of at least `1519` and `0` at the round's result commit (`52` expected from base item 3); the planning base prints `True 184 1519 1`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='499eecbd9c9a2602dbeef4bc4386003b6cd97424';fs=['tests/test_'+m+'.py' for m in ('finding_guard','finding_guard_2','falsifiable_card_contract','goal_loop_contract','lightweight_contract','report_content_contract','report_content_contract_2','report_content_contract_3','review_cycle_change_brief_contract','runtime_execution_contract','gate_reader_scope_contract','round_evidence')];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `1769 0` at the round's result commit (every test method the base defines in the eleven reader modules and `tests/test_round_evidence.py` still exists, by module, class and name), as at the planning base.
- [ ] **Rule applied.** reading: `python3 /Users/botmateusz/workspaces/claude/claude-skills-b3/.plumbrule/tmp.noindex/evidence/b3-20261208/staged_rule.py /dev/null` prints `keep N move M failed F` with `N` at most `75` at the round's result commit, and each of the `M` tests still selected against the rule is named in the writer's report beside the census that keeps it (`M` is `0` when no census does); the planning base prints `keep 52 move 132 failed 2`.
- [ ] **Census green.** reading: `python3 -m unittest tests.test_round_evidence.ReceiptRoleCensusTests 2>&1 | tail -1` prints `OK` at the round's result commit, as at the planning base.
- [ ] **Pinned classes untouched.** judgment: `git diff 499eecbd -- tests/test_gate_reader_scope_contract.py tests/gate_scope.py` is empty at the round's result commit.
- [ ] **Surviving modules green.** judgment: every module in this card's Scope plus tests.test_gate_reader_scope_contract passes in the round's integrated whole-tree run, at its result commit, and each scoped reader module also passes under `LIFECYCLE_GATE_SCOPE=staged-artifact` and `whole-tree` in the writer's targeted run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A class whose tests split between kept and moved carries per-method declarations; a class-level declaration never silently re-declares a kept test.
- A moved corpus sweep still narrows through `staged_subject_paths()`; in the whole-tree gate no scope is set, so it reads its whole corpus exactly as before.
- `misdeclared_corpus_sweeps` stays green: the seven tests it pins are kept by rule (a).
- The staged gate over a staged note still exits 0 in all eight gates.

#### Test scenarios
- **Unit:** declaring a rule-(a) test `whole-tree` reddens `tests.test_gate_reader_scope_contract` by name; removing a new `RECEIPT_ROLE_EXEMPTIONS` entry reddens `ReceiptRoleCensusTests`.
- **Integration:** `dispatch_staged` over a staged note in a temporary repository exits 0 in eight gates while selecting at most 75 tests of the eleven reader modules.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: auto-admit the final close's own context commits — when `close()`'s `commit` step commits context re-record outputs, the integration paths, repairs, capture and `integration_head` follow them before `collect`, `readiness` and `handover.md`

**Source:** `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-02`
**Severity/Priority:** high
**Workstream:** B — close-round ergonomics
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,869 tests across 189 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `36addf8ae65d77b5785cba910c3a610ed6b6b74c` on this host by the 16.12.78 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_wave_driver 123.6 s, tests.test_wave_driver_2 213.8 s, tests.test_wave_driver_routes 20.6 s, tests.test_delivery_flow_e2e 233.1 s

#### Context

`close()` runs `integrate` — which writes `capture-integration.json` and sets `integration_head` — before `context` (`context_budget_rerecord.py apply --advance-provenance`) and `commit`, which commits pass 1's `context_staged_paths` and pass 2's `pass2_paths` (E-06). Those commits advance `HEAD`, but `integration_head`, the capture and the effective `--integration-path` / `--integration-repair` set stay at the pre-context state, so `close-round --final`'s `readiness` refuses on run 1 whenever a skill or `CLAUDE.md` changed (E-05: `only in the admitted tree (2): tests/fixtures/skill-behaviour/context-budget.json, tests/test_skill_behaviour.py`).

#### Reading at guide time

`docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-02` — Read how: `python3 -c "import json,os,sys,unittest.mock as M;sys.path.insert(0,\".\");from tests import test_wave_driver as T;c=T.CloseSinglePassTests(\"test_a_final_close_commits_the_re_record_the_context_step_wrote\");c.setUp();exec(\"try:\\n (c.root/\x27CLAUDE.md\x27).write_text(\x27orig\x27,encoding=\x27utf-8\x27);T.git(c.root,\x27add\x27,\x27--\x27,\x27CLAUDE.md\x27);T.git(c.root,\x27commit\x27,\x27--quiet\x27,\x27--message\x27,\x27ctx\x27);c.base=T.git(c.root,\x27rev-parse\x27,\x27HEAD\x27);li=c.records_root/\x27run-1\x27/\x27launch-input.json\x27;d=json.loads(li.read_text(encoding=\x27utf-8\x27));d[\x27base\x27]=c.base;li.write_text(json.dumps(d),encoding=\x27utf-8\x27)\\n with M.patch.dict(os.environ,{\x27WAVE_DRIVER_STUB_RERECORD_PATH\x27:\x27CLAUDE.md\x27,\x27WAVE_DRIVER_STUB_RERECORD_UNSTAGED\x27:\x271\x27,\x27WAVE_DRIVER_STUB_COMMIT_INDEX\x27:\x271\x27}):\\n  code,res=c.close(\x27--final\x27,omit_default_skips=(\x27context\x27,\x27commit\x27))\\n head=T.git(c.root,\x27rev-parse\x27,\x27HEAD\x27)\\n cols=[x[\x27argv\x27] for x in c.calls() if x[\x27tool\x27]==\x27round_evidence.py\x27 and x[\x27argv\x27][:1]==[\x27collect\x27]]\\n last=cols[-1] if cols else []\\n has_ip=sum(a==\x27--integration-path\x27 and b==\x27CLAUDE.md\x27 for a,b in zip(last,last[1:]))\\n print(code==0 and res.get(\x27status\x27)==\x27ok\x27,res.get(\x27integration_head\x27)==head,has_ip)\\nfinally:\\n c.doCleanups()\")"` — from the toolkit root

Value at emission: `True False 0` at `36addf8a`; target: `True True 1`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It runs the final close of `CloseSinglePassTests` in `tests/test_wave_driver.py` — `close()` of `tools/wave_driver.py` — with a stubbed unstaged context re-record of `CLAUDE.md` and prints whether the close is `ok`, whether `integration_head` equals the post-context `HEAD`, and how many `--integration-path CLAUDE.md` pairs the last `round_evidence.py collect` call received. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `close()` of `tools/wave_driver.py`, after the `commit` step commits context re-record outputs (pass 1's `context_staged_paths`, pass 2's `pass2_paths`, or both), merge every committed context path that the caller's `inputs.integration_paths` does not already name into an effective integration-path list, and give each the repair reason `context_budget_rerecord.py apply --advance-provenance` in an effective integration-repair list; a caller-declared path keeps the caller's own reason.
2. Before `collect` runs, refresh `capture-integration.json` for the post-context `HEAD` — superseding the pre-context capture under the same `capture-integration.superseded-…` naming `integrate` already uses — and set `integration_head` to that `HEAD`.
3. Propagate the effective paths, repairs and `integration_head` into `collect`, into `close_round()`'s `readiness` step and into the `launch-verify` flags `handover.md` prints, and return them in `close()`'s result so `close_round()` reads them from there.
4. Add `CloseContextIntegrationTests` to `tests/test_wave_driver.py` on the existing stub fixture: a pass-1-only context commit and a pass-1-plus-pass-2 commit each end `ok`, with `integration_head` equal to `HEAD`, the committed paths in the last `collect` call's `--integration-path` arguments with the named reason, the pre-context capture superseded, and a caller-declared path not duplicated. Keep `CloseSinglePassTests` and every existing test green unchanged.

Reuse: `grep -n "context_staged_paths\|pass2_paths\|capture-integration.superseded\|def collect_and_write" tools/wave_driver.py` → the steps this card joins; `grep -n "WAVE_DRIVER_STUB_RERECORD" tests/test_wave_driver.py` → the stub the tests drive.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`
- New files: none
- Dependencies: none
- `OP-02`'s `Area` names these three paths. IMPL-3 changes the same files in the same agent, after this card.
- Whole-tree readers this change reaches, run by name: tests.test_wave_driver, tests.test_wave_driver_2, tests.test_wave_driver_routes, tests.test_delivery_flow_e2e.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import json,os,sys,unittest.mock as M;sys.path.insert(0,\".\");from tests import test_wave_driver as T;c=T.CloseSinglePassTests(\"test_a_final_close_commits_the_re_record_the_context_step_wrote\");c.setUp();exec(\"try:\\n (c.root/\x27CLAUDE.md\x27).write_text(\x27orig\x27,encoding=\x27utf-8\x27);T.git(c.root,\x27add\x27,\x27--\x27,\x27CLAUDE.md\x27);T.git(c.root,\x27commit\x27,\x27--quiet\x27,\x27--message\x27,\x27ctx\x27);c.base=T.git(c.root,\x27rev-parse\x27,\x27HEAD\x27);li=c.records_root/\x27run-1\x27/\x27launch-input.json\x27;d=json.loads(li.read_text(encoding=\x27utf-8\x27));d[\x27base\x27]=c.base;li.write_text(json.dumps(d),encoding=\x27utf-8\x27)\\n with M.patch.dict(os.environ,{\x27WAVE_DRIVER_STUB_RERECORD_PATH\x27:\x27CLAUDE.md\x27,\x27WAVE_DRIVER_STUB_RERECORD_UNSTAGED\x27:\x271\x27,\x27WAVE_DRIVER_STUB_COMMIT_INDEX\x27:\x271\x27}):\\n  code,res=c.close(\x27--final\x27,omit_default_skips=(\x27context\x27,\x27commit\x27))\\n head=T.git(c.root,\x27rev-parse\x27,\x27HEAD\x27)\\n cols=[x[\x27argv\x27] for x in c.calls() if x[\x27tool\x27]==\x27round_evidence.py\x27 and x[\x27argv\x27][:1]==[\x27collect\x27]]\\n last=cols[-1] if cols else []\\n has_ip=sum(a==\x27--integration-path\x27 and b==\x27CLAUDE.md\x27 for a,b in zip(last,last[1:]))\\n print(code==0 and res.get(\x27status\x27)==\x27ok\x27,res.get(\x27integration_head\x27)==head,has_ip)\\nfinally:\\n c.doCleanups()\")"` prints `True True 1` at the round's result commit; the planning base prints `True False 0`.
- [ ] **Both pass shapes covered.** reading: `python3 -m unittest tests.test_wave_driver.CloseContextIntegrationTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **No test deleted.** reading: `python3 -c "import ast,pathlib as P,subprocess as S;B='499eecbd9c9a2602dbeef4bc4386003b6cd97424';fs=['tests/test_wave_driver.py','tests/test_wave_driver_2.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"` prints `344 0` at the round's result commit, as at the planning base.
- [ ] **Ownership unrelaxed.** judgment: the diff changes no `admitted-state --probe` argument or ownership rule; only the context step's own committed paths enter the effective integration set.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A final close whose `context` step changes nothing adds no path and leaves `integration_head` at the `integrate` step's value.
- A caller who already declared `CLAUDE.md` with its own reason keeps that reason and gets no duplicate pair.
- A resumed close whose context outputs were already committed (the `commit` step's `done: nothing is staged` branch) still reports the paths the earlier pass committed for this run, or none, never a stale capture.
- A non-final close runs no `context` step and is unchanged.

#### Test scenarios
- **Unit:** dropping the capture refresh leaves `integration_head` at the pre-context commit and fails the pass-1 test; dropping the path merge leaves the last `collect` call without `--integration-path CLAUDE.md`.
- **Integration:** `CloseSinglePassTests`' final close with `WAVE_DRIVER_STUB_RERECORD_PATH=CLAUDE.md` ends `ok` with `integration_head == HEAD`.

#### Dependencies
- Blocked by: none
- Blocks: IMPL-3 (same files, same agent)

### IMPL-3: hand over the whole post-close sequence — a final `close-round`'s `handover.md` keeps `## Next command` and appends `## Post-close sequence` with `report-kit`, the signer launch, `report-author`, `round_close.py report` and `launch-verify`

**Source:** `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-03`
**Severity/Priority:** high
**Workstream:** B — close-round ergonomics
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,869 tests across 189 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `36addf8ae65d77b5785cba910c3a610ed6b6b74c` on this host by the 16.12.78 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_wave_driver 123.6 s, tests.test_wave_driver_2 213.8 s, tests.test_wave_driver_routes 20.6 s, tests.test_delivery_flow_e2e 233.1 s

#### Context

A final close's `handover.md` names only `launch-verify` (E-08), so after a compaction or across rounds the coordinator re-derives `report-kit`, the signer Workflow launch with `args.launchedAt`, `report-author` and `round_close.py report` from its own transcript: 16 searches and six refusal kinds in B-1, repeated in B-2 (E-07). `CloseRoundTests.handover()` reads the first fenced block after `## Next command` as the `launch-verify` command, so a new section after it keeps every existing reader.

#### Reading at guide time

`docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-03` — Read how: `python3 -c "import sys;sys.path.insert(0,\".\");from tests import test_wave_driver_2 as T;c=T.CloseRoundTests(\"test_close_round_isolated_mode_carries_neither_shared_flag\");c.setUp();exec(\"try:\\n code,res,_err=c.close_round(\x27--final\x27)\\n toks=(c.run_dir/\x27close-round\x27/\x27handover.md\x27).read_text(encoding=\x27utf-8\x27).split()\\n rk=sum(t==\x27report-kit\x27 for t in toks)>=1\\n ra=sum(t==\x27report-author\x27 for t in toks)>=1\\n rp=sum(a==\x27report\x27 and b==\x27--root\x27 for a,b in zip(toks,toks[1:]))>=1\\n lv=sum(t==\x27launch-verify\x27 for t in toks)>=1\\n print(code==0 and res.get(\x27status\x27)==\x27ok\x27,rk,ra,rp,lv)\\nfinally:\\n c.doCleanups()\")"` — from the toolkit root

Value at emission: `True False False False True` at `36addf8a`; target: `True True True True True`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It runs the final close of `CloseRoundTests` in `tests/test_wave_driver_2.py` — the `handover.md` writer of `tools/wave_driver.py` — and prints whether it is `ok` and whether the handover's tokens include `report-kit`, `report-author`, `report --root` and `launch-verify`. Re-run at the planning base it prints the value at emission.

#### What to do

1. In `close_round()`'s `handover.md` writer, leave `## Next command` and its fenced `launch-verify` block byte-compatible, and on a final close append `## Post-close sequence` after it: an ordered list of (1) `python3 <tools>/round_close.py report-kit` with `--root`, `--guide`, `--run-dir`, every `--collection`, `--runtime` and an `--output-dir <report-kit directory>` placeholder; (2) a signer launch note naming the generated `signer-run/signer.workflow.js`, its `args.launchedAt` (milliseconds at launch) and the transcript directory the next step reads; (3) `round_close.py report-author` with `--role signer`, `--resolution`, `--native`, `--root`, `--draft`, `--artifact-path`, `--decisions` and `--required-readings`; (4) `round_close.py report` with `--root`, `--guide`, `--facts`, `--output`, `--message-file`, `--capture-base`, `--capture-output` and `--capture-owner`; and (5) the same `launch-verify` command as `## Next command`, with its `--integration-base`, `--collection`, `--gate-environment` and `--required-readings`. Resolve every path the close knows (root, tools, guide, run directory, collections, required-readings, gate environment, integrated head) and leave only what the close cannot know as a `<placeholder>`. Read the flag names from `tools/round_close.py`'s own argument parsers; change no CLI.
2. Add `PostCloseSequenceTests` to `tests/test_wave_driver_2.py`: a final close's handover carries the section after `## Next command` with the five commands in order, each with the flags above, every resolved path being the close's own; `handover()` still parses `## Next command` as before; a non-final close's handover carries no such section.

Reuse: `grep -n "## Next command\|next_command = \|handed_parts" tools/wave_driver.py` → the writer; `grep -n "def handover" tests/test_wave_driver_2.py` → the existing reader to keep green; `grep -n "add_parser(\"report-kit\"\|add_parser(\"report-author\"\|add_parser(\"report\"" tools/round_close.py` → the parsers whose flags the section names.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`
- New files: none
- Dependencies: IMPL-2 (same files, same agent)
- `OP-03`'s `Area` names `tools/wave_driver.py` and `tests/test_wave_driver_2.py`; `tests/test_wave_driver.py` is the agent's through IMPL-2. `tools/round_close.py` is read, never changed.
- Whole-tree readers this change reaches, run by name: tests.test_wave_driver, tests.test_wave_driver_2, tests.test_wave_driver_routes, tests.test_delivery_flow_e2e.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import sys;sys.path.insert(0,\".\");from tests import test_wave_driver_2 as T;c=T.CloseRoundTests(\"test_close_round_isolated_mode_carries_neither_shared_flag\");c.setUp();exec(\"try:\\n code,res,_err=c.close_round(\x27--final\x27)\\n toks=(c.run_dir/\x27close-round\x27/\x27handover.md\x27).read_text(encoding=\x27utf-8\x27).split()\\n rk=sum(t==\x27report-kit\x27 for t in toks)>=1\\n ra=sum(t==\x27report-author\x27 for t in toks)>=1\\n rp=sum(a==\x27report\x27 and b==\x27--root\x27 for a,b in zip(toks,toks[1:]))>=1\\n lv=sum(t==\x27launch-verify\x27 for t in toks)>=1\\n print(code==0 and res.get(\x27status\x27)==\x27ok\x27,rk,ra,rp,lv)\\nfinally:\\n c.doCleanups()\")"` prints `True True True True True` at the round's result commit; the planning base prints `True False False False True`.
- [ ] **Sequence tested.** reading: `python3 -m unittest tests.test_wave_driver_2.PostCloseSequenceTests 2>&1 | tail -1` prints `OK` at the round's result commit; the planning base prints `FAILED (errors=1)`.
- [ ] **Existing handover readers.** judgment: `CloseRoundTests` and every other existing test of `tests.test_wave_driver_2` pass unchanged in the round's integrated whole-tree run.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A final close that failed before `collect` still writes `## Post-close sequence`, naming the commands the coordinator runs once the close succeeds; a non-final close writes none.
- A path containing spaces is shell-quoted exactly as `## Next command` quotes it.
- A run with earlier waves lists every earlier collection in the `report-kit` and `launch-verify` commands, in the same order `## Next command` does.

#### Test scenarios
- **Unit:** removing the section reddens `PostCloseSequenceTests`; moving it before `## Next command` reddens the existing `handover()` parse.
- **Integration:** a final `close-round` writes a handover whose five commands name the close's own run directory and collections.

#### Dependencies
- Blocked by: IMPL-2
- Blocks: nothing

### IMPL-4: restore 2,000 B of headroom — `impl-guide/SKILL.md`, `impl-verify/SKILL.md` and `start-impl/SKILL.md` each at or under 46,000 B, their static templates, checklists or worked examples moved to on-demand `references/` files, every rule and tested phrase kept

**Source:** `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-04`
**Severity/Priority:** medium
**Workstream:** C — skill headroom
**Wave:** 1
**Reasoning tier:** high
**Critical business path:** none — this repository's record declares no running application (`docs/plumbrule/critical-paths.md`)
**Test baseline:** 6,869 tests across 189 modules, 0 failed, `python3 tools/concurrent_test_run.py`, measured at `36addf8ae65d77b5785cba910c3a610ed6b6b74c` on this host by the 16.12.78 release gate; the round's own integrated whole-tree run, at its result commit, is its measurement. Seconds read from `~/.local/state/plumbrule/gate-timings.jsonl` at `jobs` 18, retained only to size the run. modules: tests.test_skill_behaviour 9.4 s, tests.test_skill_payload_budget 0.3 s, tests.test_version_consistency 0.4 s, tests.test_context_budget_rerecord 25.7 s, tests.test_lightweight_contract 13.4 s, tests.test_runtime_execution_contract 7.6 s, tests.test_falsifiable_card_contract 5.1 s, tests.test_report_content_contract 25.7 s, tests.test_report_content_contract_2 18.3 s, tests.test_report_content_contract_3 49.6 s

#### Context

The three core delivery skills sit under the 500 B headroom floor beneath the 48,000 B target (E-09): `impl-guide/SKILL.md` 47,952 B (48 B left, a live `headroom:` warning), `impl-verify/SKILL.md` 47,667 B and `start-impl/SKILL.md` 47,614 B. The target cannot be re-derived without exceeding the 50,000 B hard cap, so the bytes have to leave the skills.

#### Reading at guide time

`docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-04` — Read how: `python3 -c "import pathlib as P;print(*(len(P.Path(p).read_bytes()) for p in (\"impl-guide/SKILL.md\",\"impl-verify/SKILL.md\",\"start-impl/SKILL.md\")))"` — from the toolkit root

Value at emission: `47952 47667 47614` at `36addf8a`; target: all three values at most `46000`

The two lines above are the source cell and its value, verbatim, behind the ref and a `Read how:` label. It prints the three skills' UTF-8 byte sizes. Re-run at the planning base it prints the value at emission.

#### What to do

1. For each of the three skills, move at least the bytes above 46,000 B (`impl-guide/SKILL.md` ≥ 1,952 B, `impl-verify/SKILL.md` ≥ 1,667 B, `start-impl/SKILL.md` ≥ 1,614 B) out of the skill: static report or card template detail, verbose checklists or worked examples into a new on-demand reference — `references/impl-guide-templates.md`, `references/impl-verify-templates.md`, `references/start-impl-templates.md` — or tighten wording that restates a rule another line of the same skill already states. Keep every normative rule, step and pointer.
2. Cite each new reference from its skill where the moved text was, on demand (when the step that needs it runs), not as an unconditional read on the skill's mandatory path, and keep any citation the skill's version-display line requires.
3. Before moving any text, find whether a test reads it: `grep -rn "<skill>/SKILL.md" tests/*.py` names the readers, and running those modules after the move is the check. Text a test reads stays in the skill; this card edits no test. A failure in `tests.test_skill_behaviour`, `tests.test_context_budget_rerecord` or `tests.test_version_consistency` that names only recorded context figures is expected and belongs to the final integration.
4. Run `python3 tools/skill_payload_budget.py` and every test module that reads one of the three skills: `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_falsifiable_card_contract`, `tests.test_runtime_execution_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_report_content_contract_3`, `tests.test_report_preflight`, `tests.test_round_close`, `tests.test_round_evidence`, `tests.test_worker_terminal_record`, `tests.test_context_packet`, `tests.test_artifact_roots`, `tests.test_full_measurements_contract`, `tests.test_prototype_delivery_handoff_contract`, `tests.test_tests_review_contract` and `tests.test_lifecycle_gate_dispatch`.

Reuse: `python3 tools/skill_payload_budget.py` → sizes and the `headroom:` floor; `grep -n "^## \|^### \|^\`\`\`" impl-guide/SKILL.md impl-verify/SKILL.md start-impl/SKILL.md` → the section maps.

A check your sandbox refuses is a pending check through `tools/writer_checks.py`, never a card failure.

#### Scope
- Files: `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `start-impl/SKILL.md`
- New files: `references/impl-guide-templates.md`, `references/impl-verify-templates.md`, `references/start-impl-templates.md`
- Dependencies: none
- `OP-04`'s `Area` names the three skills and on-demand references under `references/`. The recorded context figures in `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md` move with these bytes and are the final integration's (`## Open at planning`), not this card's. A new reference this card does not need is not created.
- Whole-tree readers this change reaches, run by name: the modules of step 4.

#### Definition of Done
- [ ] **At target.** reading: `python3 -c "import pathlib as P;print(*(len(P.Path(p).read_bytes()) for p in (\"impl-guide/SKILL.md\",\"impl-verify/SKILL.md\",\"start-impl/SKILL.md\")))"` prints three values each at most `46000` at the round's result commit; the planning base prints `47952 47667 47614`.
- [ ] **No headroom warning.** reading: `python3 -c "import subprocess as S;r=S.run(['python3','tools/skill_payload_budget.py'],capture_output=True,text=True);print(r.returncode,sum(l.startswith('headroom:') for l in (r.stdout+r.stderr).splitlines()))"` prints `0 0` at the round's result commit; the planning base prints `0 1`.
- [ ] **Rules kept.** judgment: every normative sentence removed from a skill appears, unchanged in meaning, in the skill or in a reference the skill cites at that point; the writer's report lists each moved block with its new home.
- [ ] **No test edited.** judgment: the agent's diff touches no `tests/` path.
- [ ] **Existing tests.** judgment: every existing test passes; the round's integrated whole-tree run, at its result commit, is the reading of record.
- [ ] **Lint and types.** judgment: `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` exit 0.
- [ ] **Local gate block.** judgment: `CLAUDE.md`'s published quality block passes at the round's result commit, run once by the integration owner.

#### Edge cases
- A template a test parses from the skill (a fenced block, a field label) stays in the skill even when it is the largest static block.
- A new reference is cited conditionally, so it does not join a family's mandatory path; if a test classifies it as mandatory, the recorded figure moves at the final integration rather than the citation being hidden.
- No other skill crosses 48,000 B; the cap and target are unchanged.

#### Test scenarios
- **Unit:** `tests.test_skill_payload_budget` and `tests.test_lightweight_contract` pass with the new references cited.
- **Integration:** the integrated whole-tree run, after the final close re-records the context figures, is green.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first, and split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verify completes one round, and a dirty exact repair starts the next one. Each agent owns its listed files, and no agent line carries a tier range. Each agent runs its cards at one tier; tier is an agent property and adds no wave boundary.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: staged gate scope** — IMPL-1 — files: `tests/test_finding_guard.py`, `tests/test_finding_guard_2.py`, `tests/test_falsifiable_card_contract.py`, `tests/test_goal_loop_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_report_content_contract.py`, `tests/test_report_content_contract_2.py`, `tests/test_report_content_contract_3.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_runtime_execution_contract.py`, `tests/test_round_evidence.py`, `tests/test_gate_scope.py`, `tests/test_foreign_repo_gate.py`, `tests/test_lifecycle_gate_dispatch.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: close-round ergonomics** — IMPL-2, IMPL-3 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py` — complexity: M — reasoning: high
- **Agent 3 — Workstream C: skill headroom** — IMPL-4 — files: `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `start-impl/SKILL.md`, `references/impl-guide-templates.md`, `references/impl-verify-templates.md`, `references/start-impl-templates.md` — complexity: M — reasoning: high

**Wave relations, derived pair by pair.** File ownership: the three agents' file sets are disjoint. Relation 1 (a measurement over a sibling's bytes): IMPL-4's byte readings are over its own three skills; IMPL-1's readings count tests and declarations in Agent 1's modules, to which neither sibling adds or removes a test. Relation 2 (extending a sibling's artifact): IMPL-2 and IMPL-3 change the same three files, so they share Agent 2, IMPL-2 first; no other card extends a sibling's artifact. Relation 3 (a value recorded elsewhere): the recorded context figures moved by IMPL-4 are the stated integration exception, re-recorded by the final close's own `context` step; the orchestration-code cap is moved by Agent 2 alone and read once at the integration commit; `RECEIPT_ROLE_EXEMPTIONS` is Agent 1's own file. Relation 4 (a post-removal subject): no card removes a path. Claims: no two cards' Definitions of Done are mutually unsatisfiable. Several of Agent 1's reader modules read the three skills' text; IMPL-4 keeps every phrase a test reads in place and IMPL-1 changes no test body, so neither card's readings depend on the other's bytes. IMPL-1's dispatch reading needs every reader green over a staged note, which IMPL-4's pinned-phrase rule keeps. Agent 2's modules are outside every reader gate.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 4 | M | standard, high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b3` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lane cells are this repository's declaration (`references/gate-depth.md`, `tools/gate_depth.py`): no gate point defaults to a shallower depth, and no recall comparison has admitted a `fast` or `wave` selection, so both read `full`.

**Worker targeted commands.** A worker runs its cards' own readings, each in its own invocation and each test module in its own process, plus the modules its Scope names by name and `python3 -m ruff format --check`, `python3 -m ruff check` and `python3 -m mypy` over its files.

**Not in a worker:** the whole suite; `python3 tools/context_budget_rerecord.py apply` in any form; a change to the orchestration-code cap or `TARGET_BYTES`; `./install.sh`; any change to `version.txt`, `CHANGELOG.md` or the `CLAUDE.md` `- Version:` line; any other repository, the consumer included; a real `agy`, `claude` or `codex`; any push or remote call.

**Environment.** Run every reading from the repository root with `unset PYTHONPATH VIRTUAL_ENV` and `/Users/botmateusz/.claude/skills-runtime/bin` then `/opt/homebrew/bin` first on `PATH`, so `python3` is the skills-runtime interpreter (Python 3.14.10), `shellcheck` resolves, and `node` is the host default.

**Runs and integration.** The coordinator names the records root, run IDs and executor flags at `prepare`; this guide fixes none. The final integration owns, in order: integrating the three writers' commits; the context re-record of `## Open at planning` through the final close's own `context` step; `python3 tools/skill_payload_budget.py` over the integrated tree, with the cap and `TARGET_BYTES` unchanged; the round's integrated whole-tree run, once, at the final integration commit, under the host gate lock on a quiet host with the host's default `node`; and `CLAUDE.md`'s published quality block, `shellcheck` included. The protected verifier launches with explicit model and effort after `protected_runtime_record.py --preflight` reads `ready`. At the closing verification-chain head, the owner of the source report re-runs the four readings, and Business-verify reads the Goal doc's BC-1 to BC-8.

## Handoff
- Source: `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md`
- Scope: `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-01`, `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-02`, `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-03`, `docs/audits/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics.md#OP-04`
- State: `planned`
- Evidence: `uncommitted`; planned at `499eecbd9c9a2602dbeef4bc4386003b6cd97424`, where every planning reading ran
- Next: `/start-impl docs/impl-guides/operator-findings-20261208-1436-b3-staged-e2e-speedup-and-close-round-ergonomics-impl-guide-20261208-1450.md`
