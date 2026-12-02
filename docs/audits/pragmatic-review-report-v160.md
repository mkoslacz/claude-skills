# Pragmatic Review — v160

## Review moment
- **Date:** 2026-12-02 00:42:20
- **Branch:** claude/delivery-overhead-cuts-20261013 (reviewed in detached shared clones at the reviewed commit, the stuck run's own reservation)
- **Commit:** 1081a0d7d326dbe9ef3cc676deedfd58c4f67958 — docs: reserve planned dispatch c30-g423-w2 for wave 2 of docs/impl-guides/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane-impl-guide-20261201-2136.md
- **Scope:** one class finding in the 16.12.48 class form (`references/finding-class.md`, operator decision G-391, "fix classes, not instances"): the delegated collector reads a card's status from every line the card's ID leads, so a later readings line stops a whole wave. Blocker mode (G-426): the report and the patch return as soon as their targeted tests pass, and the extended sweeps stay with the gates.
  - **Trigger.** The toolkit's own G-423 cycle. Run `c30-g423-w2` is wave 2 of the guide above: one delegated Codex agent for `IMPL-2`, `IMPL-3`, `IMPL-4` and `IMPL-6`, reserved at the reviewed commit. Its executor returned `CODEX-EXIT=0` and a report whose status block reads `- **IMPL-2: OK** — …` for each card. Under `### Readings and size pins` it then lists each card's reading as a line led by the card's ID. The integrator stopped at `collect`, the fix stage made no change, and the coordinator's standing rule forbids a commit between a wave's prepare and its close. The brief and the run's returns were treated as data, and every claim was reproduced before it was believed. No consumer repository was read.
  - **Toolkit text read:**
    - `tools/workflow_codex.py`: `_CARD_STATUS_LEAD`, `_CARD_STATUS`, `_WORKSTREAM_STATE`, `_executor_report`, `_executor_report_lines`, `final_block_lines`, `_executor_result`, `_all_measure_only`, `completed`, `collect`, `_close_agent`, `close_receipts`, `write_close_record`, `render_workflow` (the generated pipeline), `resume_workflow`, `read_spec`, `_bind_executor_record`.
    - `tools/delegated_routing.py` (`stage_due`, `_launcher_all_measure_only`, `terminal_card_statuses`); `tools/wave_driver.py` (`render_brief`'s return template, `close_round`, `close`, `no_writer_commit`, `retain_workflow_records`, `_admit_delegated_run`, `_workflow_final_reply`); `tools/round_close.py` (`integrate`, `resume_machine`, `_ledger_spent_rounds`); `tools/round_evidence.py` (`generate_round`, `resolve_produced_commit`, `ownership_diagnosis`, the unadmitted-writer route); `tools/inner_redispatch.py`; `tools/lifecycle_gate_dispatch.py` (`targeted_gate_modules`).
    - Swept for the class: `tools/codex_wave.py`, `tools/worker_terminal_record.py`, `tools/report_preflight.py`, `tools/round_evidence.py`, `tools/tier_honouring.py`, `tools/critical_paths.py`, `tools/codex_native.py`, `tools/codex_thread.py`, `tools/report_kit.py`.
    - Contracts: `start-impl/SKILL.md`, `references/worker-execution-protocol.md`, `references/runtime-execution.md`, `references/inline-repair.md`, `references/finding-class.md`, `references/untrusted-content.md`, the guide's `## Execution plan` and integration notes.
    - History: `dab1a2cc`, `950ae064`, `48e5b4e7`, `04a50d97`, `8ddd2a6c`, `docs/audits/operator-decisions-20261019-0815-delegation-cycle-gates.md` (G-01), and the consumer report behind G-425 (abdiag, read for question (d)).
  - **Where readings ran.**
    - `…/c30-next-20261116/v160/base`: a clean shared clone at the reviewed commit. The base sweep, the corpus census and the route tests ran there (R4, R3, R7, R8).
    - `…/v160/clone`: the brief's clone. `fix-CR-01.patch` was written and run there (R2, R4, R5, R9), and this report was staged there (R11).
    - `…/v160/rc`: the patch applied from its file, then one piece reverted at a time (R4, R6). `…/v160/apply` holds the apply check (R10).
    - `…/v160/mirror/run`: byte copies of the stuck run's `.launch.json`, `.out`, `.done`, `.launcher-return.txt` and briefs, with only the spec's paths rewritten (`probes/mirror_spec.py`), so a patched `collect` could run without writing into the stuck run (R1, R2).
    - Each run sourced `env.sh`, unset `TMUX` and `TMUX_PANE`, set the private `PLUMBRULE_HOST_GATE_LOCK` and used a fresh `TMPDIR` from `mktemp -d`. Git was 2.54.0 (Apple Git-157), Python 3.14.10.
    - The stuck run was only read: no file under `records.noindex/c30-g423-w2/` changed, and `worktrees/B` still shows its 10 uncommitted paths (R2).
- **Reviewer:** Claude (pragmatic-review skill)
- **Toolkit version:** 16.12.60

## Summary

**The refusal is a toolkit defect, reproduced on a synthetic report and on the run's own `.out` (R1).** `_executor_report_lines` treats every line the `IMPL-n` lead matches as a status line, wherever it stands. So a readings line after a valid status block refuses the whole report (`DELEGATED_EXECUTOR_STATUS: malformed card status 'IMPL-2: …'`), and `collect` exits 2. The same report without that line collects. Close admission reads the same hash-bound `.out`, so at the reviewed commit `c30-g423-w2` cannot be closed at all: not with the bytes committed, removed or left in place.

**It is one class with three instances**: every reader that decides which line is a card's status. Besides the status reader, `_all_measure_only` counts every `OK — measure-only` line and the generated pipeline every status row. So a summary that repeats a status, which the status reader has admitted as one report since `48e5b4e7`, reads as "not all measure-only" and refuses a measure-only workstream.

- **CR-01 (❌ crit.): one status position.** A card's status is the first line its ID leads, where the brief's return block prints it. A later line it leads is a status only when it carries a status word, and then it must agree. The measure-only readers read that same position, and the duplicated line normalisation becomes one function. The refusals that matter are kept: a status position that is not OK or FAILED, conflicting statuses, an undeclared card's status, a missing card, and the terminal-state rules. Instances: 3, all in `tools/workflow_codex.py`; patched: 0. All 49 other retained executor reports of this toolkit's runs read identically (R3).
- **The stuck run's way out** keeps the executor's bytes. Land the fix as one orchestrator commit, resume only workstream B's integrator stage, and close wave 2 with the fix's paths declared as integration repairs. It **needs the standing rule waived** for that one commit, as operator decision G-01 waived it on 2026-10-19 for the same reader. No route keeps the bytes without a toolkit change the run can see before its close. See question (d).

**Lens note.** CR-01 is a subtraction: it removes a refusal that no decision asked for, and it collapses three readings of the status position into one rule. The rule is the first line a card leads. The normalisation is one helper, and no reader counts lines. It adds no state, no format and no field to the brief.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | First found by: review — own cycle, run `c30-g423-w2` of the G-423 guide<br>**Three readers decide which line of a delegated executor's report is a card's status, each by the line's lead alone.**<br>• `tools/workflow_codex.py:491` `_executor_report_lines`, the one status reader behind `collect`, close admission (`_close_agent`), `resume_workflow`, `delegated_routing.stage_due` and `terminal_card_statuses`. Any line the lead `IMPL-n` plus a separator matches must carry OK or FAILED, else `DELEGATED_EXECUTOR_STATUS: malformed card status …`. Measured: the run's readings list, one line per card led by its ID.<br>• `tools/workflow_codex.py:605` `_all_measure_only`, behind close admission, `resume_workflow` and `delegated_routing._launcher_all_measure_only` (retain). It counts every `OK — measure-only` line, so a repeated summary reads as "not all measure-only", and the workstream is refused `DELEGATED_NO_DELIVERY`.<br>• `tools/workflow_codex.py:1029` `render_workflow`: the generated pipeline's `cardRows` makes the same count at the launcher. It returns `DELEGATED_NO_DELIVERY` before the integrator runs.<br>Class: every reader of a delegated executor's card statuses reads a card's status only at its status position, the first line the card's ID leads, so a later line it leads (a reading, a size pin, a deviation or a repeated summary) never refuses, recounts or flips the reading; sweep: `python3 -c "import inspect,json,subprocess as s,sys;from pathlib import Path as P;from unittest import mock;sys.path.insert(0,'.');from tools import workflow_codex as w;F=lambda f:print(f'tools/workflow_codex.py:{inspect.getsourcelines(f)[1]}');a='IMPL-1: OK — measure-only\nTerminal state: complete\n';b=a+'- IMPL-1: OK — measure-only';w.final_block_lines('CODEX-FINAL-BEGIN\n'+a+'- IMPL-1: '+chr(96)+'a reading'+chr(96)+'\nCODEX-FINAL-END',['IMPL-1'],require_complete=True) is None and F(w._executor_report_lines);w._all_measure_only('CODEX-FINAL-BEGIN\n'+b+'\nCODEX-FINAL-END\n',['IMPL-1']) or F(w._all_measure_only);mock.patch('tools.claude_models.require_pair').start();mock.patch('tools.claude_models.expires_at',return_value=9e12).start();j=w.render_workflow(guide=P('g'),wave=1,agents=[{'cards':['IMPL-1'],'stages':[{'role':x,'label':x,'model':'m','effort':'e','model_evidence':{},'prompt':x} for x in w.STAGE_ROLES]}]);h='const args={launchedAt:1};const phase=()=>{};const parallel=t=>Promise.all(t.map(f=>f()));const R='+json.dumps(['CODEX-EXIT=0\nWRAPPER-EXIT=0\nCODEX-OUT-SHA256='+'0'*64+'\nCODEX-DELIVERY=[]\nCODEX-FINAL-BEGIN\n'+b+'\nCODEX-FINAL-END\n','REMEASUREMENT=PASS'])+';let n=0;const agent=async()=>R[n++];(async()=>{'+j.replace('export const meta','const meta')+'})().then(v=>console.log(JSON.stringify(v)))';isinstance(json.loads(s.run(['node','-e',h],capture_output=True,text=True).stdout)[0],dict) and F(w.render_workflow)"`; instances: 3 | **Paid now: a toolkit cycle is stopped mid-attempt with four cards' bytes uncommitted, and the run cannot be closed in any form at the reviewed commit.**<br>• Run `c30-g423-w2`: Codex `gpt-6-luna` `max`, 71 minutes (`.started` 22:55:44 to `.done` 00:07:07), 37,255,104 input tokens (36,799,232 cached) and 212,204 output tokens. Its delivery is 10 files, +1,651/−3 lines (`git -C worktrees/B diff --shortstat`), uncommitted.<br>• `collect` exits 2 on the run's own `.out` (R1). Close admission parses the same `.out`, the launcher is single-launch, and `CODEX-OUT-SHA256` binds the bytes.<br>• **Third time this reader has stopped a wave on an unambiguous report.** 2026-10-15 `950ae064` (run parity-w1: an em dash after the card, a missing `Terminal state:`). 2026-10-19 `48e5b4e7` (runs dlg-w1 and dlg-w1b: heading-marked statuses, `complete.`, a repeated summary; operator decision G-01). 2026-12-02, this run. Each time one more line shape was admitted.<br>• Corpus (R3): of the 50 retained executor reports of this toolkit's own runs, this is the only one in which a card leads more than one line.<br>**Size:** `fix-CR-01.patch` numstat: `34 14 tools/workflow_codex.py`, `95 0 tests/test_delegated_pipeline_integrity.py`, `44 0 tests/test_workflow_codex_reports.py` | **Nothing a reader relies on.**<br>• The status line itself reads exactly as before: decorations, separators, the header fallback and every terminal-state rule are unchanged. The 49 other retained reports give identical statuses, terminal states and measure-only answers (R3).<br>• **Still refused**, pinned by `test_completed_keeps_refusing_the_status_position_and_conflicts` and the existing refusal tests:<br>– a status position that is not OK or FAILED (`IMPL-8: ok`, `MAYBE`), even when a later line names a status word;<br>– a reading placed before the card's status line;<br>– a later status word that conflicts (`duplicate card status`);<br>– a status word for an undeclared card (`unknown card status`);<br>– a card with no status line (`missing card status`);<br>– malformed, duplicate or missing terminal states.<br>**What moves:**<br>• A later line a declared card leads, or an undeclared card's line, without a status word is commentary.<br>• A measure-only declaration counts only at the card's status position. A repeated summary no longer refuses it, and a later line can no longer create it.<br>• The generated pipeline counts a card's repeated status rows once. It stays no stricter than the Python reader, whose `collect` remains the gate. | **For refusing an unreadable status:** `dab1a2cc` ("an executor-declared failure starts the fix stage"): `completed()` "parses one OK/FAILED line per declared card and the terminal state". A status that cannot be read must not default to OK. Kept.<br>**For the tolerances:** `950ae064` (dashes, the header's terminal state) and `48e5b4e7` under G-01 of `docs/audits/operator-decisions-20261019-0815-delegation-cycle-gates.md`: "a conflicting status, a malformed or unknown card, a missing card, two terminal states and a missing terminal state still refuse". All kept.<br>**For the measure-only count:** `04a50d97` and `8ddd2a6c` (IMPL-14, 2026-10-22/23): "A mixed workstream, a malformed measure-only declaration and an executor-FAILED card … still refuse". All kept. Both commits came after `48e5b4e7` had made a repeated status legal, and neither mentions repeats.<br>**For refusing a later non-status line a card leads: none found.** No commit, decision or test asks for it. The one shape test, `### IMPL-8: MAYBE` as the card's only line, still refuses. The refusal follows from keying on the lead: `950ae064` widened it from `^IMPL-[^:]+:` to `_CARD_STATUS_LEAD`.<br>Searched `git log -S` on `malformed card status`, `_CARD_STATUS_LEAD`, `repeats a status verbatim`, `_all_measure_only`, `declaredMeasureOnly` and the old lead, CLAUDE.md and the G-01 register. | **Subtract the lead-only reading: one status position for all three readers.**<br>• `_report_line` is the one normalisation; the two copied blocks go.<br>• `_executor_report_lines`: a line a declared card leads without a status word refuses only at the card's status position, its first such line. Later, or for an undeclared card, it is commentary.<br>• `_all_measure_only` reads each card's status position once (`positions.setdefault`).<br>• The generated `cardRows` keeps each card's first status row.<br>**Pins:**<br>• `ExecutorOutcomeTests.test_completed_reads_each_card_at_its_status_position` and `test_completed_keeps_refusing_the_status_position_and_conflicts`.<br>• `GeneratedRouteTests.test_generated_route_and_stage_due_agree_past_card_led_readings` and `IntegrationTableAndCloseTests.test_close_admits_a_report_whose_readings_its_cards_lead` (`tests/test_delegated_pipeline_integrity.py`).<br>• `ExecutorReportTests.test_all_measure_only_reads_each_card_status_position_once` and `DelegatedCardAdmissionTests.test_generated_workflow_counts_a_repeated_measure_only_status_once` (`tests/test_workflow_codex_reports.py`).<br>**Revert controls (R6):** the reviewed reader fails all six tests (C0). Reverting one piece fails only the pins that read through it (C1–C3).<br>**Inline fit: no.** One code file changes by +34/−14 lines, over the 3/3-line bound, and `references/inline-repair.md` places no inline repair "between a wave's prepare and its close". Route: P1 (`--commit-index --targeted-gate`), whose targeted gate selects the 12 modules R5 ran. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v160.md#CR-01` | readers of a delegated executor's card statuses that refuse, recount or flip a report because of a later line a card's ID leads | `python3 -c "import inspect,json,subprocess as s,sys;from pathlib import Path as P;from unittest import mock;sys.path.insert(0,'.');from tools import workflow_codex as w;F=lambda f:print(f'tools/workflow_codex.py:{inspect.getsourcelines(f)[1]}');a='IMPL-1: OK — measure-only\nTerminal state: complete\n';b=a+'- IMPL-1: OK — measure-only';w.final_block_lines('CODEX-FINAL-BEGIN\n'+a+'- IMPL-1: '+chr(96)+'a reading'+chr(96)+'\nCODEX-FINAL-END',['IMPL-1'],require_complete=True) is None and F(w._executor_report_lines);w._all_measure_only('CODEX-FINAL-BEGIN\n'+b+'\nCODEX-FINAL-END\n',['IMPL-1']) or F(w._all_measure_only);mock.patch('tools.claude_models.require_pair').start();mock.patch('tools.claude_models.expires_at',return_value=9e12).start();j=w.render_workflow(guide=P('g'),wave=1,agents=[{'cards':['IMPL-1'],'stages':[{'role':x,'label':x,'model':'m','effort':'e','model_evidence':{},'prompt':x} for x in w.STAGE_ROLES]}]);h='const args={launchedAt:1};const phase=()=>{};const parallel=t=>Promise.all(t.map(f=>f()));const R='+json.dumps(['CODEX-EXIT=0\nWRAPPER-EXIT=0\nCODEX-OUT-SHA256='+'0'*64+'\nCODEX-DELIVERY=[]\nCODEX-FINAL-BEGIN\n'+b+'\nCODEX-FINAL-END\n','REMEASUREMENT=PASS'])+';let n=0;const agent=async()=>R[n++];(async()=>{'+j.replace('export const meta','const meta')+'})().then(v=>console.log(JSON.stringify(v)))';isinstance(json.loads(s.run(['node','-e',h],capture_output=True,text=True).stdout)[0],dict) and F(w.render_workflow)"`, run from the repository root with `node` on `PATH`. It is a behavioural reading, not a text match: each reader gets a planted report, and its line prints only when it refuses, recounts or flips that report. The three revert controls C1–C3 (R4) each print exactly their own instance. | 3 instances: `tools/workflow_codex.py:491`, `tools/workflow_codex.py:605`, `tools/workflow_codex.py:1029`; target: 0 |

## Questions answered

1. **(a) Reproduction** (R1 base, R2 patched; `probes/repro_a.py`).
   - **Synthetic report.** A status block (the brief's header, `Base:`, `Commit:`, then `- **IMPL-2: OK** — …` and `- **IMPL-3: OK** — …`) followed by `### Readings and size pins` and one line, `- IMPL-2:` plus a code span holding `writer-check ran: family fixture, 1 of 1 run(s) exited 0`:
     - with the readings line, at the reviewed commit: `` REFUSED DELEGATED_EXECUTOR_STATUS: malformed card status 'IMPL-2: `writer-check ran: family fixture, 1 of 1 run(s) exited 0`' ``, both from `_executor_report_lines` and from `completed()`, the function `collect` calls;
     - without it: `({'IMPL-2': 'OK', 'IMPL-3': 'OK'}, 'complete')`.
   - **The run's own `.out`**, a byte copy with SHA-256 `ea315e4f…25f5`, refuses identically. `workflow_codex.py collect --spec mirror/run/codex-B.launch.json` exits 2 with the same line.
   - **Patched**, every case reads `OK`/`complete`. `collect` on the mirror exits 0 with `card_statuses` OK for `IMPL-2`, `IMPL-3`, `IMPL-4` and `IMPL-6`, `terminal_state: complete` and `failed_cards: []`. Its record sidecar was written in the mirror only.

2. **(b) The owning contract, quoted at the reviewed commit.**
   - **The return shape**, `tools/wave_driver.py:1306–1322` (`render_brief`), one block per card:

     ```text
     ## Return this workstream report
     {agent.label} — {complete | blocked}
     Base: {git rev-parse HEAD you observed}
     Commit: not committed — orchestrator integrates
     IMPL-n: {OK or FAILED}
       Root cause/Fix: {one line}
       Reading re-run: {the pasted output}
       DoD: {n}/{total} | Tests: {n} new | Files: {exact list}
     Changed paths: {exact list}
     Pending integration checks: {none, or the verbatim stdout of `… pending`}
     Terminal state: complete | blocked
     Workspace closeout: {git status --porcelain, verbatim}
     Deviations: {none, or each with its reason}
     ```

     - The same brief's `## Measured claims` section (`:1294–1299`) prints its own lines as `` - IMPL-n: copy its `#### Reading at guide time` cell verbatim from the guide, re-run targeted readings after your change and paste the output. ``
     - `executor_text` (`tools/workflow_codex.py:107–110`) adds that a card's status line may end `— sandbox refused <command>` or `— measure-only`.
     - So the brief prescribes exactly one status line per card, at a fixed position. It also invites `IMPL-n:`-led lines elsewhere: pasted readings under each card, and its own list of readings. The executor's `### Readings and size pins` list copies the brief's `- IMPL-n:` form.
   - **The collector, verbatim:**
     - `_executor_report`: "Read exact card statuses and terminal state from the executor's final block."
     - `_executor_report_lines`: "Read statuses and terminal state from an already selected report body." Its comment: "Executors decorate the brief's lines in practice: a heading or list marker, bold markers and trailing padding, and a card line may carry a one-line summary." And on repeats: "A summary block that repeats a status verbatim is one report; two different statuses for one card are not."
     - Above the regexes: "A card status may follow the card with a colon, an em or en dash, or a spaced hyphen: the 16.3.0 extended wave's executor wrote `IMPL-1 — OK. Root cause/fix: …`."
   - **Is the strictness intended? Yes for the status line, no for the lines after it.**
     - `dab1a2cc` made the executor's own `FAILED` start the fix stage. So a status that cannot be read must refuse rather than default to OK. Tests pin `IMPL-8: MAYBE`, `IMPL-8 — MAYBE` and `### IMPL-8: MAYBE`, and G-01 lists what still refuses.
     - Every recorded change since then widened what a status line may look like. None decided that a non-status line a card leads must refuse. That refusal is a side effect of keying on the lead, and no test exercises it.
   - **What must stay refused** (kept and pinned, R5/R6):
     - a card's status position that is not exactly OK or FAILED (a typo, a case change, `MAYBE`, `FAIL`), even when a later line carries a status word;
     - two different statuses for one card;
     - a status word for an undeclared card;
     - a declared card with no status;
     - a malformed, duplicate or missing terminal state;
     - a measure-only claim that is not at the status position, and a mixed or `FAILED` measure-only workstream.

3. **(c) The class, the sweep and the smallest fix** (R3–R6).
   - **Every report reader keyed on an `IMPL-n` lead at the reviewed commit:**

     | Reader | Reads | In class |
     |---|---|---|
     | `workflow_codex._executor_report_lines` (via `collect`, `completed`, `_close_agent`, `resume_workflow`, `final_block_lines` → `stage_due`, `terminal_card_statuses`) | each line of the final block | **instance 1** (measured) |
     | `workflow_codex._all_measure_only` (close admission, `resume_workflow`, `delegated_routing._launcher_all_measure_only` → retain) | each `OK — measure-only` line | **instance 2** |
     | `render_workflow`'s generated `cardRows` / `declaredMeasureOnly` | each status row of the relayed block | **instance 3** |
     | the generated `executorRequiresFix` | a `FAILED` status word on any lead line | no: a later `FAILED` is the card's status or a conflict the Python reader refuses |
     | `_WORKSTREAM_STATE` and the `Terminal state:` reader | another lead | no: duplicate terminal states are a G-01-kept refusal |
     | `_table_rows`, the commit-subject card list `[IMPL-n, …]`, `delegated_routing._remeasurement_failed` | 7-cell integration rows, a subject's end, one exact line | no |
     | `codex_wave`, `worker_terminal_record`, `codex_native`, `codex_thread` | JSON receipts and native records | no: 0 `IMPL` lead readers (`grep -c IMPL` = 0 in each) |
     | `round_close` (`CARD_HEADING`, `CARD_BLOCK`, `CARD_REF_ROW`), `report_preflight` (`CARD_HEADING`, `CARD_REFERENCE`), `wave_driver` (`CARD_BLOCK`, `CARD_HEADING`), `round_evidence` (`CARD_HEADING`, the `unadmitted-writer:` line), `tier_honouring.AGENT_CARD_LIST`, `critical_paths.CARD_HEADING` | a guide's `### IMPL-n:` card headings, table cells, plan agent lines and one fixed-format line | no: a structural position, and repeated headings are refused by `wave_driver.repeated_card_headings` |
     | `wave_driver._workflow_final_reply` / `_workflow_final_text` | the final transcript row | no: they hand the text to instance 1 or 2 |

     **Count: 3**, all in `tools/workflow_codex.py`, as the sweep prints at the reviewed commit (R4). Patched: 0.
   - **Why the first line a card leads, and not a block boundary.** The brief's template puts each card's pasted reading between status lines. Executors decorate with bullets, bold, headings and blank lines in varying ways. So "the lines before the first section" or "the first contiguous run" would need a boundary rule that every shape must satisfy. The first line a card leads needs none, and it reads all 50 retained reports with no other change (R3).
   - **The smallest fix that keeps the refusals that matter** is the patch: a later non-status line a card leads, or an undeclared card's line, continues, and the status position, conflicts, unknown and missing cards and terminal states still refuse.
   - **Controls.**
     - The sweep prints all three instances at the reviewed commit and nothing patched. Reverting each piece prints exactly that piece's instance: C1 `:504`, C2 `:620`, C3 `:1048` (R4).
     - The six new tests all fail on the reviewed reader (C0). Each revert fails only the pins that read through it (R6).

4. **(d) The lawful route for the stuck run.**
   - **Today nothing closes it** (R7 names the tests behind each step):
     - `close-round 2 c30-g423-w2` stops at `capture-agent-2`: "close-round never commits delegated bytes: in {workspace}, commit them through the writer, remove them, or ignore them in the target repository" (`tools/wave_driver.py:6171–6179`).
     - Past that step, close admits each delegated workstream through `collect` or `completed` on the same `.out` (`tools/workflow_codex.py:1263`). That holds whether the bytes were committed in the worktree, as the guide's wave-2 note says ("The integration owner then commits the workstream's bytes through `--commit-index`"), or removed. Admission refuses, and the handover says "Delegated admission is refused; resolve the listed workstream refusals and rerun this invocation. This handover does not close the wave." (`:6238–6240`).
     - `workflow_codex.py resume --from-role integrator` refuses too: `resume_workflow` calls `completed(spec, initial_return)` before it renders (`:1898`).
   - **A HEAD moved after prepare is tolerated; a dirty checkout is not.**
     - `round_close.integrate`: "The primary checkout must still contain the wave base before the first pick, so unrelated commits can be preserved while a writer's bytes are integrated". It refuses only "integrate/base: HEAD {head} does not contain the wave base {base}" (`tools/round_close.py:469–498`), and "integrate/dirty" while picks are pending.
     - Pinned by `RoundCloseIntegrateTests.test_an_out_of_band_commit_after_a_partial_close_is_preserved`, `test_head_that_does_not_contain_the_wave_base_refuses` and `test_a_dirty_checkout_refuses_while_writer_commits_are_still_pending` (R7). So the fix must be committed, not left in the working tree.
     - The integration capture spans `1081a0d7..HEAD`, so the fix commit's paths reach `round_evidence collect` as the integration writer's. They are refused ("writer 'orchestrator:integration' changed outside guide ownership: […]") unless declared: "pass --integration-path {path} and --integration-repair {path}=<reason> to close or close-round" (R7). The worktree-B commits are resolved by their own trees (`resolve_produced_commit`), so a commit beneath the picks does not disturb their attribution. The fix touches none of Agent 2's or Agent 3's files.
   - **A wave closed "blocked — no writer commit" is unreachable here, and no route spends a delivery round.**
     - `blocked` exists only under `--final` (`tools/wave_driver.py:3645`: `blocked = (inputs.final and no_writer_commit(…) and not delegated_writers and not evidence_only_admission(declared))`). Wave 2 is not the last wave. Even a `--final` close would not block, because Agent 1 delivered in wave 1 ("one writer that committed lifts the rule for its siblings").
     - Closing a wave writes no ledger iteration row. The ledger has one row, Iter 0 (package, Delivery round 0). `resume_machine` reads spent rounds from observation rows (`_ledger_spent_rounds`) and requires them to equal the linked completed attempts (implementation report → verification): "resume: linked completed attempts do not cover ledger baseline + 1 through current cost" (`tools/round_close.py:7158`).
     - The abdiag stop came from O(2) recording delivery round 2 for an attempt that ended blocked with no report and no verification. The lesson for any route here: write no observation that advances the delivery round until that round has its implementation report and verification.
     - The `c30-g423-w2` reservation is already a spent cost event ("A reservation is a cost event even when its launch aborts"), and the integrator resume adds none.
   - **The cheapest route that keeps the executor's bytes** follows G-01's shape. Run it from `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` after `source …/scripts/env.sh; unset TMUX TMUX_PANE; export PLUMBRULE_HOST_GATE_LOCK=$E/records.noindex/private-host-gate.lock`, as `scripts/close-g423-w1.sh` does:

     ```text
     # 1. one orchestrator commit: the collector fix and its pins (P1; waiver needed)
     git apply $E/v160/fix-CR-01.patch
     git add -- tools/workflow_codex.py tests/test_delegated_pipeline_integrity.py tests/test_workflow_codex_reports.py
     python3 tools/lifecycle_gate_dispatch.py --root . --commit-index --targeted-gate --message-file <msg: "fix: read each executor card status at its status position", naming the waiver and v160 CR-01> --path tools/workflow_codex.py --path tests/test_delegated_pipeline_integrity.py --path tests/test_workflow_codex_reports.py
     # 2. render the resume of workstream B's later stages (fails closed if a stage no longer renders its retained brief)
     python3 tools/workflow_codex.py resume --spec $E/records.noindex/c30-g423-w2/codex-B.launch.json --from-role integrator --through-role fix
     # 3. launch $E/records.noindex/c30-g423-w2/codex-B.resume-integrator-through-fix.workflow.js with the Workflow tool:
     #    its integrator runs collect (exit 0), commits IMPL-2, IMPL-3, IMPL-4 and IMPL-6 in worktrees/B with
     #    `Executed-by: codex gpt-6-luna max (delegated)`, writes codex-B.integration.md with the
     #    tests.test_lightweight_contract row, and ends REMEASUREMENT=PASS
     # 4. close wave 2 over both Workflow directories, declaring the fix's paths
     python3 tools/wave_driver.py close-round 2 c30-g423-w2 --root . --records-root $E/records.noindex \
       --workflow-dir /Users/botmateusz/.claude/projects/-Users-botmateusz-workspaces-claude-claude-skills-overhead-cuts/04987605-2793-42c9-8947-388e1b544925/subagents/workflows/wf_872b2656-7a9 \
       --workflow-dir <the resume Workflow's directory> \
       --integration-path tools/workflow_codex.py --integration-repair 'tools/workflow_codex.py=v160 CR-01: collect refused c30-g423-w2' \
       --integration-path tests/test_delegated_pipeline_integrity.py --integration-repair 'tests/test_delegated_pipeline_integrity.py=v160 CR-01 pins' \
       --integration-path tests/test_workflow_codex_reports.py --integration-repair 'tests/test_workflow_codex_reports.py=v160 CR-01 pins'
     # 5. continue with the handover's next_command (prepare wave 3 at the integration head); carry the same three
     #    --integration-path/--integration-repair pairs to close-round 3 c30-g423-w3 --final and launch-verify
     ```

     - Retain should keep the launcher and both integrator attempts, the shape `NativeRecordRetentionTests.test_an_integrator_resume_uses_the_kept_launcher_and_replaces_its_stage_record` pins (R7). Its `retain_role` also keeps a stage that has a transcript, so the original fix transcript stays; that pairing was not probed (see What was not done).
     - Close then admits workstream B and picks its four commits onto the fix commit. Collect attributes the fix's three paths to the integration owner.
     - After the cycle: record the waiver in the decision register (as G-429 is "owed after cycle"). Close CR-01 with a `landed` row on the fix commit, with this report's sweep at 0.
   - **Plainly: yes, this route needs the coordinator's standing rule waived, for exactly one commit** between `c30-g423-w2`'s prepare and its close. `references/inline-repair.md` states the same placement for the inline form ("Never … between a wave's prepare and its close, or during `close-round`"). G-01 approved exactly this shape on 2026-10-19 ("Committed through `--commit-index`; then only workstream B's integrator stage is resumed … A one-time exception").
   - **No route avoids a waiver:**
     - The run's own toolkit refuses its executor's report, and the `.out` and the launcher are bound. Every route that keeps the bytes needs a toolkit change the run sees before its close. A committed change is this waiver.
     - An uncommitted edit fails twice. It breaks "Edit the toolkit in an isolated worktree and integrate after its required local gate passes; active runs retain their pinned version" (CLAUDE.md). And close's `integrate` refuses it as `integrate/dirty`.
     - A patched side checkout cannot serve either: the retained integrator prompt runs `collect` from the primary path, and `resume_workflow` refuses a stage whose prompt changes.
     - Discarding the bytes and preparing a successor wave-2 run is strictly worse. It also commits after this run's prepare, a run that never closes. It spends the attempt's only internal repair cycle ("repeated planned work must be an explicit repair cycle"; Limit 1). It repeats the Codex run. And its final close must reconcile an unclosed run of wave 2, which was not probed.
     - The unadmitted-writer route is no way out either: it needs a committed decision register row, and it adopts writers whose launch was not admitted.

## Readings

- **Base:**
  - R1: (a) at the reviewed commit.
  - R3: the corpus differential and the lead census.
  - R4: the sweep, also patched and under C1–C3.
  - R7: the route evidence tests.
  - R8: the heading probe.
- **Patched:**
  - R2: (a) patched, and `collect` on the mirror.
  - R5: the targeted modules.
  - R6: the revert controls on the six new tests.
  - R9: lint.
  - R10: the apply check.
  - R11: this report's staged gate.
- **Targeted modules** (R5), on the patched clone, one module per process and a fresh `TMPDIR` each. Every module exited 0:
  - the P1 targeted gate's 12: `test_delegated_pipeline_integrity` (37), `test_delegated_routing` (26), `test_inner_redispatch` (81), `test_integrator_brief_rows` (4), `test_launch_outcome_routes` (18), `test_lightweight_contract` (130), `test_source_field_census` (24), `test_wave_driver` (181), `test_wave_driver_2` (117), `test_wave_driver_routes` (19), `test_workflow_codex` (73), `test_workflow_codex_reports` (22);
  - 5 further consumers: `test_codex_wave` (75), `test_lifecycle_gate_dispatch` (125), `test_lifecycle_path_census` (8), `test_runtime_execution_contract` (317, 2 skipped), `test_tier_honouring` (89).
  - Lint (R9): `ruff format --check` and `ruff check` exit 0 on the three files, and `mypy` exits 0 (58 source files).
- **Evidence files:** `test.log` holds R0–R11. The probes live in `…/v160/probes/`: `repro_a.py`, `mirror_spec.py`, `corpus.py`, `lead_census.py`, `revert.py` and `sweep.txt`.

## What was not done

- **The whole suite was not run**, because the brief forbids the whole-tree runner. The P1 targeted gate's 12 modules and 5 further consumers ran (R5).
- **The route in (d) was not executed.** No Workflow, commit, `resume` render or `close-round` ran against the stuck run, because the brief keeps it read-only. Its steps rest on the code quoted and the existing tests named (R7). Two points were not probed on a fixture:
  - retain with the original fix transcript beside a resumed integrator;
  - whether the final close and `launch-verify` need wave 2's integration declarations repeated. Step 5 repeats them, as the `c30-cce-w2` close did with its seven integration paths.
- **The successor-run alternative was priced from code, not run.**
- **The executor's delivered bytes were not reviewed.** Their quality belongs to the independent verification of `IMPL-2`, `IMPL-3`, `IMPL-4` and `IMPL-6`.

## Open operator questions

1. **Waiver.** Does Mateusz waive the standing rule for one commit, the v160 fix through P1 between `c30-g423-w2`'s prepare and its close, so the executor's bytes are kept? Without it, the run stays unclosed, and the alternative re-runs wave 2 at the cost priced in (d).
2. **A noticed defect outside this lens (R8).** The generated pipeline does not strip a heading marker from a status line, while the Python reader does since `48e5b4e7`. So for `### IMPL-8: FAILED` the route does not start the fix stage, while `stage_due` reads the fix as due (R8). That is the disagreement `test_generated_route_and_stage_due_agree_on_decorated_executor_lines` guards against for every other decoration. Who owns it? It is a normalisation-parity defect, not this class, and its fix adds a case.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| refusing an unreadable status at a card's status position | stops a wave on a typo | an executor's own `FAILED` starts the fix stage (`dab1a2cc`), so a status that cannot be read must not default to OK | `test_completed_still_refuses_decorated_forms_that_are_ambiguous`, `test_completed_keeps_refusing_the_status_position_and_conflicts` |
| refusing two different statuses for one card, an undeclared card's status, a missing card, and duplicate, malformed or missing terminal states | each stops a wave | G-01 named each as a refusal to keep | the same tests, R5 |
| the hash binding of `.out` (`CODEX-OUT-SHA256`, `.done`) and the single-launch markers | no in-place correction of an executor's report | they are what make the delegated return evidence | R1: the stuck run's `.out` was read, never edited |
| the generated `executorRequiresFix` reading `FAILED` on any lead line | may start a fix stage the Python reader then refuses as a conflict | a later `FAILED` is the card's status or a genuine conflict, never a misread | R4: the sweep's controls leave it unchanged |
| `close-round`'s refusal of uncommitted delegated bytes, and of admission without a receipt | a stuck run stays unclosed | it is what keeps delegated bytes attributable | R7 |

## Additive recommendations found and dropped

- **A stricter return format for executors, such as a fenced status block or a ban on `IMPL-n:`-led readings.** The brief already prescribes one status line per card, and executors decorate it anyway. Reading the status position subtracts the dependence on decoration instead.
- **A `--force` or an operator override on `collect`.** It would weaken the binding the evidence rests on, and the fix makes it unnecessary.
- **A test for heading-marked statuses in the generated route.** That is open question 2.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `1081a0d7d326dbe9ef3cc676deedfd58c4f67958`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v160.md`
