# Implementation guide — an interrupted native Claude writer wave resumes under its own dispatch

**Toolkit version:** 16.13.7
**Source:** `docs/audits/operator-findings-20261222-2111-native-writer-resume.md`
**Generated:** 2026-12-22 21:45:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/native-writer-resume-impl-guide-20261222-2140-goal.md`
**First guide:** `docs/impl-guides/native-writer-resume-impl-guide-20261222-2140.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261222-2110.md`
**Acceptance sweep:** none

## Triage notes

`finding_guard.py open` at `d7cec18c0f3597c348a6ebceec2a2da0fb6d6168` lists `OP-01` to `OP-04` of the source and `CR-01` to `CR-04` of `docs/audits/pragmatic-review-report-v179.md` as `unplanned`, `no guide`. The `medium` filter selects all eight. The source says the review's four findings share this guide and does not mint them again, so they are `**Source:**` refs of the cards below. The planner re-ran all eight `Read how` cells at `d7cec18c`; each printed its recorded value. No row warrants a rejection, a `landed` claim or an operator decision. `docs/plumbrule/repo-conventions.md` does not exist.

| Finding | Disposition | Why standard |
|---|---|---|
| OP-01 | IMPL-1: the `resume` command, its script and its restart line | the change, the helpers and a deterministic test per claim are fixed here |
| OP-02 | IMPL-2: what `resume` refuses, with one working `Next:` per refusal | as OP-01 |
| `docs/audits/pragmatic-review-report-v179.md#CR-03`, `docs/audits/pragmatic-review-report-v179.md#CR-04` | IMPL-3: exactly one return per native writer, and no impossible route | subtractive; four texts and one branch |
| OP-03 | IMPL-4: two chain cells to `terminal` | tests only; the sequence already passes on a throwaway prototype |
| OP-04, `docs/audits/pragmatic-review-report-v179.md#CR-01`, `docs/audits/pragmatic-review-report-v179.md#CR-02` | IMPL-5: two paragraphs and one byte-neutral rule | documentation with the wording given |

### Source claims checked against the code

The planner ran the source's throwaway prototype (E-08) in a disposable clone, with the cells and edits this guide asks for. It is evidence, not a patch to copy. Six points differ from the source or complete it:

1. **The close accepts a resumed wave (source A-02, E-05).** Finished writer, cut writer, `resume`, second launch, then `close-round --final` over both Workflow directories, report, verification, outcome and `terminal` passed in both layouts, with one cost row throughout. No close step needed a change, so `tools/round_evidence.py` is in no Scope.
2. **`_admit_session_effort` is not enough for control 6.** It admits a session effort above the declared one. The resumed transcript then carries that effort and the final close fails at `honouring` with `mismatch=1`, after the writer has been paid. IMPL-2 therefore requires equality.
3. **A returned writer without a journal `result` row (source A-03) would loop.** `retain` finds nothing and names `resume`; `resume` calls the writer finished and names `close-round`. IMPL-2 refuses that writer and names the repair dispatch.
4. **`prepare` with the same run id is a dead route once HEAD has left the run's base** (`test_a_never_launched_run_is_not_renewed_after_a_later_commit`). IMPL-2 names the `abandons` replacement there.
5. **`retain_match` also serves delegated stages.** Their refusal must keep a delegated route (IMPL-3).
6. **A fourth census needs the command.** Besides the admission-parity, refusal-route and driver tests, `tests/test_lifecycle_path_census.py` refuses the new function until it is classified. No `CLASS_HISTORY_SEEDS` row is owed: no census module reads these four classes (`refusal_route_census` prints nothing at `d7cec18c`, because every impossible route is a well-formed tail), and `CLAUDE.md` forbids a new census that pins refusal prose. `docs/impl-guides/b21-claude-alias-envelope-impl-guide-20261221-2240.md` set this precedent and its verification accepted it.

### Prior cycles and scope

- Restart sentence of the worker protocol: `docs/audits/operator-findings-20260906-1952-round-12-package.md#OP-04`, card `docs/impl-guides/operator-findings-20260906-1952-round-12-package-impl-guide-20260906-2147.md#IMPL-4`, verified. Converged, counts zero.
- Codex continuation `start-native --continue`: `docs/audits/pragmatic-review-report-v24.md#CR-01`, card `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830.md#IMPL-5`, closed by its verification. Converged, counts zero.
- Never-launched run renewed under its own id, and resumed launchers in `retain`: `docs/audits/pragmatic-review-report-v65.md#CR-01` and `docs/audits/pragmatic-review-report-v66.md#CR-01`, cards `docs/impl-guides/pragmatic-review-report-v65-impl-guide-20261105-1015.md#IMPL-1` and `#IMPL-3`, closed. Converged, counts zero.
- Free relaunch after a refused prepare: `docs/audits/pragmatic-review-report-v78.md#CR-02` and `#CR-03`, cards `docs/impl-guides/pragmatic-review-report-v78-impl-guide-20261111-2010.md#IMPL-2` and `#IMPL-3`, closed. Converged, counts zero.
- The subject, a native Claude wave whose Workflow died after launch, has zero attempted cycles. Every earlier cycle changed `tools/` or `tests/`, so there is no paperwork run. No parked branch carries the subject.

### Shared controls

Work only in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/native-writer-resume` on `guardian/native-writer-resume-20261222`; writers work in the worktree their brief names. Run every toolkit command and gate as `tools/plumbrule-env <command>`. Guardian is off for this toolkit target. `G-464` approves the repair, the cost rule for a resume of the same dispatch and patch 16.13.8, and nothing else. The delivery session releases 16.13.8 after this cycle succeeds (`G-465` in `docs/audits/operator-decisions-20261222-2147-release-owner-16-13-8.md`), outside every card: no `version.txt`, `CHANGELOG.md` or `CLAUDE.md` edit, no `./install.sh`, `core.hooksPath` change, merge, tag, push or release. Do not write in `cpto_playbook` or `perfect-anything`, run their commands or read their secrets. Writers launch only through `tools/wave_driver.py prepare` and the Workflow tool as native Claude writers; nothing is delegated to Codex.

No `SKILL.md` changes and no mandatory-path file changes size, so no context figure moves. Orchestration code reads 4,393,636 B of its 4,420,000 B cap; the prototype needed about 6.3 KB. `docs/plumbrule/critical-paths.md` records no running application. The baseline below is historical. Integration records a fresh command, count, commit, exit status and `Failing records:` set.

**Exceptions whose lines move.** `class_sweep_errors` compares a verification's exceptions with the source's own `path:line` labels. IMPL-1 and IMPL-3 move `tools/inner_redispatch.py:1772` and may move `tools/wave_driver.py:711`. In `Value now`, name each exception by its source label in backticks and give the line it stands at now in plain text.

**Not covered, unchanged by this guide:** a transcript whose last line is torn. `retain` and `resume` both refuse it by file name, as today. None of the transcripts in the evidence has one.

### Hazards for the writers

1. **Two files stay byte-identical:** `references/worker-execution-protocol.md`, and `RECOVERY_CONTRACT` in `tools/context_packet.py`. Every live brief pins the protocol digest `eea202ff78884e60bf04d2368485c5973c1c4f3d312d0d80d43e7a40bc6a33f9` and tells its writer to block on a mismatch.
2. **No new state.** No ledger row, registry, receipt, state file or declaration field, and `resume` changes no existing run file.
3. **Order.** Work the cards IMPL-1 to IMPL-5. The rule-file edit of IMPL-5 step 3 comes last of all: while it is uncommitted, `report-author` refuses with `REPORT_CONTRACT_IDENTITY`, so every chain cell stops at its report step and `tests.test_implementation_authorship` fails. After that edit those checks are pending for `final-integration`.
4. **Fast tests, whole coverage.** Prefer one prepared fixture restored between subtests over one fixture per case, and `drive(...)` in-process over a subprocess. Reuse the named fixtures instead of adding a family. Run independent modules and readings side by side, never one after another. No control, layout or required cell may be dropped to save time.
5. **No prose pins.** Compare refusal codes, routes and behaviour. Add no census that pins refusal wording, and no `CLASS_HISTORY_SEEDS` row: no census module reads these four classes.
6. **Every refusal in `tools/wave_driver.py` and `tools/inner_redispatch.py` ends with `next_step(…)`.** `tests/test_refusal_route_census.py` reads both files as complete.

## Cards

### IMPL-1: `wave_driver.py resume` relaunches only the writers that never returned

**Source:** `docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-01`
**Severity/Priority:** high
**Workstream:** A — interrupted native wave
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `d7cec18c` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_wave_driver 220.1 s, tests.test_wave_driver_2 463.4 s, tests.test_wave_driver_routes 29.4 s, tests.test_inner_redispatch 53.7 s, tests.test_claude_models 0.8 s, tests.test_admission_parity_census 3.6 s, tests.test_lifecycle_path_census 2.9 s, tests.test_refusal_route_census 11.1 s, tests.test_consumer_chain_e2e 353.0 s, tests.test_direct_runner_e2e 86.1 s, tests.test_runtime_execution_contract 10.1 s, tests.test_skill_behaviour 16.7 s

#### Context

The path is entry → call site → write → read. The entry is `wave_driver.py resume <run-id>`. It reads the run's `launch-input.json`, `calls.json` and Workflow transcripts, and writes one script. The coordinator launches that script with the Workflow tool, and `retain_workflow_records` reads both launches at `close-round`. Today the entry does not exist. The run's own `launch.workflow.js` starts every writer again and throws `CLAUDE_MODEL_EVIDENCE_STALE` for an honest `launchedAt` once its evidence expires.

Everything but the entry is there. `render_launch_script` renders any list of agent rows. `_launched_with` admits a generated prompt followed by further lines. `retain` accepts several `--workflow-dir` values. `inner_redispatch._workflow_launch` finds a run's transcripts under `CLAUDE_CONFIG_DIR`, but returns only the first.

#### Reading at guide time

The reading runs `resume` in `tools/wave_driver.py` through the `NativeRecordRetentionTests` fixture of `tests/test_wave_driver.py`. It needs Node.

`docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-01` — Read how: `python3 -c "import json,os,subprocess,sys;sys.path.insert(0,'.');from pathlib import Path;from tests import test_wave_driver as t;N=chr(10);W=lambda p,s:p.write_text(s);from tests.claude_model_fixture import write_cache;c=t.NativeRecordRetentionTests(methodName='run');c.setUp();q=[x['arguments'] for x in c.calls];w=c.directory/'cfg/projects/p/s/subagents/workflows/wf_1';w.mkdir(parents=True);[c.transcript(i,x['prompt'],workflow_dir=w) for i,x in zip('ab',q)];b,j,T=w/'agent-b.jsonl',w/'journal.jsonl',Path(q[1]['cwd']);full=b.read_text();W(b,full.splitlines()[0]+N+json.dumps({'type':'assistant','timestamp':'2026-12-22T18:43:13Z','model':q[1]['model'],'effort':q[1]['effort'],'message':{'model':q[1]['model'],'stop_reason':'tool_use','content':[{'type':'tool_use','id':'x','name':'Bash','input':{}}]}})+N);W(j,c.result_event('a')+N);W(T/'src/b.py','edited');os.utime(b,(1,1));s=lambda:{str(p):p.read_bytes() for p in c.run_dir.rglob('*') if p.is_file()};f=s();h=t.git(c.root,'rev-parse','HEAD');write_cache(c.claude_catalogue);r=subprocess.run([sys.executable,'tools/wave_driver.py','resume','run-1','--root',str(c.root),'--records-root',str(c.records_root),'--claude-catalogue',str(c.claude_catalogue)],capture_output=True,env={**os.environ,'CLAUDE_CONFIG_DIR':str(c.directory/'cfg')});g=s();n=sorted(set(g)-set(f));J='const args={launchedAt:Date.now()},k=[],phase=()=>{},parallel=f=>Promise.all(f.map(x=>x())),agent=(p,o)=>{k.push([p,o])};await (async()=>{'+g[n[0]].decode().replace('export const','const')+'})();console.log(JSON.stringify(k))' if n else 'console.log(0)';k=json.loads(subprocess.run(['node','--input-type=module'],input=J,capture_output=True,text=True,check=True).stdout) or [];K=('cwd','model','effort');print({'exit':r.returncode,'new files':len(n),'relaunched':[c.calls[i]['agent'] for p,o in k for i in (0,1) if t.subject._launched_with(t.harness_task(p),q[i]['prompt'])],'restart line':[p!=q[1]['prompt'] for p,o in k],'same worktree and pair':[[o[x] for x in K]==[q[1][x] for x in K] for p,o in k],'run files changed':sum(g.get(x)!=f[x] for x in f),'commits':int(t.git(c.root,'rev-list','--count',h+'..HEAD'))});c.doCleanups()"` — from the toolkit root

Value at emission: `{'exit': 2, 'new files': 0, 'relaunched': [], 'restart line': [], 'same worktree and pair': [], 'run files changed': 0, 'commits': 0}` at `df1c70e5` (source), re-measured as the same value at `d7cec18c`; target: `{'exit': 0, 'new files': 1, 'relaunched': ['Agent 2'], 'restart line': [True], 'same worktree and pair': [True], 'run files changed': 0, 'commits': 0}`

#### What to do

1. In `tools/inner_redispatch.py`, turn `_workflow_launch` into a generator named `_workflow_launches` that yields every matching transcript. `_refused_prepare_evidence` and `_launch_evidence` take the first through `next(…, None)` and behave as before.
2. In `tools/wave_driver.py`, add the `resume` subcommand with `run_id`, `--root`, `--records-root` and `--claude-catalogue`, and a dispatch branch in `main` that prints the result as JSON and passes `_session_effort_override(environ)`.
3. Add one function, `resume_run`, that does the work. For each entry of `calls.json` it lists that writer's transcripts with `_workflow_launches([prompt], since)`, where `since` is the declaration's `declared_at`. A writer has **returned** when the `journal.jsonl` beside one of its transcripts holds a `result` row for it (`_workflow_result_ids`), whatever its card statuses. Every other writer of a launched run is **unfinished**, including one whose agent never started.
4. Render only the unfinished writers with `render_launch_script`. Each row is the launch input's agent row with two changes: `model_evidence` is captured now by `claude_models.capture`, after `claude_models.require_launch_margin`, and `prompt` is the generated prompt, a newline and one constant line, `RESUME_LINE`. Write it with an exclusive create to the first free `resume-<n>.workflow.js` in the run directory, so a second interruption gets its own file.
5. `RESUME_LINE` is one line that says: this is a restart of this brief's own agent, written by `wave_driver.py resume`; HEAD must still equal the brief's base; the CLEAN condition does not apply to the writer's own uncommitted edits; read them with `git status --short` and `git diff`, continue from them, and record the restart in the report.
6. The JSON names `launch_script`, the `relaunched` and `returned` agents, `workflow_dirs` (every directory that holds a transcript of the run, which `close-round` must name beside the new one) and `model_evidence_stale_at` from `claude_models.validity`.
7. Update the pins: `tests/test_inner_redispatch.py` reads `[]` from `list(budget._workflow_launches((), 0))`. `ADMISSION_POINTS` in `tests/test_admission_parity_census.py` gains `("tools/wave_driver.py", "resume")` as `inherits`, a prepared wave's unfinished writers. `NOT_LIFECYCLE` in `tests/test_lifecycle_path_census.py` gains `tools/wave_driver.py:resume_run`, which reads the run's launch input and the execution ledger. No new function name may contain `attempt`, `dispatch`, `reservation`, `reserved` or `successor`; `tests/test_attempt_identity_census.py` classifies those.
8. Put the tests in a new class `ResumeRunTests` in `tests/test_wave_driver_routes.py`. Build its fixture with that module's `self.fixture(wave_driver_tests.NativeRecordRetentionTests)`. Never subclass that class, which would run its tests again.

Reuse: `render_launch_script`, `_jsonl_rows`, `_workflow_result_ids`, `_session_effort_override`, `_records_root`, `tier.read_declaration`, `claude_models.capture`, `require_launch_margin` and `validity`; `launch_entries` in `tests/test_wave_driver.py` for reading a rendered script. A `search` for another native relaunch route finds none.

#### Scope

- Files: `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tests/test_wave_driver_routes.py`, `tests/test_inner_redispatch.py`, `tests/test_admission_parity_census.py`, `tests/test_lifecycle_path_census.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-01 reading above prints its target.
- [ ] judgment: After a second interruption, `resume` run again exits 0, writes `resume-2.workflow.js` and leaves `resume-1.workflow.js` byte-identical. A writer of a launched run with no transcript at all is relaunched.
- [ ] judgment: `_workflow_launches` yields both transcripts of one prompt, and the `abandons` tests of `tests/test_inner_redispatch.py` pass with no change but the one named in step 7.
- [ ] judgment: (coordinator, after integration; the writer reports it as pending for `final-integration`) The real relaunch described under `## Coordinator step after integration` passed, and the implementation report records it with its transcript path. If the writer stopped, this card is `partial`, the repair strengthens `RESUME_LINE`, and the worker protocol stays untouched.
- [ ] judgment: `resume` commits nothing, stages nothing and rewrites no file that existed before it ran.
- [ ] judgment: In one side-by-side pass, `tests.test_wave_driver_routes`, `tests.test_inner_redispatch`, `tests.test_admission_parity_census`, `tests.test_lifecycle_path_census`, `tests.test_attempt_identity_census` and `tests.test_refusal_route_census` pass.

#### Edge cases

- A run whose first writer returned `FAILED` and whose second was cut relaunches only the second.
- Two transcripts of one unfinished writer produce one `agent()` call, not two.
- `workflow_dirs` names a directory once, however many of the run's transcripts it holds.
- A script rendered by `resume` still throws for a `launchedAt` at or after its own evidence expiry.

#### Test scenarios

- **Unit:** For a run with writer 1 returned and writer 2 cut, the script's entries name only writer 2, with its declared model, effort and worktree. Its prompt splits into the generated prompt and `RESUME_LINE`.
- **Integration:** `retain_workflow_records` over the first directory and a second one holding writer 2's completed transcript retains both writers. Over the first directory alone it refuses.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-5

### IMPL-2: `resume` refuses every run that may not continue, and says what may

**Source:** `docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-02`
**Severity/Priority:** high
**Workstream:** A — interrupted native wave
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `d7cec18c` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_wave_driver 220.1 s, tests.test_wave_driver_2 463.4 s, tests.test_wave_driver_routes 29.4 s, tests.test_inner_redispatch 53.7 s, tests.test_claude_models 0.8 s, tests.test_admission_parity_census 3.6 s, tests.test_lifecycle_path_census 2.9 s, tests.test_refusal_route_census 11.1 s, tests.test_consumer_chain_e2e 353.0 s, tests.test_direct_runner_e2e 86.1 s, tests.test_runtime_execution_contract 10.1 s, tests.test_skill_behaviour 16.7 s

#### Context

`resume` continues a dispatch that is already spent, so it must give nothing to a run that failed, finished, changed or lost its place in the ledger. IMPL-1 decides who is unfinished; this card decides whether the run may go on. The checks run in `resume_run` before evidence is captured and before anything is written. One refused writer refuses the command, because `close-round` needs every writer's return.

#### Reading at guide time

The reading runs `resume` in `tools/wave_driver.py` over 14 shapes of the same fixture.

`docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-02` — Read how: `python3 -c "import json,os,subprocess,sys;sys.path.insert(0,'.');from pathlib import Path;from tests import test_wave_driver as t;N=chr(10);W=lambda p,s:p.write_text(s);import shutil;C=lambda f:(lambda p,d:(f(d),W(p,json.dumps(d))))(Path(c.launch['calls']),json.loads(Path(c.launch['calls']).read_text()));E={};R=lambda s:(W(b,s),W(j,c.result_event('a')+N+c.result_event('b')+N));M={'interrupted':lambda:0,'just written':lambda:os.utime(b),'never launched':lambda:shutil.rmtree(w),'completed':lambda:R(full),'card FAILED':lambda:R(full.replace('IMPL-2: OK','IMPL-2: FAILED')),'later repair':lambda:(W(c.directory/'r.json',json.dumps({**c.budget,'kind':'repair','cycle':1,'dispatch':'r1'})),t.drive('prepare',t.GUIDE_PATH,'1',c.base,'--root',str(c.root),'--records-root',str(c.records_root),'--run-id','run-2','--execution-budget',str(c.directory/'r.json'),'--cards','IMPL-2')),'other dispatch':lambda:C(lambda d:[x['execution_budget'].update(dispatch='other') for x in d]),'brief':lambda:[W(p,p.read_text()+'x') for p in (c.run_dir/'briefs').glob('agent2*')],'model':lambda:(W(b,b.read_text().replace(q[1]['model'],'claude-opus-5-6')),os.utime(b,(1,1))),'effort':lambda:C(lambda d:d[1]['arguments'].update(effort='low')),'session effort':lambda:E.update(CLAUDE_CODE_EFFORT_LEVEL='low'),'HEAD':lambda:t.git(T,'-c','user.name=x','-c','user.email=x@x','commit','-qam','x'),'outside file':lambda:W(T/'src/c.py','edited'),'outside staged':lambda:(W(T/'new.py','x'),t.git(T,'add','new.py'))};[((c:=t.NativeRecordRetentionTests(methodName='run')),c.setUp(),(q:=[x['arguments'] for x in c.calls]),(w:=c.directory/'cfg/projects/p/s/subagents/workflows/wf_1'),w.mkdir(parents=True),[c.transcript(i,x['prompt'],workflow_dir=w) for i,x in zip('ab',q)],(b:=w/'agent-b.jsonl'),(j:=w/'journal.jsonl'),(T:=Path(q[1]['cwd'])),(full:=b.read_text()),W(b,full.splitlines()[0]+N+json.dumps({'type':'assistant','timestamp':'2026-12-22T18:43:13Z','model':q[1]['model'],'effort':q[1]['effort'],'message':{'model':q[1]['model'],'stop_reason':'tool_use','content':[{'type':'tool_use','id':'x','name':'Bash','input':{}}]}})+N),W(j,c.result_event('a')+N),W(T/'src/b.py','edited'),E.clear(),os.utime(b,(1,1)),m(),(f:={*c.run_dir.glob('*')}),(r:=subprocess.run([sys.executable,'tools/wave_driver.py','resume','run-1','--root',str(c.root),'--records-root',str(c.records_root),'--claude-catalogue',str(c.claude_catalogue)],capture_output=True,env={**os.environ,'CLAUDE_CONFIG_DIR':str(c.directory/'cfg'),**E})),print(k,r.returncode,len({*c.run_dir.glob('*')}-f),end='; '),c.doCleanups()) for k,m in M.items()]"` — from the toolkit root

Value at emission: every shape reads `2 0` at `df1c70e5` (source), because the command does not exist; re-measured as the same line at `d7cec18c`; target: `interrupted 0 1; just written 0 1; never launched 2 0; completed 2 0; card FAILED 2 0; later repair 2 0; other dispatch 2 0; brief 2 0; model 2 0; effort 2 0; session effort 2 0; HEAD 2 0; outside file 2 0; outside staged 2 0;`

#### What to do

1. Give `resume_run` these checks, each raising `WaveDriverError` with the prefix `WAVE_DRIVER_RESUME: ` and exactly one `next_step(…)` tail. **Repair** below means `prepare <guide> <wave> <base> --execution-budget <request with kind repair>`.

| Refused when | Read with | `Next:` |
|---|---|---|
| a call is delegated, native Codex or Antigravity | `workflow_executor`, `transport` and `runtime` of the call | delegated: `workflow_codex.py run-wave --run-dir <run>`; the others: repair |
| no transcript carries any of the run's prompts | IMPL-1's lists; the text names the config directory searched | HEAD at the run's base: `prepare` with the same `--run-id`, the run's own execution request and the launch input's `--cards` and `--verification`; HEAD elsewhere: a planned dispatch gets `prepare` with a new dispatch whose `abandons` names this one, any other gets repair |
| every writer returned | IMPL-1's lists | `close-round <wave> <run-id>` with one `--workflow-dir` per directory found |
| a writer's transcript ends in a workstream report but its journal has no `result` row | `_workflow_transcript_complete`, then `workflow_codex._executor_report_lines(…, require_complete=False)` returning a status | repair |
| the run's base did not reserve the calls' dispatch | `inner_redispatch.calls_budget`, `inner_redispatch._reservation_row` | repair |
| the ledger at HEAD holds a later planned or repair row for this wave and any writer of this run | `inner_redispatch._rows`, then `inner_redispatch._repeated_batch` over the rows after the run's own event | `close-round <wave> <the run id that reserved that dispatch>` |
| the brief changed, or the protocol file it names did | the prompt equals `brief_instruction(brief, <digest of its bytes>)`, and the brief starts with `context_packet.full_worker_prefix(<the path on its own "Resolved toolkit:" line>)` | repair |
| the pair changed | the call's model and effort equal the declared ones; `tier._honours` holds for each interrupted transcript that `tier.read_record` finds a model in, where an effort equal to the launch input's recorded `session_effort_override` also counts | repair |
| the resuming session's effort override equals neither the writer's declared effort nor that recorded override | the value `main` passes | `env -u CLAUDE_CODE_EFFORT_LEVEL … resume <run-id>` |
| the worktree is missing, not a registered checkout, or its HEAD is not the run's base | `_worktree_entries`, then `rev-parse HEAD` | repair |
| a changed path is outside the writer's files | `git_changed_paths(worktree, base)` and `round_evidence.outside_ownership` over `round_evidence.with_test_shards(<the agent row's files>)` | repair |
| the evidence is missing or expiring, or no longer admits the pair | `claude_models.capture`, `require_launch_margin`, `require_pair` | the first two: `claude_models.py refresh`; the pair: repair |

2. A refusal raised by a reused helper is re-raised through `untail(error, <the route above>)`, so the message carries one tail and names this command's route. Unreadable launch files refuse the same way and never end in a traceback.
3. A standalone run, whose calls carry no `execution_budget` and whose guide `inner_redispatch.requires_budget` does not bind, has no reserved dispatch. The two ledger checks do not apply to it; every other check does.
4. An unfinished writer whose newest transcript is less than 900 seconds old is **not** refused. The result then carries one `advisory_warning` built by `refusal_route.advisory_warning`, naming each such writer and its age and saying to stop the original Workflow first. The 900 seconds are the 600-second tool limit plus a margin; the constant's comment says so.
5. Read ownership from the launch input, never from the guide at the base. A repair prepared with `--measurement-repairs` owns more files than the committed guide lists.
6. Extend `ResumeRunTests`. Use one prepared fixture for the refusals and restore the changed bytes after each subtest.

Reuse: the helpers in the table; `git_changed_paths` from `tools/worker_terminal_record.py`; `untail` and `next_step`; `_driver` and `_tool`.

#### Scope

- Files: `tools/wave_driver.py`, `tests/test_wave_driver_routes.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-02 reading above prints its target.
- [ ] judgment: After every refusal the run directory's file set and bytes, the ledger's bytes, HEAD and the index are unchanged.
- [ ] judgment: Tests cover what the reading does not print: a `FAILED` writer beside an interrupted one (exit 0, only the interrupted one relaunched); a changed protocol file named by the brief; a delegated, a native Codex and an Antigravity call; a report without a `result` row; a missing worktree; a session effort above the declared one; an override equal to the launch input's recorded one (admitted); a standalone run (admitted); the advisory with the writer's name.
- [ ] judgment: Each refusal ends with exactly one `Next:`, equal to the table's route for that case. Two routes are executed, not only read: `prepare` with the same run id after `never launched` at the base exits 0, and after `completed` the named directories are the ones `retain_workflow_records` accepts.
- [ ] judgment: `resume` run from a different checkout than the one that rendered the brief still admits an unchanged brief.
- [ ] judgment: In one side-by-side pass, `tests.test_wave_driver_routes`, `tests.test_refusal_route_census`, `tests.test_attempt_identity_census` and `tests.test_lifecycle_path_census` pass.

#### Edge cases

- A transcript cut before its first assistant row states no pair and refuses nothing.
- A run launched with a recorded override of `max` over a declared `high` resumes both without an override and with `max`.
- A later row for the same wave that names none of the run's writers refuses nothing.
- A transcript launched by the plain Agent tool has no `journal.jsonl` beside it: `resume` refuses with the repair route instead of a traceback.

#### Test scenarios

- **Unit:** Each table row, changed one at a time on one fixture, exits 2 with its own route and adds no file.
- **Integration:** A real `prepare` of a repair for the cut writer reserves a later row; `resume` of the first run then names the run that holds it.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-4, IMPL-5

### IMPL-3: one return per native writer, and refusals that name a route that works

**Source:** `docs/audits/pragmatic-review-report-v179.md#CR-03`, `docs/audits/pragmatic-review-report-v179.md#CR-04`
**Severity/Priority:** medium
**Workstream:** A — interrupted native wave
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `d7cec18c` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_wave_driver 220.1 s, tests.test_wave_driver_2 463.4 s, tests.test_wave_driver_routes 29.4 s, tests.test_inner_redispatch 53.7 s, tests.test_claude_models 0.8 s, tests.test_admission_parity_census 3.6 s, tests.test_lifecycle_path_census 2.9 s, tests.test_refusal_route_census 11.1 s, tests.test_consumer_chain_e2e 353.0 s, tests.test_direct_runner_e2e 86.1 s, tests.test_runtime_execution_contract 10.1 s, tests.test_skill_behaviour 16.7 s

#### Context

Two defects sit on the same path, `close-round` → `retain_workflow_records`.

**CR-04.** A native writer goes through `retain_role`, the attempt ladder built for delegated stages. A writer that returned `FAILED` and was started again by hand retains `OK` as its record, exit 0, and nothing shows the first return. An interrupted writer has one completed transcript in all launches together, so the exactly-one rule of `retain_match` admits it.

**CR-03.** The refusals an interrupted wave meets send it in a circle. `prepare` names `close-round`; `retain` names a directory that cannot exist; the script's evidence throw and `admit` name `prepare`, which refuses. IMPL-1 gives them a route that ends.

#### Reading at guide time

Both sweeps read `tools/wave_driver.py`; the first also reads the other tools.

`docs/audits/pragmatic-review-report-v179.md#CR-03` — Read how: `git grep -nF -e "'s one completed transcript>" -e 'prepare again before launch' -e 'prepare before launch' -e '<request with a new dispatch>' -e 'after the writer returned its workstream report>' -- 'tools/*.py'` — from the toolkit root. proxy: five literal route texts; negative control: a planted `tools/zz_probe.py` line `# prepare, then launch` → not printed

Value at emission: 5 instances: `tools/inner_redispatch.py:1773`, `tools/wave_driver.py:1838`, `tools/wave_driver.py:3456`, `tools/wave_driver.py:3764`, `tools/workflow_codex.py:1246`; re-measured as the same 5 at `d7cec18c`; target: 1 exceptions: `tools/workflow_codex.py:1246` (a delegated run already has `run-wave` and `resume`, which render fresh evidence)

`docs/audits/pragmatic-review-report-v179.md#CR-04` — Read how: `git grep -nE -e '^            chosen = retain_role' -- tools/wave_driver.py` — from the toolkit root. proxy: the native branch's assignment at its indentation; negative control: the delegated `if retain_role(` calls in the same file → not printed

Value at emission: 1 instances: `tools/wave_driver.py:3936`; re-measured as the same instance at `d7cec18c`; target: 0

#### What to do

1. In the native branch of `retain_workflow_records`, replace the `retain_role` call. Take the completed transcripts of the prompt from `attempts_at`. With none and a kept record from `existing_record`, reuse the kept record; otherwise `retain_match` decides. Then `add_selected` and `_require_writer_report` as today. The planner's trial of this change passes all of `NativeRecordRetentionTests` unmodified. The delegated branches and `retain_role` stay as they are.
2. In `retain_match`, choose the route by what was found and for whom. A native writer with none names `resume <run-id>`. A native writer with two or more names the repair dispatch, because dropping one directory would hide a return. A delegated stage with none names `workflow_codex.py resume --spec <the workstream's launch spec>`. A delegated stage with two or more uses the "none" form, as its neighbour `has conflicting transcripts` does. The message before the tail stays word for word.
3. In `_require_writer_report`, name the repair dispatch: that writer ended its turn, so no later return exists. Drop the `run_name` parameter if nothing else reads it. The row for this refusal in `tests/refusal_routes_wave_driver.py` then describes the new route.
4. In `render_launch_script`, the evidence throw reads `CLAUDE_MODEL_EVIDENCE_STALE: run wave_driver.py resume <run-id>, or prepare it again under the same run id if it never launched`. The placeholder is literal text; the renderer gets no run id.
5. In `admit` of `tools/inner_redispatch.py`, the refusal of a reserved dispatch names `close-round <wave> <the run id that reserved it> --workflow-dir <its Workflow directory>`, as `_unspent_reservation` already does, through a named constant beside `REPLAN_COMMAND`.
6. Update the pins: `one_transcript_route` and its two users, `test_retain_refuses_a_native_reply_that_is_no_workstream_report` and `test_a_never_launched_run_is_not_renewed_after_a_later_commit` in `tests/test_wave_driver.py`; the `WAVE_DRIVER_WRITER_REPORT` route in `tests/test_wave_driver_2.py`; the stale-evidence text in `tests/test_claude_models.py`. Only the routes change.
7. Add tests to `NativeRecordRetentionTests`: two completed returns, the first `FAILED`, refuse with `found 2` and write nothing, in one Workflow directory and in two; a cut transcript beside a completed one is retained; a kept record is reused when no transcript is given; a second completed return named alone against a kept record is refused and leaves the record unchanged.
8. Re-run both sweeps before returning and record them in `## Class sweeps`. Declare no `CLASS_HISTORY_SEEDS` row: no census module reads this class.

Reuse: `attempts_at`, `existing_record`, `retain_match`, `add_selected`; `_driver`, `_tool`; the transcript helpers of `NativeRecordRetentionTests`.

#### Scope

- Files: `tools/wave_driver.py`, `tools/inner_redispatch.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_claude_models.py`, `tests/refusal_routes_wave_driver.py`
- New files: none
- Pinned text: `CLAUDE_MODEL_EVIDENCE_STALE: prepare again before launch`, `after the writer returned its workstream report>`, `<request with a new dispatch>`, `'s one completed transcript>`
- Class instance kept unchanged: `tools/workflow_codex.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `git grep -nF -e "'s one completed transcript>" -e 'prepare again before launch' -e 'prepare before launch' -e '<request with a new dispatch>' -e 'after the writer returned its workstream report>' -- 'tools/*.py'`
- [ ] reading: `git grep -nE -e '^            chosen = retain_role' -- tools/wave_driver.py`
- [ ] judgment: The CR-03 sweep prints 1 line, `tools/workflow_codex.py:1246`: target: 1. The CR-04 sweep prints 0 lines: target: 0.
- [ ] judgment: A native writer with two completed returns is refused in one Workflow directory and in two, and no record is written. The delegated tests of `tests/test_wave_driver.py`, `tests/test_wave_driver_routes.py` and `tests/test_direct_runner_e2e.py` pass without an edit.
- [ ] judgment: Followed from `close-round` over a cut launch, the named routes reach `resume` and end there with exit 0. No route in that sequence names a command that refuses.
- [ ] judgment: Every changed refusal keeps its code and its text before the tail.
- [ ] judgment: The implementation report carries one `## Class sweeps` row per finding with the sweep verbatim.
- [ ] judgment: In one side-by-side pass, `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_wave_driver_routes`, `tests.test_claude_models`, `tests.test_inner_redispatch`, `tests.test_direct_runner_e2e`, `tests.test_agy_routes`, `tests.test_round_close` and `tests.test_refusal_route_census` pass.

#### Edge cases

- A writer whose only completed return says `FAILED` is still retained: a failed card is a result, not a missing one.
- A kept record whose bytes equal the one completed transcript is idempotent: a second `retain` writes nothing.
- An expired original script and an expired resume script throw the same text.

#### Test scenarios

- **Unit:** With writer 2 returned twice, `retain_workflow_records` raises `found 2` and both record paths stay absent. Restoring the `retain_role` call makes this test fail, because `OK` is retained.
- **Integration:** `close-round` over a cut launch fails at `retain`, and its `Next:` is `resume` for that run.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-4, IMPL-5

### IMPL-4: an interrupted native wave runs through `resume` to `terminal` in both layouts

**Source:** `docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-03`
**Severity/Priority:** medium
**Workstream:** A — interrupted native wave
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `d7cec18c` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_wave_driver 220.1 s, tests.test_wave_driver_2 463.4 s, tests.test_wave_driver_routes 29.4 s, tests.test_inner_redispatch 53.7 s, tests.test_claude_models 0.8 s, tests.test_admission_parity_census 3.6 s, tests.test_lifecycle_path_census 2.9 s, tests.test_refusal_route_census 11.1 s, tests.test_consumer_chain_e2e 353.0 s, tests.test_direct_runner_e2e 86.1 s, tests.test_runtime_execution_contract 10.1 s, tests.test_skill_behaviour 16.7 s

#### Context

The operator's result includes "`close-round` accepts the evidence, and no repair cycle is spent". `toolkit-repair` step 6 owes a matrix cell for an added command. The planner ran the sequence below on the prototype in both layouts; it reached `terminal` with one cost row, so no product change is expected. The with-run cell drives a delegated sibling, a recovery act and an integration repair as well. This cell needs none of that: a package of two native cards in one wave is enough and cheaper.

#### Reading at guide time

The reading runs the cells that `CHAIN_MATRIX` in `tests/test_consumer_chain_e2e.py` declares for this finding. They live in `tests/test_interrupted_writer_chain_e2e.py`.

`docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-03` — Read how: `python3 -c "import os,sys,tempfile,unittest;sys.path.insert(0,'.');from pathlib import Path;from tests import test_consumer_chain_e2e as m,test_delivery_flow_e2e as b;L=Path(tempfile.mkdtemp())/'log';os.environ[b.STEP_LOG]=str(L);k=[c for c in m.CHAIN_MATRIX if m.identity('docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-03') in c.provenance];r=unittest.TextTestRunner(stream=open(os.devnull,'w')).run(unittest.defaultTestLoader.loadTestsFromNames([c.module+'.'+c.test for c in k]));A=[(x['path'],x['argv'][2],x['exit'],sum(a=='--workflow-dir' for a in x['argv'])) for x in b._step_records(L) if Path(x['argv'][1]).name=='wave_driver.py' and x['argv'][2] in {'prepare','resume','close-round'}];print({'cells':[[c.layout,c.steps[-1]] for c in k],'passed':r.testsRun-len(r.failures)-len(r.errors)-len(r.skipped),'waves':{p:[[*a[1:]] for a in A if a[0]==p] for p in {a[0] for a in A}}})"` — from the toolkit root

Value at emission: `{'cells': [], 'passed': 0, 'waves': {}}` at `df1c70e5` (source), re-measured as the same value at `d7cec18c`; target: `cells` is `[['legacy', 'terminal'], ['new', 'terminal']]`, `passed` is 2, and in each `waves` list a `resume` with exit 0 is followed by a `close-round` with exit 0 and at least 2 Workflow directories, with no `prepare` after the `resume`

#### What to do

1. Create `tests/test_interrupted_writer_chain_e2e.py` with one shared cell class over `base.DeliveryFlowFixture` and two test classes, legacy and new layout. `package_cards` is IMPL-1 on `src/a.py` and IMPL-2 on `src/b.py`, both in wave 1.
2. Each cell: `prepare`. Leave writer 1's edit uncommitted with a completed transcript, and writer 2's half-finished edit uncommitted with a transcript cut at a `tool_use` stop, both in one Workflow directory under a fixture `CLAUDE_CONFIG_DIR` (`projects/p/s/subagents/workflows/wf_1`).
3. **Refused variant.** `close-round --final` over that directory alone fails at `retain`, and its `Next:` names `resume` for this run.
4. Run `resume` through the fixture's `step`, so it is logged. Read writer 2's prompt out of the script it wrote. Finish the edit, and write the second transcript with exactly that prompt, restart line included, into a second Workflow directory.
5. `close-round --final` names both directories. Then follow `first_chain_round`'s own order: report, `launch-verify`, verification report, `observe`, `resume`, `launch-outcome`, `finish_closing_outcome`. Assert `chain.THROUGH_TERMINAL` and `cycle_complete`.
6. Assert that `inner_redispatch._rows` of the ledger is the same single row before the refused close, after `resume` and after the final close.
7. In `tests/test_consumer_chain_e2e.py`, add the two `ChainCell` rows with the shape `interrupted-writer`, `THROUGH_TERMINAL` and `identity(…#OP-03)` as provenance, and the shape in the expected set of `test_matrix_has_every_layout_shape_pair_and_ends_at_terminal`.
8. If a cell meets a refusal in the close path, repair the path in `tools/wave_driver.py`. Never weaken a close, collection or honouring check, and report a cause in any other file instead of editing it.

Run these cells before IMPL-5's last step. Once that step is in the tree and uncommitted, `report-author` refuses with `REPORT_CONTRACT_IDENTITY` and every chain cell stops at its report step.

Reuse: `prepare`, `step`, `close_round(retain=True, extra=…)`, `stub_implementation_report`, `launch_verify`, `_verification_report`, `observe_verify`, `commit_observation`, `resume`, `launch_outcome` and `finish_closing_outcome` of `DeliveryFlowFixture`; `_workflow_transcript` for the completed transcripts. No existing module holds a chain with a cut native writer (`git grep -l tool_use -- 'tests/*chain*'` finds only the handback shape), so the cell gets its own file.

#### Scope

- Files: `tests/test_consumer_chain_e2e.py`, `tools/wave_driver.py`
- New files: `tests/test_interrupted_writer_chain_e2e.py`
- Omitted on purpose: the collection module the finding's Area names, because the planner's run of both cells met no refusal there
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-03 reading above prints its target.
- [ ] judgment: Both cells log `resume` and pass the fixture's own step self-check, and each ends at `terminal` with `cycle_complete` true.
- [ ] judgment: The ledger holds the wave's one cost row before the refused close and after the final close, and no `prepare` follows the first.
- [ ] judgment: The refused variant stays in each cell: `close-round` over the cut launch alone fails at `retain`.
- [ ] judgment: The second transcript's prompt is read from the rendered script, never rebuilt by the test. Removing the restart line from the script makes the cell fail.
- [ ] judgment: `ChainCensusTests` passes with the new shape.

#### Edge cases

- Both writers leave their work uncommitted, so `close-round` commits it; a cell that commits in the worktree would trip IMPL-2's HEAD check instead of testing the close.
- The final close names the original directory first and the new one second; the retained record of writer 1 comes from the first and of writer 2 from the second.

#### Test scenarios

- **Unit:** `chain_matrix_defects(CHAIN_MATRIX)` returns `[]` with the two new rows.
- **Integration:** Each cell as above. With the second Workflow directory left out, the final close fails at `retain`.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2, IMPL-3
- Blocks: IMPL-5

### IMPL-5: the references describe the resume, its cost and the first-start rule

**Source:** `docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-04`, `docs/audits/pragmatic-review-report-v179.md#CR-01`, `docs/audits/pragmatic-review-report-v179.md#CR-02`
**Severity/Priority:** critical
**Workstream:** A — interrupted native wave
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `d7cec18c` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_wave_driver 220.1 s, tests.test_wave_driver_2 463.4 s, tests.test_wave_driver_routes 29.4 s, tests.test_inner_redispatch 53.7 s, tests.test_claude_models 0.8 s, tests.test_admission_parity_census 3.6 s, tests.test_lifecycle_path_census 2.9 s, tests.test_refusal_route_census 11.1 s, tests.test_consumer_chain_e2e 353.0 s, tests.test_direct_runner_e2e 86.1 s, tests.test_runtime_execution_contract 10.1 s, tests.test_skill_behaviour 16.7 s

#### Context

`references/implementation-report-authorship.md` gives an interrupted delegated run a recovery and a native one none. `references/execution-cost-controls.md` forbids any relaunch of a started batch, which now contradicts `resume`. `references/runtime-execution.md` rule 3 demands a CLEAN worktree without saying that this is a first-start condition, while the worker protocol tells a restarted agent to continue from its uncommitted edits. Neither of the first two files is on a mandatory path. The third is, so its size must not move.

#### Reading at guide time

`docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-04` — Read how: `python3 -c "import sys;from pathlib import Path;n=lambda f,s:sum(s in ' '.join(p.split()) for p in Path('references/'+f).read_text().split(chr(10)*2));print({f:n(f,'wave_driver.py resume') for f in ('implementation-report-authorship.md','execution-cost-controls.md')})"` — from the toolkit root. proxy: paragraphs holding the literal command, whitespace folded; negative control: the paragraphs of `references/implementation-report-authorship.md` that name only `workflow_codex.py resume` → 3 present, none counted

Value at emission: `{'implementation-report-authorship.md': 0, 'execution-cost-controls.md': 0}` at `df1c70e5` (source), re-measured as the same value at `d7cec18c`; target: at least 1 for each file

`docs/audits/pragmatic-review-report-v179.md#CR-01` — Read how: `git grep -nE -e 'relaunch a batch whose execution started' -e 'A started or aborted' -e 'do not relaunch' -- 'references/*.md' 'tools/*.py'` — from the toolkit root. proxy: three literal phrasings of the prohibition; negative control: a planted `tools/zz_probe.py` line `# never relaunch` → not printed

Value at emission: 4 instances: `references/execution-cost-controls.md:80`, `references/execution-cost-controls.md:121`, `tools/inner_redispatch.py:1772`, `tools/wave_driver.py:711`; re-measured as the same 4 at `d7cec18c`; target: 3 exceptions: `references/execution-cost-controls.md:80` (the `abandons` rule, still true), `tools/inner_redispatch.py:1772` (refuses a second reservation, still true), `tools/wave_driver.py:711` (refuses a second prepare, still true)

`docs/audits/pragmatic-review-report-v179.md#CR-02` — Read how: `git grep -nF -e 'others CLEAN' -e 'all others need empty' -e 'or a **dirty** tree' -- 'references/*.md' 'tools/*.py'` — from the toolkit root. proxy: three literal phrasings of the requirement; negative control: a planted `tools/zz_probe.py` line `# clean others` → not printed

Value at emission: 4 instances: `references/runtime-execution.md:1019`, `references/runtime-execution.md:1138`, `references/worker-execution-protocol.md:22`, `tools/context_packet.py:37`; re-measured as the same 4 at `d7cec18c`; target: 3 exceptions: `references/runtime-execution.md:1019` (the block for an Agent-tool worktree, which has no run to resume), `references/worker-execution-protocol.md:22` (its digest is pinned by live briefs), `tools/context_packet.py:37` (must equal the protocol's sentence)

#### What to do

1. In `### Internal redispatch bound` of `references/execution-cost-controls.md`, rewrite the two sentences that start "Never reuse a dispatch ID or relaunch a batch". One paragraph says all of it: a dispatch ID is never reused for another batch; a batch that started or aborted stays spent, and only a prepared `planned` run with no launch evidence can use `abandons`; `wave_driver.py resume <run-id>` continues the dispatch already reserved, relaunches only that run's native Claude writers that never returned, adds no row and spends no cycle; a completed or `FAILED` writer, a changed brief or pair, and a new dispatch keep today's cost. The words the CR-01 sweep looks for do not come back.
2. In `### Wait, resume and attribution` of `references/implementation-report-authorship.md`, add one short paragraph after the interrupted-delegated-run paragraph: stop the original Workflow; run `wave_driver.py resume <run-id>`; launch the printed script with the real `args.launchedAt`; name the original and the new Workflow directory in `close-round`. One more sentence lists what the command refuses.
3. **Last edit of the whole wave.** In rule 3 of `## Mandatory HEAD precondition` of `references/runtime-execution.md`, make the CLEAN condition a first-start condition with the same number of bytes. The planner measured this replacement at 118 B for 118 B, and the modules that pin the section pass with it:
   - old: "all others need empty `git status --porcelain`" / "(CLEAN). Failed native admission or other workers' dirty trees stop."
   - new: "other first starts need empty `git status --porcelain`" / "(CLEAN). Failed native admission or dirty first starts stop."
4. No other reference or skill repeats the route. Leave `references/worker-execution-protocol.md` and `tools/context_packet.py` byte-identical.
5. Compare both paragraphs with the delivered command: option names, what it refuses, what `close-round` needs.
6. Re-run both sweeps before returning and record them in `## Class sweeps`. Declare no `CLASS_HISTORY_SEEDS` row: no census module reads this class.

Reuse: the wording of the neighbouring delegated paragraph. Add no test that pins this prose; the readings and the existing section readers cover it.

#### Scope

- Files: `references/execution-cost-controls.md`, `references/implementation-report-authorship.md`, `references/runtime-execution.md`
- New files: none
- Class instances kept unchanged: `references/worker-execution-protocol.md`, `tools/context_packet.py`, `tools/inner_redispatch.py`, `tools/wave_driver.py`
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import sys;from pathlib import Path;n=lambda f,s:sum(s in ' '.join(p.split()) for p in Path('references/'+f).read_text().split(chr(10)*2));print({f:n(f,'wave_driver.py resume') for f in ('implementation-report-authorship.md','execution-cost-controls.md')})"`
- [ ] reading: `git grep -nE -e 'relaunch a batch whose execution started' -e 'A started or aborted' -e 'do not relaunch' -- 'references/*.md' 'tools/*.py'`
- [ ] reading: `git grep -nF -e 'others CLEAN' -e 'all others need empty' -e 'or a **dirty** tree' -- 'references/*.md' 'tools/*.py'`
- [ ] judgment: The OP-04 reading prints at least 1 for each file. The CR-01 sweep prints 3 lines and the CR-02 sweep prints 3 lines, the exceptions named above (line numbers may move): target: 3 for each.
- [ ] judgment: `references/runtime-execution.md` still measures 86,352 B. `git diff d7cec18c0f3597c348a6ebceec2a2da0fb6d6168 -- references/worker-execution-protocol.md tools/context_packet.py` prints nothing.
- [ ] judgment: The cost rule is one paragraph, and it agrees with what `resume` does and refuses.
- [ ] judgment: The implementation report carries one `## Class sweeps` row for each of the two class findings with the sweep verbatim.
- [ ] judgment: In one side-by-side pass, `tests.test_runtime_execution_contract`, `tests.test_continuous_mode_contract`, `tests.test_skill_behaviour`, `tests.test_lightweight_contract`, `tests.test_inner_redispatch` and `tests.test_plan_facts` pass. `tests.test_implementation_authorship` and the chain cells fail with `REPORT_CONTRACT_IDENTITY` while step 3 is uncommitted; the writer lists them as pending for `final-integration`, never as passed.

#### Edge cases

- The restarted agent still needs its HEAD at the base: the new rule relaxes only the clean-tree half.
- A native shared writer still needs its `start-native` PASS, first start or not.

#### Test scenarios

- **Unit:** The existing section readers of `tests/test_runtime_execution_contract.py` still find exactly one worker-stop step with `clean`, `dirty` and `blocked` in it.
- **Integration:** not testable, and why: whether the prose agrees with the command is a reading by the independent verifier, not an executable check.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4
- Blocks: nothing

## Coordinator step after integration

This is OP-01's second acceptance condition. The coordinator runs it once, after the final close has integrated the wave and before the implementation report is signed. No writer runs it.

1. In a scratch repository outside every consumer, prepare a one-agent, one-card native wave with this branch's `tools/wave_driver.py`, at `claude-sonnet-5-6`/`high`.
2. Plant the interruption: a half-finished owned edit left uncommitted in the writer's worktree, and a first transcript cut at a `tool_use` stop with its `journal.jsonl`, under a scratch `CLAUDE_CONFIG_DIR`.
3. Run `resume` with that `CLAUDE_CONFIG_DIR` and `--claude-catalogue`, then launch the printed script once through the Workflow tool with the real `launchedAt`.

**It passes only when all of these hold:** the writer's final reply reports its card `OK` and `Terminal state: complete`; the planted edit is still there and finished; the worktree's HEAD is the run's base; `wave_driver.py retain` over both Workflow directories exits 0. The report records the command lines, the transcript path and its SHA-256, and the verifier reads that transcript. If the writer stops on the CLEAN sentence, IMPL-1 is `partial` and `RESUME_LINE` is strengthened in the repair. This is one observation at one pair, not proof for every model.

## Execution plan

**Internal redispatch limit:** 1

Use the runtime and workspace rules in `references/runtime-execution.md`. Writers and the verifier launch only through `tools/wave_driver.py` and the Workflow tool, with explicit per-agent model and effort. The one wave belongs to this guide's initial `/start-impl` attempt, and its fresh verification completes one delivery round. A dirty exact repair starts the next round. The cards form one chain over one file, so one agent runs them in the order IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5; a second wave would add a gate pass and unlock no parallel work. No scoped test module is a `markdown-*` gate reader, and no card's Scope names a lifecycle document, so no `corpus-sweep` reader owes a line.

### Guide execution wave 1

- Relation forced by: file ownership — IMPL-1, IMPL-2 and IMPL-3 change `tools/wave_driver.py`, and a `_2` test shard stays with its base module
- Relation forced by: dependency — IMPL-4 drives the finished command, and IMPL-5 describes it and must edit `references/runtime-execution.md` last
- **Agent 1 — Workstream A: interrupted native wave** — IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5 — files: `tools/wave_driver.py`, `tools/inner_redispatch.py`, `references/execution-cost-controls.md`, `references/implementation-report-authorship.md`, `references/runtime-execution.md`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_wave_driver_routes.py`, `tests/test_inner_redispatch.py`, `tests/test_claude_models.py`, `tests/test_admission_parity_census.py`, `tests/test_lifecycle_path_census.py`, `tests/refusal_routes_wave_driver.py`, `tests/test_consumer_chain_e2e.py`, `tests/test_interrupted_writer_chain_e2e.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 5 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/native-writer-resume` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

`references/gate-depth.md` supplies the lane admission, and project commands need the ordinary per-invocation opt-in. Final integration checks the writer's path ownership, runs the chain cells and `tests.test_implementation_authorship` the writer left pending, and re-runs every reading side by side on the joined tree, requiring its target. It runs `python3 tools/skill_payload_budget.py` and the full published local block in `CLAUDE.md` once and requires every stage green, no test-count drop from the recorded 7,631 and no weakened assertion. Then comes `## Coordinator step after integration`. After the implementation evidence is committed, bind fresh same-HEAD host gate evidence before protected independent verification, following `references/full-measurements.md`. The independent verifier plants one class sibling per class finding in managed probe worktrees for `## Class negative controls`, reads the real relaunch's transcript and owns the verdict. The closing outcome re-measures all four effects.

## Handoff

- Source: `docs/audits/operator-findings-20261222-2111-native-writer-resume.md`
- Scope: `docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-01`, `docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-02`, `docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-03`, `docs/audits/operator-findings-20261222-2111-native-writer-resume.md#OP-04`, `docs/audits/pragmatic-review-report-v179.md#CR-01`, `docs/audits/pragmatic-review-report-v179.md#CR-02`, `docs/audits/pragmatic-review-report-v179.md#CR-03`, `docs/audits/pragmatic-review-report-v179.md#CR-04`
- State: `planned`
- Evidence: `uncommitted` at planning base `d7cec18c0f3597c348a6ebceec2a2da0fb6d6168`. All eight source readings reproduced their recorded values.
- Next: `/start-impl docs/impl-guides/native-writer-resume-impl-guide-20261222-2140.md`
