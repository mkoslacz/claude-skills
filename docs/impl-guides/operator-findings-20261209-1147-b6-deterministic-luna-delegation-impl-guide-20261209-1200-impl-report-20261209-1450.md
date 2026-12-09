# Implementation Report — operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md

**Source:** `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md`, `none`
**Delivery round:** 1 of 5

## Summary

- **Source guide:** `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md`
- **Source report:** `docs/audits/operator-findings-20261209-1147-b6-deterministic-luna-delegation.md` (OP-01 planned by IMPL-1, OP-02 by IMPL-2, OP-03 by IMPL-3, OP-04 by IMPL-4)
- **Goal doc:** `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200-goal.md`
- **First guide:** `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md`
- **Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261209-1200.md`
- **Severity floor:** low
- **Start profile:** default
- **Invocation mode:** initial/full
- **Verification feedback:** none — initial/full attempt
- **Previous verification-chain head:** `none`
- **Newest prior implementation evidence:** none — initial/full attempt
- **Attempted card subset:** `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-1`, `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-2`, `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-3`, `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-4`
- **Worker terminal receipts:** Nine canonical worker-terminal-receipt-v1 receipts, copied from the `receipts` of the merged collection /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b6-w3/close-round/merged-collection.json (close-round --final step `collect`: the four collections named by the signer brief, wave 1 collect.json, wave 2 collect.json, wave 3 operator-acts.json and wave 3 collect.json, plus the between-collections gap collection integration-collections/collection-between-collections-1.json), sorted by owner, compact sorted-key JSON. Card-carrying writers: af3d553a552abc7ca (Agent 1, IMPL-2), a98fe6404ca500bc7 (Agent 2, IMPL-3), aa95e1c30d17b3867 (Agent 3, IMPL-1) and a3c9b4c75748419d9 (Agent 4, IMPL-4); the other five receipts are cardless integration or operator-act owners. Receipts: [{"actual_changed_paths":["references/implementation-report-authorship.md","references/runtime-execution.md","tests/test_direct_runner_e2e.py"],"cards":["IMPL-4"],"collector_status":"normal","expected_base":"68fab033c2aa3138c97be494018faf91a21cf4fc","final_head":"1164108ec915c16ebba8f5081f7b1bc0a587a447","owner":"a3c9b4c75748419d9","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["tests/test_delegated_routing.py","tests/test_tier_honouring.py","tests/test_wave_driver.py","tools/delegated_routing.py","tools/tier_honouring.py","tools/wave_driver.py"],"cards":["IMPL-3"],"collector_status":"normal","expected_base":"94d8a8cf62b5774edd29fd239f78975e90e72afd","final_head":"1b91956167db7641db84b39d541faf7ddb21e834","owner":"a98fe6404ca500bc7","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["tests/test_delegated_pipeline_integrity.py","tests/test_delivery_flow_e2e.py","tests/test_lifecycle_path_census.py","tests/test_wave_driver.py","tests/test_wave_driver_2.py","tests/test_workflow_codex.py","tools/wave_driver.py","tools/workflow_codex.py"],"cards":["IMPL-1"],"collector_status":"normal","expected_base":"79c24c4452eb39c7e8490cba2bdcf4b41a8bb99f","final_head":"aa84f103305ad24c7023f92db1bb6a1cd2ee8ef7","owner":"aa95e1c30d17b3867","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["tests/test_workflow_codex.py","tests/test_workflow_codex_reports.py","tools/workflow_codex.py"],"cards":["IMPL-2"],"collector_status":"normal","expected_base":"94d8a8cf62b5774edd29fd239f78975e90e72afd","final_head":"eaaa845d63cee9d60cccc21c15bfab429ec09c40","owner":"af3d553a552abc7ca","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["tests/test_delegated_routing.py","tests/test_tier_honouring.py","tests/test_wave_driver.py","tests/test_workflow_codex.py","tests/test_workflow_codex_reports.py","tools/delegated_routing.py","tools/tier_honouring.py","tools/wave_driver.py","tools/workflow_codex.py"],"cards":[],"collector_status":"normal","expected_base":"94d8a8cf62b5774edd29fd239f78975e90e72afd","final_head":"0150e3c15f6a933dbf40b776b7c264f829d75214","owner":"orchestrator:integration-w1-0150e3c15f6a","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["tests/test_delegated_pipeline_integrity.py","tests/test_delivery_flow_e2e.py","tests/test_lifecycle_path_census.py","tests/test_wave_driver.py","tests/test_wave_driver_2.py","tests/test_workflow_codex.py","tools/wave_driver.py","tools/workflow_codex.py"],"cards":[],"collector_status":"normal","expected_base":"79c24c4452eb39c7e8490cba2bdcf4b41a8bb99f","final_head":"0b4ec746be23b58fd9aeadd6a6052f8b2938c710","owner":"orchestrator:integration-w2-0b4ec746be23","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["CLAUDE.md","references/implementation-report-authorship.md","references/runtime-execution.md","tests/fixtures/skill-behaviour/context-budget.json","tests/test_direct_runner_e2e.py","tests/test_skill_behaviour.py"],"cards":[],"collector_status":"normal","expected_base":"68fab033c2aa3138c97be494018faf91a21cf4fc","final_head":"12e59add645595b2f71f9c286d9007bd9e49f959","owner":"orchestrator:integration-w3-12e59add6455","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20261209-1200-ledger-20261209-1253.md"],"cards":[],"collector_status":"normal","expected_base":"0150e3c15f6a933dbf40b776b7c264f829d75214","final_head":"79c24c4452eb39c7e8490cba2bdcf4b41a8bb99f","owner":"orchestrator:launch-verify-gap-1","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"},{"actual_changed_paths":["docs/cycle-state/review-cycle-delivery-20261209-1200-ledger-20261209-1253.md"],"cards":[],"collector_status":"normal","expected_base":"0b4ec746be23b58fd9aeadd6a6052f8b2938c710","final_head":"68fab033c2aa3138c97be494018faf91a21cf4fc","owner":"orchestrator:operator-act-68fab033c2aa3138c97be494018faf91a21cf4fc","schema":"worker-terminal-receipt-v1","terminal_state":"complete","workspace_closeout":"clean"}]
- **Integration writer:** Integration owners of record, one per wave, taken by each close-round before collection with `round_evidence.py capture --expected-base <wave base> --integration-owner <owner>`: orchestrator:integration-w1-0150e3c15f6a (base 94d8a8cf62b5774edd29fd239f78975e90e72afd, head 0150e3c15f6a933dbf40b776b7c264f829d75214, 9 paths), orchestrator:integration-w2-0b4ec746be23 (base 79c24c4452eb39c7e8490cba2bdcf4b41a8bb99f, head 0b4ec746be23b58fd9aeadd6a6052f8b2938c710, 8 paths) and orchestrator:integration-w3-12e59add6455 (base 68fab033c2aa3138c97be494018faf91a21cf4fc, head 12e59add645595b2f71f9c286d9007bd9e49f959, 6 paths: CLAUDE.md, references/implementation-report-authorship.md, references/runtime-execution.md, tests/fixtures/skill-behaviour/context-budget.json, tests/test_direct_runner_e2e.py, tests/test_skill_behaviour.py). Two cycle-ledger-only orchestrator commits between waves are captured as orchestrator:launch-verify-gap-1 (79c24c44) and orchestrator:operator-act-68fab033c2aa3138c97be494018faf91a21cf4fc (68fab033), each one path: docs/cycle-state/review-cycle-delivery-20261209-1200-ledger-20261209-1253.md. This report's own commit takes a further integration capture at `round_close.py report --capture-base 12e59add645595b2f71f9c286d9007bd9e49f959 --capture-owner orchestrator:report`, after this commit.
- **Ownership result:** All nine receipts carry terminal_state complete, workspace_closeout clean and collector_status normal. Writer af3d553a552abc7ca changed exactly its three manifest-owned paths, a98fe6404ca500bc7 exactly its six, aa95e1c30d17b3867 exactly its eight and a3c9b4c75748419d9 exactly its three; each integration receipt's changed paths lie inside its declared integration set. The global changed-path union of the nine receipts is 20 paths and equals `git diff --name-only 94d8a8cf62b5774edd29fd239f78975e90e72afd 12e59add645595b2f71f9c286d9007bd9e49f959` in the toolkit worktree (set difference empty in both directions, measured by this author); no changed path lies outside a receipt. Workspace attribution: isolated worktrees, one per writer, each reclaimed after integration.
- **Wave gate exit status:** wave 1: 1 (marker present, log 432301B); wave 2: 1 (marker present, log 432871B); wave 3: 0 (marker present, log 18072B)
- **Installation:** tracked 32; claude skipped — install.sh did not run in this attempt: no skill directory was added or renamed (no SKILL.md or skill symlink changed) and the guide's B-05 forbids `./install.sh`; the installed links resolve into the primary checkout (`readlink ~/.claude/skills/start-impl` prints /Users/botmateusz/workspaces/claude/claude-skills/start-impl/, main at 007b80e9), so a changed tool reaches an installed skill only at the operator's release step; codex skipped — the same release step follows the verification
- **Result commit:** `12e59add645595b2f71f9c286d9007bd9e49f959`
- **Toolkit version:** 16.12.80
- **Runtime and workspace mode:** claude-code orchestrator (session 55241351-0c54-43e1-ab10-e676428386e2, model and effort not read by this author) in the linked worktree /Users/botmateusz/workspaces/claude/claude-skills-b6 on branch claude/b6-deterministic-luna-delegation-20261209. Three Workflow executions of native Claude writers, one wave each (wf_cc2b0414-878 wave 1 with two agents in parallel, wf_f06a7f53-fd2 wave 2 with one, wf_d6984fdd-344 wave 3 with one), launched through `wave_driver.py prepare` without an executor act (operator instruction: this package changes the delegated route, so its own writers are native); isolated worktree per writer under each run directory.
- **Reasoning tier applied:** Agent 1 (IMPL-2): tier standard, profile default, claude-sonnet-5-5 at high. Agent 2 (IMPL-3): tier high, profile default, claude-opus-5-5 at high. Agent 3 (IMPL-1): tier high, profile default, claude-opus-5-5 at high. Agent 4 (IMPL-4): tier standard, profile default, claude-sonnet-5-5 at high. Declared and requested model and effort are equal for every agent in each wave's tier-resolution.json (schema tier-resolution-v1, declared_at 2026-12-09T11:54:44Z, 12:32:26Z and 13:05:54Z); no decision ref or executor act applies, and no degradation, mixed-bundle uplift or off-table card occurred.
- **Agent bases:** Guide planning base 95e3da075255580ee48a03020026df0a0c8e3c12 (package commit cc997788a1095fcd5b4bd71aa3a6ef66414a8d49). Wave 1 base and every wave-1 receipt's expected_base 94d8a8cf62b5774edd29fd239f78975e90e72afd; wave 2 base 79c24c4452eb39c7e8490cba2bdcf4b41a8bb99f; wave 3 base 68fab033c2aa3138c97be494018faf91a21cf4fc (each a reservation commit `docs: reserve planned dispatch b6-wN ...`). Each agent's own return states the same base it started at (Agent 1 and 2 94d8a8cf, Agent 3 79c24c44, Agent 4 68fab033) with a clean `git status --porcelain`. Final heads: Agent 1 eaaa845d63cee9d60cccc21c15bfab429ec09c40, Agent 2 1b91956167db7641db84b39d541faf7ddb21e834, Agent 3 aa84f103305ad24c7023f92db1bb6a1cd2ee8ef7, Agent 4 1164108ec915c16ebba8f5081f7b1bc0a587a447. No base mismatch occurred.
- **Routing receipt:** Three dispatches (ledger rows b6-w1, b6-w2, b6-w3; feedback initial, cycle 0, kind planned, the guide's Internal redispatch limit 1 unspent), each a Workflow `agent()` call per writer with explicit model and effort read from launch.workflow.js (/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b6-wN/launch.workflow.js) and the retained *.meta.json records: wave 1 claude-sonnet-5-5 and claude-opus-5-5 at high, wave 2 claude-opus-5-5 at high, wave 3 claude-sonnet-5-5 at high; task class implementation, route native Claude Code, no executor act and no delegated stage. Expected base equals started HEAD for every writer; workspaces worktrees/A, B, C and D under each run directory. No fallback, escalation, resume or relaunch was used and there was no verdict owner in this attempt; the orchestrator owned each reservation commit, each integration and the final close. The close-round `close` step of each wave reported an empty delegated_admission (status complete, no delegated workstream).
- **Cost vector:** tokens: unavailable — the Workflow runtime reported no per-writer token or money totals that this author could read; the four writers' transcripts are retained under each run's records directory. money: unavailable. wall clock: wave 1 launched 2026-12-09T11:54:46Z and integrated 12:17:28Z; wave 2 launched 12:32:26Z, integrated 12:53:40Z; wave 3 launched 13:05:54Z, integrated 13:28:42Z; final whole-tree run 13:28:46Z to 13:38:07Z (the runner's own line `Ran 6976 tests in 424.0s`, the base's 488.4s is an observation, never a criterion), quality gates 13:38:07Z to 13:38:15Z. coordination: 3 launches (one Workflow each), 4 writer agents, 3 close-rounds (waves 1 and 2 non-final, wave 3 final), 1 integration repair commit (0150e3c1), 2 context re-record commits (b93a86d8, 12e59add), 2 operator-act or gap ledger collections, 0 retries; Prompt/context bytes: the four writer briefs total 221,702 B (52,553 + 57,890 + 58,843 + 52,416), and the mandatory-path context after this round is 194,326 B for the review family against a 214,000 B ceiling and 240,376 B for the delivery family against 266,000 B (tests/fixtures/skill-behaviour/context-budget.json). Handoffs, waits and per-attempt wall clock were not measured for every attempt, so no runtime-cost-receipt-v1 is embedded: a measured part of the run is not presented as the whole run's cost, and the answer is this full report.
- **Baseline tests:** `Ran 6924 tests in 488.4s across 190 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `95e3da075255580ee48a03020026df0a0c8e3c12` (the planning base; the guide's recorded baseline, taken by the coordinator outside the agent shell's sandbox, log planning-base-full.out). Admitted: the same command as `Final tests:` and that commit is an ancestor of the result commit (`git merge-base --is-ancestor 95e3da075255580ee48a03020026df0a0c8e3c12 12e59add645595b2f71f9c286d9007bd9e49f959` exits 0 in the toolkit worktree).
- **Final tests:** `Ran 6976 tests in 424.0s across 191 modules (0 failed)` (+52 against the baseline's 6924: `git diff -U0 95e3da075255580ee48a03020026df0a0c8e3c12 12e59add645595b2f71f9c286d9007bd9e49f959 -- tests` adds 44 `def test_` lines and removes none, and the 8 tests of `DirectRunnerE2ETests` run a second time in their layout-new sibling `NewDirectRunnerE2ETests`), measured at `12e59add645595b2f71f9c286d9007bd9e49f959` by `python3 tools/concurrent_test_run.py` (close-round --final step full-gate, exit 0, empty `Failing records:`, `LANE modules=11 differential=0 held=0 stale=0 flaky=0`).
- **Branch coverage (changed files):** Changed production files at the final close's quality gate 02 (combined Cover with branches, measured at 12e59add645595b2f71f9c286d9007bd9e49f959): tools/delegated_routing.py 95%, tools/tier_honouring.py 95%, tools/wave_driver.py 88%, tools/workflow_codex.py 84%; the other changed files are tests, references or recorded fixtures. A changed-line branch figure was not measured. Every published floor was met: references/finding_guard.py 94% (floor 91), tools/* 88% (83), references/scratch_workspace.py 88% (83), references/review-cycle-phase-contract.py 88% (85), references/learning_report_guard.py 98% (95).
- **Mutation score (changed files):** N/A — the published quality gates carry no mutation score and no run-probes mutation was owed (no Definition of Done bullet of the guide names a probe). Writer-reported controls, not a score: Agent 2 patched `delegated_routing.direct_run` to return False and its 12 new tests went red (10 failures, 4 errors); Agent 3 recorded that its re-run test also pins each brief copy's mtime because a marker-check mutation would otherwise stay green.
- **Managed-probe capacity evidence:** not applicable — no scratch_workspace.py run-probes owner was started in this attempt; Card walk and Probe results are the template's empty default
- **Managed-probe owner closeout:** not applicable — no managed-probe owner was allocated, so no role-qualified owner closeout exists
- **Source-integrity evidence:** Measured read-only by this author on 2026-12-09 at about 14:45 CET in the toolkit worktree /Users/botmateusz/workspaces/claude/claude-skills-b6 at HEAD 12e59add645595b2f71f9c286d9007bd9e49f959 (the result commit): `git status --porcelain | wc -l` prints 0; `git worktree list | wc -l` prints 14 (13 beyond the primary); `git tag -l 'impl-save/*' | wc -l` prints 255; `git branch --list 'worktree-wf_*' | wc -l` prints 1; `git for-each-ref | wc -l` prints 657; `git config --local --list | wc -l` prints 16. The four writer worktrees of this round are no longer registered (each close-round reclaimed its worktree after integration; wave 3 reclaimed 123,923,944 B). Tracked and untracked bytes, the index, local and shared Git config and refs were not captured before the attempt, so no whole-attempt before-and-after comparison exists beyond the integration captures' worktree lists.
- **Final post-join global audit:** `python3 references/scratch_workspace.py audit --repo . --assert-clean --json` in the toolkit worktree at 12e59add645595b2f71f9c286d9007bd9e49f959, exit 0: managed_path_count 0, managed_registered_count 0, logical_bytes 0, allocated_bytes 0, rows [], violations [], duplicate_owners [], registry_path_divergence [], common_directories [], private_object_stores []. `python3 references/finding_guard.py check --root . --base HEAD` (quality gate 06 of the final close) prints `finding guard: ok (2042 findings, 1850 cards, 82 open); 2140 artifacts in scope, 2140 Git-visible, 0 changed since the base`.
- **Total cards:** 4 | ✅ 4 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none — the four cards have four source findings, four components and four agents; they share no root cause (the guide chose one card per finding)

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-1` | implemented | Commit `0b4ec746` (writer head `aa84f103`), result `12e59add`. Reading 1 prints `True True True True` (base `False False False False`); `tests.test_workflow_codex.DirectRunnerTests` `OK`; direct shape `['integrator', 'fix'] False False`; historical shape hash `f6a51bc1a7d32969` unchanged; prepare CLI `0 0`; no test deleted `495 0`. Whole tree `Ran 6976 tests ... (0 failed)`. Literal commands and results in the IMPL-1 section below. |
| `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-2` | implemented | Commit `1d73408e` integrated at `0150e3c1`, result `12e59add`. OP-02 reading prints `True True` (base `False True`); `DiskDirectCollectTests` and `DirectRunnerCloseTests` `OK`; roles `('integrator', 'fix') ('launcher', 'integrator', 'fix')`; historical shape hash `f6a51bc1a7d32969`; no test deleted `102 0`. Literal commands and results in the IMPL-2 section below. |
| `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-3` | implemented | Commit `a33c3ac8` integrated at `0150e3c1`, result `12e59add`. Corrected reading prints `True EXECUTOR_INVOCATION_MISMATCH True` (base `False EXECUTOR_SESSION_UNREADABLE False`); OP-03 source reading prints `False True True` (base `False True False`); the three new test classes `OK`; `tests.test_delegated_routing` and `tests.test_tier_honouring` `OK`; no test deleted `474 0`. Literal commands and results in the IMPL-3 section below. |
| `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-4` | implemented | Commit `6aabdb59` (context re-records `b93a86d8`, `12e59add`), result `12e59add`. Reading prints `True True True`; context windows `True [('review', 'redo-code-review', True, True), ('delivery', 'impl-verify', True, True)]`; budgets `0 0 True 4324000 48000`; code growth `[9698, 2496, 3123, 273]`; `tests.test_direct_runner_e2e` `OK`; contract readers `OK (skipped=2)`; no test deleted `328 0`. Literal commands and results in the IMPL-4 section below. |

### IMPL-1 evidence

Card: `prepare` makes a new delegated wave a two-stage integrator/fix pipeline behind a `DELEGATED_EXECUTOR_NOT_RUN` guard and `workflow_codex.py run-wave` runs it deterministically.

Wave 2, Agent 3 (claude-opus-5-5 at high), writer head `aa84f103305ad24c7023f92db1bb6a1cd2ee8ef7`, integrated as `0b4ec746be23b58fd9aeadd6a6052f8b2938c710` (8 paths: tools/workflow_codex.py, tools/wave_driver.py, tests/test_workflow_codex.py, tests/test_wave_driver.py, tests/test_wave_driver_2.py, tests/test_delegated_pipeline_integrity.py, tests/test_delivery_flow_e2e.py, tests/test_lifecycle_path_census.py). `stages()`, `prepare_executor()` and `wave_driver.prepare()` now default to `include_launcher=False`; a direct spec carries `"runner": "direct"`; the delegated `launch.workflow.js` is a guard that throws `DELEGATED_EXECUTOR_NOT_RUN` and `prepare` returns `executor_runner`; `run_wave` and the `run-wave` subcommand start every executor, wait in Python, publish a `NOT-COMPLETED` receipt for a dead wrapper, classify each receipt and render the script through `render_workflow`; `run_wave` and `resume_workflow` share `_retained_route`, so a changed route still refuses `DELEGATED_RESUME_ROUTE`. 14 new `DirectRunnerTests`; the historical three-stage tests are kept by explicit legacy requests and none is deleted (`495 0`).

Literal readings at the result commit `12e59add645595b2f71f9c286d9007bd9e49f959` (each command and its complete result as `close-round --final` step `readings` recorded them, 27 readings ok in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b6-w3/close-round/required-readings.json`):

Command:

```text
python3 -c "import inspect,subprocess as S,sys;sys.path.insert(0,'.');from tools import workflow_codex as W;has_roles=getattr(W,'DIRECT_STAGE_ROLES',None)==('integrator','fix');has_fn=callable(getattr(W,'run_wave',None));cli_ok=S.run([sys.executable,'tools/workflow_codex.py','run-wave','--help'],capture_output=True).returncode==0;sig=inspect.signature(W.stages).parameters;def_direct=sig.get('include_launcher') is not None and sig['include_launcher'].default is False;print(has_roles,has_fn,cli_ok,def_direct)"
```

Result:

```text
True True True True
```

Command:

```text
python3 -m unittest tests.test_workflow_codex.DirectRunnerTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import sys,tempfile;sys.path.insert(0,'.');from pathlib import Path;from tests.claude_model_fixture import evidence;from tests.test_wave_driver import LAUNCHABLE_GUIDE;from tools import wave_driver as D,workflow_codex as W;a=D.read_wave_agents(LAUNCHABLE_GUIDE,1)[0];d=tempfile.TemporaryDirectory();r=Path(d.name);s={'prefix':str(r/'codex-A'),'stdin':str(r/'codex-A.brief.txt'),'brief_source':str(r/'codex-A.generated.txt'),'worktree':str(r/'worktree'),'base':'b'*40,'guide':str(r/'guide.md'),'cards':['IMPL-1'],'interpreter':'/usr/bin/python3','model':'gpt-6-luna','effort':'max','install_command':'none'};st=W.stages(agent=a,spec=s,spec_path=r/'codex-A.launch.json',model_evidence=evidence(),toolkit=Path('.').resolve());b=Path(next(z['brief'] for z in st if z['role']=='integrator')).read_text();print([z['role'] for z in st],(r/'codex-A.launcher.md').exists(),'launcher-return' in b);d.cleanup()"
```

Result:

```text
['integrator', 'fix'] False False
```

Command:

```text
python3 -c "import hashlib,inspect,json,sys,tempfile;sys.path.insert(0,'.');from pathlib import Path;from tests.claude_model_fixture import evidence;from tests.test_wave_driver import LAUNCHABLE_GUIDE;from tools import wave_driver as D,workflow_codex as W;a=D.read_wave_agents(LAUNCHABLE_GUIDE,1)[0];d=tempfile.TemporaryDirectory();r=Path(d.name);t=str(Path('.').resolve());s={'prefix':str(r/'codex-A'),'stdin':str(r/'codex-A.brief.txt'),'brief_source':str(r/'codex-A.generated.txt'),'worktree':str(r/'worktree'),'base':'b'*40,'guide':str(r/'guide.md'),'cards':['IMPL-1'],'interpreter':'/usr/bin/python3','model':'gpt-6-luna','effort':'max','install_command':'none'};k={'include_launcher':True} if 'include_launcher' in inspect.signature(W.stages).parameters else {};st=W.stages(agent=a,spec=s,spec_path=r/'codex-A.launch.json',model_evidence=evidence(),toolkit=Path(t),write=True,**k);x=json.dumps([[z['role'],z['label'],z['model'],z['effort'],Path(z['brief']).read_text()] for z in st]).replace(t,'<toolkit>').replace(str(r),'<run>');print([z['role'] for z in st],hashlib.sha256(x.encode()).hexdigest()[:16]);d.cleanup()"
```

Result:

```text
['launcher', 'integrator', 'fix'] f6a51bc1a7d32969
```

Command:

```text
python3 -m unittest tests.test_workflow_codex tests.test_integrator_brief_rows tests.test_delegated_pipeline_integrity tests.test_lifecycle_path_census 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import subprocess,sys;o=subprocess.run([sys.executable,'tools/wave_driver.py','prepare','--help'],capture_output=True,text=True).stdout.lower();print(o.count('launcher'),o.count('include'))"
```

Result:

```text
0 0
```

Command:

```text
python3 -c "import ast,pathlib as P,subprocess as S;B='95e3da075255580ee48a03020026df0a0c8e3c12';fs=['tests/test_workflow_codex.py','tests/test_wave_driver.py','tests/test_wave_driver_2.py','tests/test_delegated_pipeline_integrity.py','tests/test_delivery_flow_e2e.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"
```

Result:

```text
495 0
```

### IMPL-2 evidence

Card: `collect` and `_close_agent` admit a direct-runner receipt from disk `.out`/`.done`, `validate_stages` admits exactly the shape its spec declares and `stages()` renders either shape.

Wave 1, Agent 1 (claude-sonnet-5-5 at high), writer head `eaaa845d63cee9d60cccc21c15bfab429ec09c40`, committed as `1d73408efb5c4fb3e104d71543a1b3df95a29a40` and integrated with the wave-1 repair `0150e3c15f6a933dbf40b776b7c264f829d75214` (3 owned paths: tools/workflow_codex.py, tests/test_workflow_codex.py, tests/test_workflow_codex_reports.py). `DIRECT_STAGE_ROLES` and `stages(..., include_launcher=True)` were added with the historical default kept at wave 1; `collect` falls back to the spec JSON plus the disk `.out`/`.done` when no relay file exists; `_close_agent` closes an agent whose stage roles are exactly `DIRECT_STAGE_ROLES` as `direct-runner` and keeps the verbatim-relay requirement for every other shape. 10 new tests (`DiskDirectCollectTests`, `DirectRunnerCloseTests`); no test deleted (`102 0`).

Literal readings at the result commit `12e59add645595b2f71f9c286d9007bd9e49f959` (each command and its complete result as `close-round --final` step `readings` recorded them, 27 readings ok in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b6-w3/close-round/required-readings.json`):

Command:

```text
python3 -c "import hashlib,json,pathlib as P,sys,tempfile as T;sys.path.insert(0,'.');from tools import workflow_codex as W;N=chr(10);td=T.TemporaryDirectory();d=P.Path(td.name);pref=d/'codex-A';spec={'schema':W.SCHEMA,'prefix':str(pref),'model':'gpt-6-luna','effort':'high','worktree':str(d),'cards':['IMPL-1'],'record':str(d/'rec.jsonl')};sp=P.Path(str(pref)+W.SPEC_SUFFIX);sp.write_text(json.dumps(spec),encoding='utf-8');u=json.dumps({'type':'turn.completed','usage':{'output_tokens':1}});dl=json.dumps(['a.py']);out=N.join(['CODEX-EXIT=0','CODEX-MODEL=gpt-6-luna','CODEX-EFFORT=high','CODEX-SANDBOX=workspace-write','CODEX-USAGE='+u,'CODEX-DELIVERY='+dl,'WRAPPER-EXIT=0','CODEX-FINAL-BEGIN','IMPL-1: OK','Terminal state: complete','CODEX-FINAL-END','']).encode();P.Path(str(pref)+'.out').write_bytes(out);P.Path(str(pref)+'.done').write_text(hashlib.sha256(out).hexdigest()+N,encoding='utf-8');ok=False;tamper=False;exec(N.join(['try:',' r=W.collect(sp);ok=r.get(chr(101)+chr(120)+chr(105)+chr(116))==0','except ValueError:',' ok=False','P.Path(str(pref)+chr(46)+chr(100)+chr(111)+chr(110)+chr(101)).write_text(chr(48)*64+N,encoding=chr(117)+chr(116)+chr(102)+chr(45)+chr(56))','try:',' W.collect(sp);tamper=False','except ValueError:',' tamper=True']));td.cleanup();print(ok,tamper)"
```

Result:

```text
True True
```

Command:

```text
python3 -m unittest tests.test_workflow_codex.DiskDirectCollectTests tests.test_workflow_codex_reports.DirectRunnerCloseTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import sys;sys.path.insert(0,'.');from tools import workflow_codex as W;print(getattr(W,'DIRECT_STAGE_ROLES',None),W.STAGE_ROLES)"
```

Result:

```text
('integrator', 'fix') ('launcher', 'integrator', 'fix')
```

Command:

```text
python3 -c "import inspect,sys,tempfile;sys.path.insert(0,'.');from pathlib import Path;from tests.claude_model_fixture import evidence;from tests.test_wave_driver import LAUNCHABLE_GUIDE;from tools import wave_driver as D,workflow_codex as W;a=D.read_wave_agents(LAUNCHABLE_GUIDE,1)[0];d=tempfile.TemporaryDirectory();r=Path(d.name);s={'prefix':str(r/'codex-A'),'stdin':str(r/'codex-A.brief.txt'),'brief_source':str(r/'codex-A.generated.txt'),'worktree':str(r/'worktree'),'base':'b'*40,'guide':str(r/'guide.md'),'cards':['IMPL-1'],'interpreter':'/usr/bin/python3','model':'gpt-6-luna','effort':'max','install_command':'none'};k={'include_launcher':False} if 'include_launcher' in inspect.signature(W.stages).parameters else {};st=W.stages(agent=a,spec=s,spec_path=r/'codex-A.launch.json',model_evidence=evidence(),toolkit=Path('.').resolve(),write=True,**k);b=Path(next(z['brief'] for z in st if z['role']=='integrator')).read_text();print([z['role'] for z in st],(r/'codex-A.launcher.md').exists(),'launcher-return' in b);d.cleanup()"
```

Result:

```text
['integrator', 'fix'] False False
```

Command:

```text
python3 -c "import hashlib,inspect,json,sys,tempfile;sys.path.insert(0,'.');from pathlib import Path;from tests.claude_model_fixture import evidence;from tests.test_wave_driver import LAUNCHABLE_GUIDE;from tools import wave_driver as D,workflow_codex as W;a=D.read_wave_agents(LAUNCHABLE_GUIDE,1)[0];d=tempfile.TemporaryDirectory();r=Path(d.name);t=str(Path('.').resolve());s={'prefix':str(r/'codex-A'),'stdin':str(r/'codex-A.brief.txt'),'brief_source':str(r/'codex-A.generated.txt'),'worktree':str(r/'worktree'),'base':'b'*40,'guide':str(r/'guide.md'),'cards':['IMPL-1'],'interpreter':'/usr/bin/python3','model':'gpt-6-luna','effort':'max','install_command':'none'};k={'include_launcher':True} if 'include_launcher' in inspect.signature(W.stages).parameters else {};st=W.stages(agent=a,spec=s,spec_path=r/'codex-A.launch.json',model_evidence=evidence(),toolkit=Path(t),write=True,**k);x=json.dumps([[z['role'],z['label'],z['model'],z['effort'],Path(z['brief']).read_text()] for z in st]).replace(t,'<toolkit>').replace(str(r),'<run>');print([z['role'] for z in st],hashlib.sha256(x.encode()).hexdigest()[:16]);d.cleanup()"
```

Result:

```text
['launcher', 'integrator', 'fix'] f6a51bc1a7d32969
```

Command:

```text
python3 -m unittest tests.test_workflow_codex_reports tests.test_delegated_pipeline_integrity tests.test_delegated_record_census 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import ast,pathlib as P,subprocess as S;B='95e3da075255580ee48a03020026df0a0c8e3c12';fs=['tests/test_workflow_codex.py','tests/test_workflow_codex_reports.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"
```

Result:

```text
102 0
```

### IMPL-3 evidence

Card: `retain`, `stage_due`, `executor_choice_proof` and tier honouring admit a two-stage direct-runner wave from its disk receipt and its integrator session, fail-closed, with every historical refusal kept.

Wave 1, Agent 2 (claude-opus-5-5 at high), writer head `1b91956167db7641db84b39d541faf7ddb21e834`, committed as `a33c3ac82bbd7dc64ebe0fe9d518726c9ca8f1e3` and integrated with `0150e3c15f6a933dbf40b776b7c264f829d75214` (6 owned paths: tools/delegated_routing.py, tools/wave_driver.py, tools/tier_honouring.py, tests/test_delegated_routing.py, tests/test_tier_honouring.py, tests/test_wave_driver.py). `stage_due` decides a `"runner": "direct"` spec from its published receipt (`direct_run`, `direct_end`); `executor_choice_proof` reads the act's session from `executor.integrator.jsonl` when the call names no launcher and refuses an absent record unless the integrator was never due; `retain_workflow_records` and `kept_records` admit the two-stage shape. 12 new tests (`DirectRunnerProvenanceTests` 4, `DirectRunnerHonouringTests` 4, `DirectRunnerRetentionTests` 4); no test deleted (`474 0`). The source reading of OP-03 prints `False True True` (see Warnings 2); the corrected reading of the guide's DoD prints `True EXECUTOR_INVOCATION_MISMATCH True`.

Literal readings at the result commit `12e59add645595b2f71f9c286d9007bd9e49f959` (each command and its complete result as `close-round --final` step `readings` recorded them, 27 readings ok in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b6-w3/close-round/required-readings.json`):

Command:

```text
python3 -c "import hashlib,json,pathlib as P,sys,tempfile as T;sys.path.insert(0,'.');from tools import delegated_routing as D,workflow_codex as W;N=chr(10);B=chr(124);td=T.TemporaryDirectory();d=P.Path(td.name);(d/'.git').mkdir();reg=d/'docs/audits/dec.md';reg.parent.mkdir(parents=True);reg.write_text(N.join([B+' Decision '+B+' Cycle invocation '+B+' Execution runtime '+B+' Delegation scope '+B+' Reason '+B+' Operator '+B+' Status '+B,B+'---'+B+'---'+B+'---'+B+'---'+B+'---'+B+'---'+B+'---'+B,B+' D-1 '+B+' claude:sess-ok '+B+' codex-app-server '+B+' all '+B+' test '+B+' op '+B+' approved '+B,'']),encoding='utf-8');guide=d/'docs/impl-guides/g.md';guide.parent.mkdir(parents=True);guide.write_text('# G'+N,encoding='utf-8');pref=d/'codex-A';sp=P.Path(str(pref)+W.SPEC_SUFFIX);sp.write_text(json.dumps({'schema':W.SCHEMA,'prefix':str(pref),'cards':['IMPL-1'],'runner':'direct'}),encoding='utf-8');u=json.dumps({'type':'turn.completed','usage':{'output_tokens':1}});dl=json.dumps(['a.py']);out=N.join(['CODEX-EXIT=0','CODEX-MODEL=gpt-6-luna','CODEX-EFFORT=high','CODEX-SANDBOX=workspace-write','CODEX-USAGE='+u,'CODEX-DELIVERY='+dl,'WRAPPER-EXIT=0','CODEX-FINAL-BEGIN','IMPL-1: OK','Terminal state: complete','CODEX-FINAL-END','']).encode();P.Path(str(pref)+'.out').write_bytes(out);P.Path(str(pref)+'.done').write_text(hashlib.sha256(out).hexdigest()+N,encoding='utf-8');rec=d/'executor.jsonl';rec.write_text('{}'+N,encoding='utf-8');integ=d/'executor.integrator.jsonl';integ.write_text(json.dumps({'sessionId':'sess-ok'})+N,encoding='utf-8');call={'executor_choice':'docs/audits/dec.md#D-1','cycle_invocation':'claude:sess-ok','orchestrator_runtime':'claude-code','runtime':'codex-app-server','workflow_executor':str(sp),'workflow_stages':[{'role':'integrator'},{'role':'fix'}]};ok=False;wrong=False;due=False;tier='standard';role='integrator';bad_row=json.dumps({'sessionId':'sess-other'})+N;exec(N.join(['try:',' D.executor_choice_proof(guide,tier,call,record=rec);ok=True','except Exception:',' ok=False','integ.write_text(bad_row)','try:',' D.executor_choice_proof(guide,tier,call,record=rec);wrong=False','except Exception:',' wrong=True','try:',' due=D.stage_due(rec,str(sp),role) is not None','except Exception:',' due=False']));td.cleanup();print(ok,wrong,due)"
```

Result:

```text
False True True
```

Command:

```text
python3 -c "import hashlib,json,pathlib as P,sys,tempfile as T;sys.path.insert(0,'.');from tools import delegated_routing as D,workflow_codex as W;N=chr(10);B=chr(124);td=T.TemporaryDirectory();d=P.Path(td.name);(d/'.git').mkdir();reg=d/'docs/audits/dec.md';reg.parent.mkdir(parents=True);reg.write_text(N.join([B+' Decision '+B+' Cycle invocation '+B+' Execution runtime '+B+' Delegation scope '+B+' Reason '+B+' Operator '+B+' Status '+B,B+'---'+B+'---'+B+'---'+B+'---'+B+'---'+B+'---'+B+'---'+B,B+' D-1 '+B+' claude:sess-ok '+B+' codex '+B+' all '+B+' test '+B+' op '+B+' approved '+B,'']),encoding='utf-8');guide=d/'docs/impl-guides/g.md';guide.parent.mkdir(parents=True);guide.write_text('# G'+N,encoding='utf-8');pref=d/'codex-A';sp=P.Path(str(pref)+W.SPEC_SUFFIX);sp.write_text(json.dumps({'schema':W.SCHEMA,'prefix':str(pref),'cards':['IMPL-1'],'runner':'direct'}),encoding='utf-8');u=json.dumps({'type':'turn.completed','usage':{'output_tokens':1}});dl=json.dumps(['a.py']);out=N.join(['CODEX-EXIT=0','CODEX-MODEL=gpt-6-luna','CODEX-EFFORT=high','CODEX-SANDBOX=workspace-write','CODEX-USAGE='+u,'CODEX-DELIVERY='+dl,'WRAPPER-EXIT=0','CODEX-FINAL-BEGIN','IMPL-1: OK','Terminal state: complete','CODEX-FINAL-END','']).encode();P.Path(str(pref)+'.out').write_bytes(out);P.Path(str(pref)+'.done').write_text(hashlib.sha256(out).hexdigest()+N,encoding='utf-8');rec=d/'executor.jsonl';rec.write_text('{}'+N,encoding='utf-8');integ=d/'executor.integrator.jsonl';integ.write_text(json.dumps({'sessionId':'sess-ok'})+N,encoding='utf-8');call={'executor_choice':'docs/audits/dec.md#D-1','cycle_invocation':'claude:sess-ok','orchestrator_runtime':'claude-code','runtime':'codex','workflow_executor':str(sp),'workflow_stages':[{'role':'integrator'},{'role':'fix'}]};ok=False;wrong=False;due=False;tier='standard';role='integrator';bad_row=json.dumps({'sessionId':'sess-other'})+N;exec(N.join(['try:',' D.executor_choice_proof(guide=guide,tier=tier,call=call,record=rec);ok=True','except Exception:',' ok=False','integ.write_text(bad_row)','try:',' D.executor_choice_proof(guide=guide,tier=tier,call=call,record=rec);wrong=None','except Exception as e:',' wrong=str(e).split(chr(58))[0]','try:',' due=D.stage_due(rec,str(sp),role) is not None','except Exception:',' due=False']));td.cleanup();print(ok,wrong,due)"
```

Result:

```text
True EXECUTOR_INVOCATION_MISMATCH True
```

Command:

```text
python3 -m unittest tests.test_delegated_routing.DirectRunnerProvenanceTests tests.test_tier_honouring.DirectRunnerHonouringTests tests.test_wave_driver.DirectRunnerRetentionTests 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -m unittest tests.test_delegated_routing tests.test_tier_honouring 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -c "import ast,pathlib as P,subprocess as S;B='95e3da075255580ee48a03020026df0a0c8e3c12';fs=['tests/test_wave_driver.py','tests/test_wave_driver_2.py','tests/test_delegated_routing.py','tests/test_tier_honouring.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"
```

Result:

```text
474 0
```

### IMPL-4 evidence

Card: `references/runtime-execution.md` and `references/implementation-report-authorship.md` document `run-wave`, the pre-run guard, the disk-direct handoff and `direct-runner` inside the context windows, and one chain-test module drives the direct runner end to end.

Wave 3, Agent 4 (claude-sonnet-5-5 at high), writer head `1164108ec915c16ebba8f5081f7b1bc0a587a447`, integrated as `6aabdb59792751537903486a731529b5d8614a41`; the final close's `context` step then re-recorded the context figures this wave moved in `b93a86d8b7088e95f4291c0911bbe029badd6cdd` and `12e59add645595b2f71f9c286d9007bd9e49f959` (CLAUDE.md, tests/fixtures/skill-behaviour/context-budget.json, tests/test_skill_behaviour.py). `references/runtime-execution.md` is 87,501 B (+467 B inside the +686 B bound); `references/implementation-report-authorship.md` gains a `### Direct runner` section and one field-1 clause; the new `tests/test_direct_runner_e2e.py` drives the real CLI chain (prepare, run-wave, Node, retain, close-round) through all 8 OP-04 scenarios, run as 16 tests with the layout-new sibling class. `tests/test_runtime_execution_contract.py` is byte-unchanged because no pin was falsified; no test deleted (`328 0`).

Literal readings at the result commit `12e59add645595b2f71f9c286d9007bd9e49f959` (each command and its complete result as `close-round --final` step `readings` recorded them, 27 readings ok in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b6-w3/close-round/required-readings.json`):

Command:

```text
python3 -c "import pathlib as P,subprocess as S,sys;sys.path.insert(0,'.');from markdown_it import MarkdownIt;md=MarkdownIt();W=lambda p:{w for t in md.parse(P.Path(p).read_text(encoding='utf-8')) if t.type=='inline' and t.children for c in t.children if c.type=='code_inline' for w in c.content.split()};b=S.run([sys.executable,'tools/skill_payload_budget.py'],capture_output=True,text=True);print({'run-wave'}.issubset(W('references/runtime-execution.md')),{'run-wave'}.issubset(W('references/implementation-report-authorship.md')),b.returncode==0)"
```

Result:

```text
True True True
```

Command:

```text
python3 -c "import pathlib as P,sys;sys.path.insert(0,'.');from tests.test_skill_behaviour import invocation_bytes as B,load_fixture as L,headroom_rule_floor as R;b=L('context-budget.json');x=b['headroom_rule_fraction'];F=L('families.json')['families'];n=len(P.Path('references/runtime-execution.md').read_bytes());c=lambda f:b['families'][f]['ceiling_bytes'];m=lambda f:max((B(s),s) for s in F[f]['skills']);print(86526<=n<=87720,[(f,m(f)[1],R(m(f)[0],x)<=c(f),(c(f)-m(f)[0])/c(f)<x) for f in ('review','delivery')])"
```

Result:

```text
True [('review', 'redo-code-review', True, True), ('delivery', 'impl-verify', True, True)]
```

Command:

```text
python3 -c "import pathlib as P,re,subprocess as S;B='95e3da075255580ee48a03020026df0a0c8e3c12';f='references/runtime-execution.md';g=lambda t:re.search(r'(?ms)^## Advisory calibration.*?(?=^## Step 3)',t).group(0);print(g(P.Path(f).read_text(encoding='utf-8'))==g(S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout))"
```

Result:

```text
True
```

Command:

```text
python3 -c "import subprocess as S,sys;sys.path.insert(0,'.');from pathlib import Path;from tools import skill_payload_budget as b;r=S.run([sys.executable,'tools/skill_payload_budget.py'],capture_output=True,text=True);n=b.measure_orchestration_code(Path('.'));print(r.returncode,sum(1 for l in (r.stdout+r.stderr).splitlines() if l.startswith('headroom:')),n<=4295693,b.ORCHESTRATION_CODE_CAP_BYTES,b.TARGET_BYTES)"
```

Result:

```text
0 0 True 4324000 48000
```

Command:

```text
python3 -c "import pathlib as P,subprocess as S;B='95e3da075255580ee48a03020026df0a0c8e3c12';print([len(P.Path(f).read_bytes())-len(S.run(['git','show',B+':'+f],capture_output=True,check=True).stdout) for f in ('tools/workflow_codex.py','tools/wave_driver.py','tools/delegated_routing.py','tools/tier_honouring.py')])"
```

Result:

```text
[9698, 2496, 3123, 273]
```

Command:

```text
python3 -m unittest tests.test_direct_runner_e2e 2>&1 | tail -1
```

Result:

```text
OK
```

Command:

```text
python3 -m unittest tests.test_runtime_execution_contract tests.test_implementation_authorship 2>&1 | tail -1
```

Result:

```text
OK (skipped=2)
```

Command:

```text
python3 -c "import ast,pathlib as P,subprocess as S;B='95e3da075255580ee48a03020026df0a0c8e3c12';fs=['tests/test_runtime_execution_contract.py'];g=lambda f,s:{(f,c.name,n.name) for c in ast.parse(s).body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test')};b=set().union(*(g(f,S.run(['git','show',B+':'+f],capture_output=True,text=True,check=True).stdout) for f in fs));h=set().union(*(g(f,P.Path(f).read_text(encoding='utf-8')) for f in fs));print(len(b),len(b-h))"
```

Result:

```text
328 0
```

DoD items that no single reading carries (existing tests, corpus sweeps, local gate block) are evidenced once, at the integrated result commit, by the Full-gate runs section: whole tree `Ran 6976 tests in 424.0s across 191 modules (0 failed)` and all eleven quality gates exit 0.

## Card walk

| Point | Card | Test | Change applied (old → new) | Applied result |
|-------|------|------|-----------------------------|----------------|

## Probe results

| Probe | Card | Target | Payload (old → new) | Command | Verdict | Reddened (set difference) |
|-------|------|--------|----------------------|---------|---------|---------------------------|

## Diff review evidence

```json
{"comment_decisions":[],"judgments":[{"decision":"pass","evidence":"Each writer stated its assumption before editing: Agent 1 took the direct-shape discriminator to be the spec's runner key as the guide says and left prepare alone in tools/workflow_codex.py; Agent 3 found launch_wrapper already refuses a re-run so the guide's marker mutation would stay green and added a brief mtime assertion; Agent 2 reworded the pinned no-launcher refusal in tools/delegated_routing.py only because the card's step 3 asked for it. OP-03's source reading was traced to the unregistered codex-app-server runtime and measured instead of widening scope.","rule":"Think Before Coding","subject":"tools/workflow_codex.py run_wave and collect; tools/delegated_routing.py stage_due and executor_choice_proof"},{"decision":"pass","evidence":"Round code growth over the planning base is 9698 B in tools/workflow_codex.py, 2496 B in tools/wave_driver.py, 3123 B in tools/delegated_routing.py and 273 B in tools/tier_honouring.py, inside the guide's 13000, 5500 and 4000 B ceilings, and orchestration code stays under the 4324000 B cap. run_wave calls launch_wrapper, completed, render_workflow and the shared helpers _retained_route and _not_completed instead of copying them; tests/test_direct_runner_e2e.py shares one fixture class across its 8 scenarios.","rule":"Simplicity First","subject":"tools/workflow_codex.py run_wave; tools/wave_driver.py prepare; tools/delegated_routing.py direct_run"},{"decision":"pass","evidence":"The 20 changed paths equal the union of the nine terminal receipts, no path lies outside a writer's owned set or a declared integration set, and tests/test_runtime_execution_contract.py plus version.txt and CHANGELOG.md are byte-unchanged. The diff adds 44 test definitions and removes none (the base-versus-head set difference of test names is 0 in each card's reading); the historical three-stage stages() output keeps hash f6a51bc1a7d32969 in tools/workflow_codex.py.","rule":"Surgical Changes","subject":"git diff --name-only 94d8a8cf62b5774edd29fd239f78975e90e72afd 12e59add645595b2f71f9c286d9007bd9e49f959 and tests/test_runtime_execution_contract.py"},{"decision":"pass","evidence":"Each card's Read how reading was re-run by the final close at the result commit and prints its target (27 readings ok), and the integrated whole-tree run is 6976 tests with 0 failed plus eleven quality gates at exit 0. tests/test_direct_runner_e2e.py drives the real prepare, run-wave, retain and close-round entry points through all 8 OP-04 scenarios with exact-value assertEqual checks, so a third executor start reddens the re-run test's exec count.","rule":"Goal-Driven Execution","subject":"tests/test_direct_runner_e2e.py and the 27 required readings of the four cards"}],"measurement":{"base":"94d8a8cf62b5774edd29fd239f78975e90e72afd","changed_paths":[{"base":{"blob_oid":"7000701dabf7f6d4250593a22064c5c157eef730","bytes":80079,"sha256":"d12013fad8645ba786d21a58f4ca37425e0ff990c4f9447eb3fdcf0b7b784a2c"},"head":{"blob_oid":"89cc9db82ee93cdb2ad8ae5fdacbc3d67194a248","bytes":80079,"sha256":"951e0a37e3e964fb317169217f5d40e06a31f8456bc248ed8fb8d5056d855343"},"old_path":"CLAUDE.md","path":"CLAUDE.md","status":"M"},{"base":{"blob_oid":"53b2e75fafb60c41c3a3ed838e0fd6361a692438","bytes":1482,"sha256":"d53ce0f76c39c62c6153a239ae0b0f06db5fd9a9fc0e8a1a5073a65f7ef0c6ef"},"head":{"blob_oid":"2965b00afb67c11210f6e7d202a7a85930551989","bytes":1958,"sha256":"1ccd4f3a9150d1bc7d004c6833e1197b545eace9f47d40338a22ca1bf25db032"},"old_path":"docs/cycle-state/review-cycle-delivery-20261209-1200-ledger-20261209-1253.md","path":"docs/cycle-state/review-cycle-delivery-20261209-1200-ledger-20261209-1253.md","status":"M"},{"base":{"blob_oid":"a7554d0ea73e490c45c5f3a1b23216930ab9080c","bytes":21507,"sha256":"106cd6bddd143cc2a4f6ce18e51a8441ae004e3b03759b07d381f4878375e14a"},"head":{"blob_oid":"a1d0b43a25781c968a1110713c1fcee1f0928abd","bytes":24050,"sha256":"fd4de168574495eeeeceea4781288eeaeec004d0dc04e13783e1d4b7f11e4afd"},"old_path":"references/implementation-report-authorship.md","path":"references/implementation-report-authorship.md","status":"M"},{"base":{"blob_oid":"4b7ce7ab1b6cda57b9235d8d11b8f219e7159da2","bytes":87034,"sha256":"e89534d30811a109730e5dbef36f18a1985045381a151a2eeae5bb326910de5a"},"head":{"blob_oid":"edabd3218b8ad2d573fbcd972311fd9eadce05e4","bytes":87501,"sha256":"76d3e59ba7d6f546eb9d7eefb92896760fdb1d6e029a51a44e8434e48e31bc11"},"old_path":"references/runtime-execution.md","path":"references/runtime-execution.md","status":"M"},{"base":{"blob_oid":"a256329c06224a47063210165524ee63bd15bd85","bytes":123736,"sha256":"376ebe2c7bb8ba06d8f405fdf8404a1f1778b0be2079c79ff17c567df7642ee1"},"head":{"blob_oid":"8711e116578427024d21fa6432b35916e491baba","bytes":123936,"sha256":"59a66c9a5182c1761113088f714d60035690204fd403e24dadc7e10dbd908fe1"},"old_path":"tests/fixtures/skill-behaviour/context-budget.json","path":"tests/fixtures/skill-behaviour/context-budget.json","status":"M"},{"base":{"blob_oid":"c9f8301051da9f8670aa414067c330ef28b1fc92","bytes":53656,"sha256":"aa9cd3a1a0794565adf75e9b4a533331544768da784120b01456641fcb4f9483"},"head":{"blob_oid":"26092ffbae7f0f91ad8c7e41cf63109b35b8eed2","bytes":53695,"sha256":"75ab233acae1a60f612bdb5dca338f247d4f226375fe8f495d1040f5d54b9440"},"old_path":"tests/test_delegated_pipeline_integrity.py","path":"tests/test_delegated_pipeline_integrity.py","status":"M"},{"base":{"blob_oid":"dc19ab1f62e30f566ba31ed7de14d0e3c40d5e69","bytes":62422,"sha256":"0cbd201d30cd8397651084d2328dc32754a5a8df1037a805c534987247edd22c"},"head":{"blob_oid":"53f9cab370c782d9c36a55e08aa688560c19556f","bytes":68131,"sha256":"dff12a6e3bde5cb3b2878649764cdce3356c59c209cb3eff99615016ebaf7280"},"old_path":"tests/test_delegated_routing.py","path":"tests/test_delegated_routing.py","status":"M"},{"base":{"blob_oid":"485c7ba2ef60689d4725dac64f9c217a8e66c0fe","bytes":145653,"sha256":"9957e4ea2611c34f1f3ac916c0ff44c974acd8370d4f38ce90ca62368a4e7f69"},"head":{"blob_oid":"de846a42e998bd09b07cdb72a6e97a856f7a6da8","bytes":147146,"sha256":"39feed25d14e4f1c84fedace32bca60ed8ae10a58fa4843e639e8b3052ef7cf4"},"old_path":"tests/test_delivery_flow_e2e.py","path":"tests/test_delivery_flow_e2e.py","status":"M"},{"base":null,"head":{"blob_oid":"ba4a15f70610d81e3f56fef7f294f90599d3b837","bytes":27561,"sha256":"481516ab620f604cf7e706616587c4193a14d3f87c91e358d659fa9899f6ce03"},"old_path":null,"path":"tests/test_direct_runner_e2e.py","status":"A"},{"base":{"blob_oid":"70d92b026797005eb52acb9e0f1297d6cf4b85ee","bytes":17656,"sha256":"41b948bc4a76a7131debcc4062bc577a531d231bd817657e94bf69b6ced3364d"},"head":{"blob_oid":"07724f49498b4a3e9aad3a961a672979f1e809a7","bytes":17778,"sha256":"d102f89f9037d3a7359e365d01a7eb9ef4fe371577382592ae93a72bdfd8b081"},"old_path":"tests/test_lifecycle_path_census.py","path":"tests/test_lifecycle_path_census.py","status":"M"},{"base":{"blob_oid":"f052ac4a9dac638a7b2164a9361c5c5da4d82b9e","bytes":499414,"sha256":"569632bb7e112ad439914dc3d52955e93fc59ca53b84dd402035fe4d4cfe9575"},"head":{"blob_oid":"ffbc8d7a87619cbba1d4a2b4b9ea8d9b16e6e473","bytes":499414,"sha256":"6756019812e0ddf2952818af075657552a7ef9b299968bfd70928b068ea9ef55"},"old_path":"tests/test_skill_behaviour.py","path":"tests/test_skill_behaviour.py","status":"M"},{"base":{"blob_oid":"290f6be6a12856b6dac9f382ec6bae50cadc462b","bytes":102682,"sha256":"82ecbe9e9d14d2f6c253eff29145e31dbc6a6ba8084d7e2e03bc131369514ed1"},"head":{"blob_oid":"6c993a0230998d94620d7a7c9097106f680ffa2b","bytes":107841,"sha256":"fb576643a4fcaed762ff3eb63736f9a61fbf3ecb39dc31db8842fcb504bde3b7"},"old_path":"tests/test_tier_honouring.py","path":"tests/test_tier_honouring.py","status":"M"},{"base":{"blob_oid":"bb915d574c73b2350bad8d6cca52fa6c8032d345","bytes":303702,"sha256":"9dcf4ee166857e18ca004679a480a00def7a72d3c10b8e6d99c86732822f7630"},"head":{"blob_oid":"d65f0e0207f039395d7bf949de15683adee7cd96","bytes":310348,"sha256":"33c68b8ac1300c97ecc903ef8a744822835261ff736c1c865dfe0030b5caf63d"},"old_path":"tests/test_wave_driver.py","path":"tests/test_wave_driver.py","status":"M"},{"base":{"blob_oid":"a07bc8c0f2e88d10ac06f2c745ce8c44078289f3","bytes":366027,"sha256":"7b982a7939733f76d9c79c11770d6949c63ce6f7b5cc1771c97fa2909c0701b8"},"head":{"blob_oid":"a0833f06668755aa6fc1772766021a735645f812","bytes":366066,"sha256":"0dc0eb489a9cab6ad25ee7740089ddd6ace248414a9ea50baba61094968bfd81"},"old_path":"tests/test_wave_driver_2.py","path":"tests/test_wave_driver_2.py","status":"M"},{"base":{"blob_oid":"12f4882f74a7a7bb999709f686aca07666bd1995","bytes":131625,"sha256":"65cfadfaf80b6838defa8e3779a2d8a949880be096871da07c0af8d0e77c895c"},"head":{"blob_oid":"6d07511fbbcf237a9aa1d43d104e13a0b0c1acf9","bytes":161029,"sha256":"adf29ec7f8ebe352d5624fde97377bb3a9d749c8da4ce4e6bb989f83c9b04283"},"old_path":"tests/test_workflow_codex.py","path":"tests/test_workflow_codex.py","status":"M"},{"base":{"blob_oid":"fbe729e9f1ba7711f796601873bd6256c44db5ae","bytes":49367,"sha256":"142ecaea5fd10bf8be9669d7fde51cb3e027d8717a83c2438dbd4afb64c76742"},"head":{"blob_oid":"23d6663af1cb3cb24671d39e16af0dd73257669f","bytes":53982,"sha256":"628c7fef93da441c515ec7fb4b3439017af83d990277afdeefa4ee4f0f6ab377"},"old_path":"tests/test_workflow_codex_reports.py","path":"tests/test_workflow_codex_reports.py","status":"M"},{"base":{"blob_oid":"9f4dec975f4e7b6082784d9adba7b5734a7caed7","bytes":42073,"sha256":"8ec623ced427319fe41a7d0133ada6ea1b5984f1ce6760fc95f021a12cb60dff"},"head":{"blob_oid":"5972acabc0745c5242c269b4add214eed8cce04a","bytes":45196,"sha256":"68e7a6c7798b867f04a961458d3c316250deac2a826970a7895f703d2a291b9b"},"old_path":"tools/delegated_routing.py","path":"tools/delegated_routing.py","status":"M"},{"base":{"blob_oid":"fad7fa24d117080b64f054685e02b6ee204743d5","bytes":65047,"sha256":"bbbd9574a5c308faae98261dba2494eeab6e258dee182c81d45611738c0a514b"},"head":{"blob_oid":"9639802196c8b6dc9e20dcf9bf7b7cda02643600","bytes":65320,"sha256":"6f4c48dc9da144e7dee8a6cd59e1e52c025cb3386a3a1bc27df90dd43521351a"},"old_path":"tools/tier_honouring.py","path":"tools/tier_honouring.py","status":"M"},{"base":{"blob_oid":"08857b213a96e3e611846e37ab532339cc13854c","bytes":469274,"sha256":"9c7015b599b0c4845ea78e9db3d3ce61d26babe6266cbeab6e7528d30ffcb5f6"},"head":{"blob_oid":"b4fcd60de438721f9a6d4a20bf646cd6db85082a","bytes":471770,"sha256":"c57c03d7cfa6d3a438a75291149a6d07f75c5925cd33a3b8c7c45e125e911cdd"},"old_path":"tools/wave_driver.py","path":"tools/wave_driver.py","status":"M"},{"base":{"blob_oid":"e38754847348440a3d842e93520befae8c9b09da","bytes":95224,"sha256":"66a6c974c6cde80582dc76039191762f601f7bdf3c9d8bbf4278d3e729d5e338"},"head":{"blob_oid":"61617baf8455dbc50e4ecd05337179e6cf027c34","bytes":104922,"sha256":"8579066b1c82351869ce8a1ad58b0c82d37b7d7908be4c543efc6a4f8ab5db90"},"old_path":"tools/workflow_codex.py","path":"tools/workflow_codex.py","status":"M"}],"changed_source":[{"head":{"blob_oid":"26092ffbae7f0f91ad8c7e41cf63109b35b8eed2","bytes":53695,"sha256":"75ab233acae1a60f612bdb5dca338f247d4f226375fe8f495d1040f5d54b9440"},"metrics":{"code_lines":1201,"comment_lines":13,"comment_to_code":"13/1201","longest_comment_block":{"end":590,"lines":4,"start":587},"parser":"python-tokenize"},"path":"tests/test_delegated_pipeline_integrity.py","status":"M"},{"head":{"blob_oid":"53f9cab370c782d9c36a55e08aa688560c19556f","bytes":68131,"sha256":"dff12a6e3bde5cb3b2878649764cdce3356c59c209cb3eff99615016ebaf7280"},"metrics":{"code_lines":1544,"comment_lines":20,"comment_to_code":"20/1544","longest_comment_block":{"end":671,"lines":2,"start":670},"parser":"python-tokenize"},"path":"tests/test_delegated_routing.py","status":"M"},{"head":{"blob_oid":"de846a42e998bd09b07cdb72a6e97a856f7a6da8","bytes":147146,"sha256":"39feed25d14e4f1c84fedace32bca60ed8ae10a58fa4843e639e8b3052ef7cf4"},"metrics":{"code_lines":3685,"comment_lines":20,"comment_to_code":"20/3685","longest_comment_block":{"end":3533,"lines":4,"start":3530},"parser":"python-tokenize"},"path":"tests/test_delivery_flow_e2e.py","status":"M"},{"head":{"blob_oid":"ba4a15f70610d81e3f56fef7f294f90599d3b837","bytes":27561,"sha256":"481516ab620f604cf7e706616587c4193a14d3f87c91e358d659fa9899f6ce03"},"metrics":{"code_lines":713,"comment_lines":11,"comment_to_code":"11/713","longest_comment_block":{"end":37,"lines":3,"start":35},"parser":"python-tokenize"},"path":"tests/test_direct_runner_e2e.py","status":"A"},{"head":{"blob_oid":"07724f49498b4a3e9aad3a961a672979f1e809a7","bytes":17778,"sha256":"d102f89f9037d3a7359e365d01a7eb9ef4fe371577382592ae93a72bdfd8b081"},"metrics":{"code_lines":337,"comment_lines":0,"comment_to_code":"0/337","longest_comment_block":{"end":null,"lines":0,"start":null},"parser":"python-tokenize"},"path":"tests/test_lifecycle_path_census.py","status":"M"},{"head":{"blob_oid":"ffbc8d7a87619cbba1d4a2b4b9ea8d9b16e6e473","bytes":499414,"sha256":"6756019812e0ddf2952818af075657552a7ef9b299968bfd70928b068ea9ef55"},"metrics":{"code_lines":9982,"comment_lines":314,"comment_to_code":"314/9982","longest_comment_block":{"end":4073,"lines":13,"start":4061},"parser":"python-tokenize"},"path":"tests/test_skill_behaviour.py","status":"M"},{"head":{"blob_oid":"6c993a0230998d94620d7a7c9097106f680ffa2b","bytes":107841,"sha256":"fb576643a4fcaed762ff3eb63736f9a61fbf3ecb39dc31db8842fcb504bde3b7"},"metrics":{"code_lines":2475,"comment_lines":63,"comment_to_code":"63/2475","longest_comment_block":{"end":46,"lines":4,"start":43},"parser":"python-tokenize"},"path":"tests/test_tier_honouring.py","status":"M"},{"head":{"blob_oid":"d65f0e0207f039395d7bf949de15683adee7cd96","bytes":310348,"sha256":"33c68b8ac1300c97ecc903ef8a744822835261ff736c1c865dfe0030b5caf63d"},"metrics":{"code_lines":7058,"comment_lines":94,"comment_to_code":"94/7058","longest_comment_block":{"end":120,"lines":4,"start":117},"parser":"python-tokenize"},"path":"tests/test_wave_driver.py","status":"M"},{"head":{"blob_oid":"a0833f06668755aa6fc1772766021a735645f812","bytes":366066,"sha256":"0dc0eb489a9cab6ad25ee7740089ddd6ace248414a9ea50baba61094968bfd81"},"metrics":{"code_lines":8519,"comment_lines":83,"comment_to_code":"83/8519","longest_comment_block":{"end":5048,"lines":4,"start":5045},"parser":"python-tokenize"},"path":"tests/test_wave_driver_2.py","status":"M"},{"head":{"blob_oid":"6d07511fbbcf237a9aa1d43d104e13a0b0c1acf9","bytes":161029,"sha256":"adf29ec7f8ebe352d5624fde97377bb3a9d749c8da4ce4e6bb989f83c9b04283"},"metrics":{"code_lines":3438,"comment_lines":55,"comment_to_code":"55/3438","longest_comment_block":{"end":2237,"lines":3,"start":2235},"parser":"python-tokenize"},"path":"tests/test_workflow_codex.py","status":"M"},{"head":{"blob_oid":"23d6663af1cb3cb24671d39e16af0dd73257669f","bytes":53982,"sha256":"628c7fef93da441c515ec7fb4b3439017af83d990277afdeefa4ee4f0f6ab377"},"metrics":{"code_lines":1201,"comment_lines":5,"comment_to_code":"5/1201","longest_comment_block":{"end":782,"lines":3,"start":780},"parser":"python-tokenize"},"path":"tests/test_workflow_codex_reports.py","status":"M"},{"head":{"blob_oid":"5972acabc0745c5242c269b4add214eed8cce04a","bytes":45196,"sha256":"68e7a6c7798b867f04a961458d3c316250deac2a826970a7895f703d2a291b9b"},"metrics":{"code_lines":1065,"comment_lines":13,"comment_to_code":"13/1065","longest_comment_block":{"end":32,"lines":3,"start":30},"parser":"python-tokenize"},"path":"tools/delegated_routing.py","status":"M"},{"head":{"blob_oid":"9639802196c8b6dc9e20dcf9bf7b7cda02643600","bytes":65320,"sha256":"6f4c48dc9da144e7dee8a6cd59e1e52c025cb3386a3a1bc27df90dd43521351a"},"metrics":{"code_lines":1434,"comment_lines":87,"comment_to_code":"87/1434","longest_comment_block":{"end":115,"lines":33,"start":83},"parser":"python-tokenize"},"path":"tools/tier_honouring.py","status":"M"},{"head":{"blob_oid":"b4fcd60de438721f9a6d4a20bf646cd6db85082a","bytes":471770,"sha256":"c57c03d7cfa6d3a438a75291149a6d07f75c5925cd33a3b8c7c45e125e911cdd"},"metrics":{"code_lines":11156,"comment_lines":207,"comment_to_code":"207/11156","longest_comment_block":{"end":207,"lines":11,"start":197},"parser":"python-tokenize"},"path":"tools/wave_driver.py","status":"M"},{"head":{"blob_oid":"61617baf8455dbc50e4ecd05337179e6cf027c34","bytes":104922,"sha256":"8579066b1c82351869ce8a1ad58b0c82d37b7d7908be4c543efc6a4f8ab5db90"},"metrics":{"code_lines":2265,"comment_lines":50,"comment_to_code":"50/2265","longest_comment_block":{"end":67,"lines":5,"start":63},"parser":"python-tokenize"},"path":"tools/workflow_codex.py","status":"M"}],"head":"12e59add645595b2f71f9c286d9007bd9e49f959","repository_distribution":{"longest_comment_block":{"count":281,"max":142,"median":"2/1","p90":11},"ratio":{"count":281,"max":"175/188","median":"13/1201","p90":"9/148"}},"schema":"review-diff-measurement-v1"},"schema":"review-evidence-v1"}
```

## Full-gate runs

The two `full-gate-run-v1` records of the final close (`close-round 3 --final`, run b6-w3), copied from /Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b6-w3/close-round/(full-gate, quality-gate).record.json and measured at `12e59add645595b2f71f9c286d9007bd9e49f959`. Full regression 2026-12-09T13:28:46Z to 13:38:07Z, exit 0, `Ran 6976 tests in 424.0s across 191 modules (0 failed)`, log 18,072 B, SHA-256 b600e67eb0680b8cae556d0c2ae792c56f2a9c71965372edf3782866ce9005eb. Quality gates 13:38:07Z to 13:38:15Z, exit 0 (`QUALITY GATES OK`: five coverage floors, finding guard, skill payload budget, ruff format, ruff check, mypy, shellcheck), log 8,164 B, SHA-256 1ef692cecc489649ee1e2fd3ab358d4866f43cf863d67c2a83134b18e94ec364.

```json
{"argv":["python3","tools/concurrent_test_run.py"],"ended_at":"2026-12-09T13:38:07Z","environment":{"CI":null,"LANG":"sha256:297f792bd0768734cdd318f150dea7c95b8ea4d5e61328884748382fc8e10a29","LC_ALL":null,"LC_CTYPE":null,"LIFECYCLE_GATE_SCOPE":null,"LIFECYCLE_GATE_STAGED_PATHS":null,"NODE_OPTIONS":null,"NODE_PATH":null,"PATH":"sha256:1fb0cc4434d7afbbc9ead8f99587f689c6e65867149f6d5d816cbc34444e9f78","PLUMBRULE_PYTHON":"sha256:b97e084f39ae349128a0901451e5c0a0c6117efdccc48aae497a576a8578ecaa","PYTHONHASHSEED":null,"PYTHONHOME":null,"PYTHONPATH":null,"TZ":null,"VIRTUAL_ENV":null},"executables":{"git":{"path":"/usr/bin/git","sha256":"ed6f5284033aa2aae6a58427c25ba3ab119947b40365627b24e5d51a4b70a1cd"},"node":{"path":"/opt/homebrew/Cellar/node/26.13.1_4/bin/node","sha256":"baf711fcb4123b962f3bc68558ff3f757fdc1186964911d31f31f794a56df1c9"},"python3":{"path":"/opt/homebrew/Cellar/python@3.14/3.14.10/Frameworks/Python.framework/Versions/3.14/bin/python3.14","sha256":"5504147b44ff4544bb4f1039d2b4a7bed66aac3cfa4534471e32ef559687f28d"},"shellcheck":{"path":"/opt/homebrew/Cellar/shellcheck/0.12.0/bin/shellcheck","sha256":"6af507d793f62f5b3ba804d9cf270aa31fb54c6ab5647933205fc9f4db74109b"}},"exit":0,"gates":["full regression"],"last_line":"LANE modules=11 differential=0 held=0 stale=0 flaky=0","log_bytes":18072,"log_sha256":"b600e67eb0680b8cae556d0c2ae792c56f2a9c71965372edf3782866ce9005eb","measured":"12e59add645595b2f71f9c286d9007bd9e49f959","pythons":{"python3":{"distributions":13,"distributions_sha256":"c705d8548cd876f8d9388e0c46724b8c39d7a7844d100ab3739365001b41c444","path":"/opt/homebrew/Cellar/python@3.14/3.14.10/Frameworks/Python.framework/Versions/3.14/bin/python3.14","version":"3.14.10 (main, Oct 25 2026, 17:12:00) [Clang 21.0.0 (clang-2100.3.34.2)]"}},"schema":"full-gate-run-v1","started_at":"2026-12-09T13:28:46Z"}
```

```json
{"argv":["/bin/sh","/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b6-w3/close-round/quality-gates.sh"],"ended_at":"2026-12-09T13:38:15Z","environment":{"CI":null,"LANG":"sha256:297f792bd0768734cdd318f150dea7c95b8ea4d5e61328884748382fc8e10a29","LC_ALL":null,"LC_CTYPE":null,"LIFECYCLE_GATE_SCOPE":null,"LIFECYCLE_GATE_STAGED_PATHS":null,"NODE_OPTIONS":null,"NODE_PATH":null,"PATH":"sha256:1fb0cc4434d7afbbc9ead8f99587f689c6e65867149f6d5d816cbc34444e9f78","PLUMBRULE_PYTHON":"sha256:b97e084f39ae349128a0901451e5c0a0c6117efdccc48aae497a576a8578ecaa","PYTHONHASHSEED":null,"PYTHONHOME":null,"PYTHONPATH":null,"TZ":null,"VIRTUAL_ENV":null},"executables":{"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b6-w3/close-round/quality-gates.sh":{"path":"/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/waves/b6-w3/close-round/quality-gates.sh","sha256":"d91adbc40d3fc57710a1febf7ab56ffca2e85efdc850af17f25c7c0be5e1e56a"},"/bin/sh":{"path":"/bin/sh","sha256":"f338dc2ba97328cb8aa29c57a348abf3267de71ef42ee1adf293b179542f2962"},"git":{"path":"/usr/bin/git","sha256":"ed6f5284033aa2aae6a58427c25ba3ab119947b40365627b24e5d51a4b70a1cd"},"node":{"path":"/opt/homebrew/Cellar/node/26.13.1_4/bin/node","sha256":"baf711fcb4123b962f3bc68558ff3f757fdc1186964911d31f31f794a56df1c9"},"shellcheck":{"path":"/opt/homebrew/Cellar/shellcheck/0.12.0/bin/shellcheck","sha256":"6af507d793f62f5b3ba804d9cf270aa31fb54c6ab5647933205fc9f4db74109b"}},"exit":0,"gates":["quality gates"],"last_line":"QUALITY GATES OK","log_bytes":8164,"log_sha256":"1ef692cecc489649ee1e2fd3ab358d4866f43cf863d67c2a83134b18e94ec364","measured":"12e59add645595b2f71f9c286d9007bd9e49f959","pythons":{"python3":{"distributions":13,"distributions_sha256":"c705d8548cd876f8d9388e0c46724b8c39d7a7844d100ab3739365001b41c444","path":"/opt/homebrew/Cellar/python@3.14/3.14.10/Frameworks/Python.framework/Versions/3.14/bin/python3.14","version":"3.14.10 (main, Oct 25 2026, 17:12:00) [Clang 21.0.0 (clang-2100.3.34.2)]"}},"schema":"full-gate-run-v1","started_at":"2026-12-09T13:38:07Z"}
```

## Architectural changes

Two shapes of one delegated pipeline now exist. The default for every new delegated wave is the two-stage `integrator`/`fix` direct runner (`DIRECT_STAGE_ROLES`, spec stamp `"runner": "direct"`): `tools/workflow_codex.py` `run_wave` (CLI `run-wave`) starts the executors, waits in Python, validates each receipt from disk (`.out`/`.done`) and renders the script, and the delegated `launch.workflow.js` is a guard that throws `DELEGATED_EXECUTOR_NOT_RUN` until it ran. `collect` branches on the relay file (`tools/workflow_codex.py`), the session proof anchors on the integrator record (`tools/delegated_routing.py` `executor_choice_proof`, `stage_due`, `direct_run`, `direct_end`) and retention admits `STAGE_ROLES` minus `launcher` (`tools/wave_driver.py`, `tools/tier_honouring.py`). The historical three-stage shape is kept byte for byte behind `stages(..., include_launcher=True)` for legacy fixtures and replays; the `prepare` CLI never prepares it. No registry, state store, runtime entry or second executor was added; `ORCHESTRATION_CODE_CAP_BYTES` (4,324,000 B) and `TARGET_BYTES` (48,000 B) were not raised, orchestration code is 4,288,783 B (the round added 15,590 B inside the guide's 22,500 B code budget).

## Warnings

1. Pre-existing base-red `reach-new` set. Wave 1's and wave 2's non-final close-round each ended `failed reach-new` (exit 1) on the same 13 modules: tests.test_admission_parity_e2e_4, tests.test_admission_parity_e2e_4_2, tests.test_consumer_chain_e2e_4, tests.test_consumer_chain_e2e_5, tests.test_consumer_chain_e2e_7, tests.test_goal_loop_contract, tests.test_project_context_contract, tests.test_reader_dependencies, tests.test_replan_admission_e2e_2, tests.test_review_cycle_change_brief_contract, tests.test_review_cycle_phase_contract, tests.test_source_reports_admission_e2e and tests.test_tests_review_contract. The coordinator ran exactly these 13 under `PLUMBRULE_TEST_ARTIFACT_LAYOUT=new` in a detached worktree at the planning base `95e3da075255580ee48a03020026df0a0c8e3c12` and all 13 exit 1 there too (logs under evidence/b6-20261209/reachnew-base/), so the red set is not caused by this round: `gate_depth.test_reach`'s `new` half selects modules that are neither in `tests/artifact_layout.py` `LANE` nor `NOT_IN_LANE` and are not layout-safe. `--skip reach-new=…` is refused (`SKIP_STEP_UNKNOWN`). This is a toolkit defect outside the package's target lineage, not carded; no `toolkit-repair` intake or finding ref exists for it yet.
2. OP-03's source `Read how` cannot print its target `True True True`: it names runtime `codex-app-server` (no `RUNTIME_REGISTRY` entry, so `UNREGISTERED_RUNTIME`) and passes `executor_choice_proof`'s keyword-only arguments positionally. After IMPL-3 it prints `False True True` (base `False True False`); the guide's corrected reading prints `True EXECUTOR_INVOCATION_MISMATCH True`. This is a defect of the finding, not of IMPL-3, and the closing outcome review is expected to meet it as an `EFF-nn` (the guide's `## Open at planning`).
3. Writer-sandbox harness refusals. `writer_checks.py` puts `TMPDIR` inside the writer's worktree, so `tests.test_round_evidence` (Agent 3) and `tests.test_delegated_routing` with `tests.test_tier_honouring` (Agent 2) were recorded pending for final integration with `FileNotFoundError ... docs/cycle-state/decisions.md`; Agent 2 ran the same two modules outside the runner (123 tests OK, both layouts). The integrated whole-tree run is green (6976 tests, 0 failed), which settles them.
4. Context figures moved by design. After wave 3 `tests.test_skill_behaviour` and `tests.test_context_budget_rerecord` failed only on recorded figures (review 194,326 live against 193,859 recorded, delivery 240,376 against 239,909); the final close's `context` step re-recorded them and `python3 tools/context_budget_rerecord.py check` prints `context budget: check OK; 0 files changed`. Both families stay under their ceilings (214,000 B and 266,000 B) with their headroom acknowledgements.

## CLAUDE.md Changes Made

No card edits CLAUDE.md. The only change is the final close's `context` step re-recording the figure sentence under `## Quality gates`: `review` 193,859 B to 194,326 B and `delivery` 239,909 B to 240,376 B (2 lines, `git diff --numstat 94d8a8cf62b5774edd29fd239f78975e90e72afd 12e59add645595b2f71f9c286d9007bd9e49f959 -- CLAUDE.md` prints `2 2`), with its fixture tests/fixtures/skill-behaviour/context-budget.json and the recorded history in tests/test_skill_behaviour.py, by `context_budget_rerecord.py apply --advance-provenance`. The `- Version:` line, `version.txt` and `CHANGELOG.md` are unchanged and stay with the operator (B-05).

## Deviations from plan

1. Wave 1 integration repair `0150e3c15f6a933dbf40b776b7c264f829d75214` (orchestrator, `--integration-path tests/test_workflow_codex.py`): wave 1's non-final close-round failed `tests.test_lightweight_contract.ProseAssertionSubjectTests.test_the_live_post_rule_assertion_set_is_clean` because IMPL-2's new `DiskDirectCollectTests.test_stages_renders_each_shape` used `assertIn`/`assertNotIn` over the read integrator brief. The repair replaced them with `assertGreaterEqual(relay.count("launcher-return"), 1)` and `assertEqual(integrator.count("launcher-return"), 0)`; reach-default then passed (128 modules). Record: close-round/12-reach-default.out of run b6-w1.
2. Waves 1 and 2 did not close green: each non-final close-round integrated every writer and then stopped at `reach-new` on the pre-existing base-red set (Warnings 1), so their recorded wave gate exit status is 1. The orchestrator ran the remaining non-final `lint` step itself (`ruff format --check .`, `ruff check .` and `mypy` all clean at 0b4ec746) and the wave readings were re-run by the final close's `readings` step (27 readings ok). The final whole-tree run (wave 3, exit 0) is the verdict of record.
3. OP-03's source reading is measured, not repaired by scope (Warnings 2): IMPL-3 implements OP-03's requested outcome, keeps `executor_choice_proof`'s keyword-only signature and registers no runtime, as the guide decided (choice 12).
4. Writer-reported choices inside the cards: IMPL-2 reworded the role refusal keeping the old pinned text as its prefix, and `collect` now raises `DELEGATED_EXECUTOR_INPUT` for a wrongly suffixed spec path before reading the file. IMPL-3 reworded the `has no launcher stage` refusal (card step 3) to `delegated call <agent> starts with neither a launcher stage nor exactly the direct stages ['integrator', 'fix']`, and its missing-receipt refusal names the `run-wave` subcommand IMPL-1 added. IMPL-1's re-run test also pins each `.brief.txt` mtime (the guide's marker-check mutation alone would stay green), model evidence is captured twice (before any executor starts, and at render), `log_step` was extracted in tests/test_delivery_flow_e2e.py, and historical and direct runs are prepared in separate tests because `inner_redispatch` refuses preparing one wave twice. IMPL-4 added the layout-new sibling `NewDirectRunnerE2ETests` (`DeliveryFlowLayoutCensusTests` requires one), edits the shared fake executor with five asserted one-occurrence text edits at load time and hand-publishes the receipts of the failed and blocked fix cases through `test_workflow_codex.DirectRunnerTests.publish`; `tests/test_runtime_execution_contract.py`, listed in its files, is byte-unchanged.
5. Non-card commits above the wave bases: the two cycle-ledger commits captured as operator-act and gap collections (79c24c44, 68fab033), the reservation commits and the two context re-record commits (b93a86d8, 12e59add); each is inside a collected integration receipt.
6. No toolkit defect other than Warnings 1 was met; it has no `toolkit-repair` intake or finding ref yet.

## Failed / skipped cards

none — all four attempted cards are implemented at the result commit; none is failed, skipped or blocked.

## Suggested Memory Updates

none — nothing personal was discovered in this report.

## Follow-up

The integration capture is taken after every orchestrator commit the delegation it feeds will run above, and a further integration capture is owed before each admission-requiring delegation of the round, so a round with a verification and an outcome review takes two.

Before verifier launch, run `python3 <resolved-toolkit>/tools/round_evidence.py admitted-state --probe --guide <guide> --cards <attempted IDs> …` at current HEAD. Require exit 0; repair missing card receipts or stale writer evidence, then re-collect before launch.

- **Verify next:** in a fresh session run `/impl-verify docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200-impl-report-20261209-1450.md` using this exact implementation-report path; never discover or substitute it.
- The closing outcome review is expected to emit an `EFF-nn` for OP-03 (Warnings 2); the pre-existing `reach-new` red set (Warnings 1) is a toolkit defect to route through `toolkit-repair` outside this package.
- Run `/redo-code-review` after a major wave

## Implementation report authorship

```json
{"admission":{"finding_guard":0,"head":"12e59add645595b2f71f9c286d9007bd9e49f959","preflight":0,"report_sha256":"09d4e38e7921338f00705ad89d1660604d2cff651e8f832c2a789314fdfa6fa2"},"contract":{"runtime_execution_sha256":"76d3e59ba7d6f546eb9d7eefb92896760fdb1d6e029a51a44e8434e48e31bc11","toolkit_commit":"12e59add645595b2f71f9c286d9007bd9e49f959"},"decisions":{"card_outcomes":{"docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-1":"implemented","docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-2":"implemented","docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-3":"implemented","docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-4":"implemented"},"report_sha256":"09d4e38e7921338f00705ad89d1660604d2cff651e8f832c2a789314fdfa6fa2","signer_run_id":"aac111c1fefc862e6"},"schema":"implementation-report-authorship-v1","signer":{"launch_receipt":{"accepted_effort":"high","accepted_model":"claude-sonnet-5-5","issued_at":"2026-12-09T13:41:16.570Z","launch_sha256":"cebe7d506c07ec21a1a7cdea7df7d1d9d8b6efb4026668bb4720eb31a1747f77","native_record":"/Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-b6/55241351-0c54-43e1-ab10-e676428386e2/subagents/workflows/wf_df91b4c6-c3e/agent-aac111c1fefc862e6.jsonl","no_history_run_id":"aac111c1fefc862e6"},"resolution":{"arguments":{"effort":"high","model":"claude-sonnet-5-5"},"authority":"final","model_evidence":{"kind":"cache","payload":{"catalog":{"config":{"id":"ccd","models":[{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"fast_mode":{"name":"Fast mode","options":[{"id":"fast","name":"Enable fast mode","selector_label":"Fast"},{"id":"off","name":"Off"}],"type":"toggle"},"id":"claude-opus-5-5","min_claude_code_version":"2.1.280","name":"Opus 5.5","quick_select":true,"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"medium","effort_levels":["low","medium","high","xhigh","max"],"family":"opus","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"main","short_name":"Opus","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"medium","name":"Medium"},{"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"badge":{"message":"3.5\u00d7 or more usage","variant":"warning"},"id":"max","name":"Max","tooltip":{"content":"Claude thinks longer with Max effort and can consume 3.5\u00d7 or more usage than Medium."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"fast_mode":{"name":"Fast mode","options":[{"id":"fast","name":"Enable fast mode","selector_label":"Fast"},{"id":"off","name":"Off"}],"type":"toggle"},"id":"claude-fable-5-2","min_claude_code_version":"2.1.290","name":"Fable 5.2","notice":{"banner_id":"model_usage_banner_subscription","cta":null,"is_dismissible":false,"text":"Fable is the most capable model and draws down usage much faster than Opus","title":null},"quick_select":true,"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","org_locked_thinking","per_turn_effort","refusal_fallback","rejects_disabled_thinking","web_search"],"default_effort":"medium","default_output_tokens":128000,"effort_levels":["low","medium","high","xhigh","max"],"family":"fable","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"main","short_name":"Fable","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"medium","name":"Medium"},{"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-sonnet-5-5","name":"Sonnet 5.5","quick_select":true,"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"medium","effort_levels":["low","medium","high","xhigh","max"],"family":"sonnet","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"main","short_name":"Sonnet","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"medium","name":"Medium"},{"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-haiku-5-5","name":"Haiku 5.5","quick_select":true,"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"medium","effort_levels":["low","medium","high","xhigh","max"],"family":"haiku","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"main","short_name":"Haiku","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"medium","name":"Medium"},{"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-fable-5-1","min_claude_code_version":"2.1.251","name":"Fable 5.1","notice":{"banner_id":"model_usage_banner_subscription","cta":null,"is_dismissible":false,"text":"Fable is the most capable model and draws down usage much faster than Opus","title":null},"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","xhigh","max"],"family":"fable","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Fable","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"auto_permission_mode":"unavailable","auto_permission_mode_note":"Requires Claude 4.6 or newer","capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-haiku-4-5-20251001","name":"Haiku 4.5","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"family":"haiku","image_limits":{"max_height":1568,"max_image_tokens":1568,"max_width":1568},"max_input_tokens":200000,"max_output_tokens":64000},"section":"overflow","short_name":"Haiku","thinking":{"type":"none"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-sonnet-5","name":"Sonnet 5","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","xhigh","max"],"family":"sonnet","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Sonnet","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"fast_mode":{"name":"Fast mode","options":[{"id":"fast","name":"Enable fast mode","selector_label":"Fast"},{"id":"off","name":"Off"}],"type":"toggle"},"id":"claude-opus-5","name":"Opus 5","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","xhigh","max"],"family":"opus","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Opus","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-fable-5","name":"Fable 5","notice":{"banner_id":"model_usage_banner_subscription","cta":null,"is_dismissible":false,"text":"Fable is the most capable model and draws down usage much faster than Opus","title":null},"runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","xhigh","max"],"family":"fable","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Fable","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-opus-4-8","name":"Opus 4.8","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","xhigh","max"],"family":"opus","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Opus","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-opus-4-7","name":"Opus 4.7","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"xhigh","effort_levels":["low","medium","high","xhigh","max"],"family":"opus","image_limits":{"max_height":2576,"max_image_tokens":4784,"max_width":2576},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Opus","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"id":"high","name":"High"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"xhigh","name":"Extra"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"fast_mode":{"name":"Fast mode","options":[{"id":"fast","name":"Enable fast mode","selector_label":"Fast"},{"id":"off","name":"Off"}],"type":"toggle"},"id":"claude-opus-4-6","name":"Opus 4.6","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","max"],"family":"opus","image_limits":{"max_height":1568,"max_image_tokens":1568,"max_width":1568},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","short_name":"Opus","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"}},{"badge":{"message":"Available until December 17","variant":"neutral"},"capabilities":{"compass":true,"gsuite_tools":true,"mm_images":true,"mm_pdf":true,"web_search":true},"id":"claude-sonnet-4-6","name":"Sonnet 4.6","runtime":{"capabilities":["compass","gsuite_tools","mm_images","mm_pdf","web_search"],"default_effort":"high","effort_levels":["low","medium","high","max"],"family":"sonnet","image_limits":{"max_height":1568,"max_image_tokens":1568,"max_width":1568},"max_input_tokens":1000000,"max_output_tokens":128000},"section":"overflow","selector_badge":{"message":"Leaves Dec 17","variant":"neutral"},"short_name":"Sonnet","thinking":{"description":"Higher effort means more thorough responses, but takes longer and uses your limits faster.","effort_options":[{"id":"low","name":"Low"},{"id":"medium","name":"Medium"},{"badge":{"message":"Recommended","variant":"neutral"},"id":"high","name":"High"},{"id":"max","name":"Max","tooltip":{"content":"May use excessive tokens resulting in long response times and may hit token limits. Use sparingly for the hardest tasks."}}],"type":"effort"},"tooltip":{"content":"Sonnet 4.6 will be removed from Claude Code on December 17. We recommend switching to Sonnet 5.5."}}],"provider_alias_targets":{"fable":{"default":"claude-fable-5-2","per_provider":{"gateway":"claude-fable-5"}},"haiku":{"default":"claude-haiku-5-5"},"opus":{"default":"claude-opus-5-5","per_provider":{"anthropic_aws":"claude-opus-5-5","bedrock":"claude-opus-5-5","foundry":"claude-opus-4-6","gateway":"claude-opus-4-7","mantle":"claude-opus-5-5","vertex":"claude-opus-5-5"}},"sonnet":{"default":"claude-sonnet-5-5","per_provider":{"anthropic_aws":"claude-sonnet-4-6","gateway":"claude-sonnet-4-6"}}},"settings_vocabulary":{"create_mode":{"default":1},"effort_level":{"high":3,"low":1,"max":5,"medium":2,"xhigh":4},"thinking_mode":{"auto":2,"extended":1,"off":3}}},"state":{"id":"ccd","model":"claude-opus-5-5","selection_source":"user_setting","thinking":{"effort":"high","type":"effort"},"thinking_by_model":[{"id":"claude-fable-5-2","thinking":{"effort":"high","type":"effort"}},{"id":"claude-opus-5-5","thinking":{"effort":"high","type":"effort"}},{"id":"claude-sonnet-5-5","thinking":{"effort":"medium","type":"effort"}},{"id":"claude-haiku-5-5","thinking":{"effort":"medium","type":"effort"}},{"id":"claude-fable-5-1","thinking":{"effort":"max","type":"effort"}},{"id":"claude-fable-5","thinking":{"effort":"max","mode":"auto","type":"effort_and_mode"}},{"id":"claude-opus-5","thinking":{"effort":"max","type":"effort"}},{"id":"claude-opus-4-8","thinking":{"effort":"xhigh","mode":"auto","type":"effort_and_mode"}},{"id":"claude-opus-4-7","thinking":{"effort":"xhigh","type":"effort"}},{"id":"claude-opus-4-6","thinking":{"effort":"high","type":"effort"}},{"id":"claude-sonnet-5","thinking":{"effort":"high","type":"effort"}},{"id":"claude-sonnet-4-6","thinking":{"effort":"high","type":"effort"}}]},"surface":"ccd"},"fetchedAt":1796823020831,"staleAt":1796826473463,"version":2},"resolved_at":1796823647603.6821,"schema":"claude-model-evidence-v1","sha256":"1fb4c8e83e51a9a7a7614fb3824be74d824acd8195206614ac5183375fc5a09b","source":"/Users/botmateusz/.claude/cache/model-catalog/d7940f60-0e63-4fb4-8fda-e5e3afdc8711-3bd68b91137a-ccd.json"},"model_evidence_seconds_left":2825,"model_evidence_stale_at":"2026-12-09T14:27:53Z","placement":{"profile":"default","tier":"standard"},"profile":"default","resolved":{"effort":"high","model":"claude-sonnet-5-5"},"runtime":"claude-code","schema":"cardless-rung-v1","selectors":["model","effort"],"source":"contract","task_class":"synthesis/integration","tier":"standard"}}}
```

## Handoff
- Source: `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md`
- Scope: `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-1`, `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-2`, `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-3`, `docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md#IMPL-4`
- State: implemented
- Evidence: `12e59add645595b2f71f9c286d9007bd9e49f959` and `python3 tools/concurrent_test_run.py` (whole tree at the result commit, `Ran 6976 tests in 424.0s across 191 modules (0 failed)`)
- Next: `/impl-verify docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200.md docs/impl-guides/operator-findings-20261209-1147-b6-deterministic-luna-delegation-impl-guide-20261209-1200-impl-report-20261209-1450.md`
