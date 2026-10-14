# Implementation guide — consumer delivery gaps

**Toolkit version:** 16.1.2
**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md`
**Generated:** 2026-10-14 18:31:00
**Severity filter:** low
**Start profile:** default
**Acceptance sweep:** none

## Subject history and triage

Mateusz chose this round's scope on 2026-10-14 (`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md`, E-01): the consumer gaps of the Litoralul and SPA cycles, SPA's #18, and the IV reachability rule (D1-B). Every finding is new to a card except three re-emitted IVs, each cited beside its new identity: `docs/impl-guides/operator-findings-20261014-1405-transcript-retain-impl-guide-20261014-1438-verify-report-20261014-1603.md#IV-01` (unplanned), and `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-01` and `#IV-02`, planned by `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218-impl-guide-20261012-2234.md#IMPL-1`, which never ran; this guide's later minute stamp supersedes that planning for both. Attempted cycles: 0 for every subject. Nothing is proposed as `rejected`, `discharged` or `landed` here: the operator's decisions on the other open IVs of 12-13 October are recorded in `docs/audits/operator-decisions-20261014-1730.md`. Every card runs at `standard`: each is a bounded repair of an existing command or rule, and none repeats after a `failed` outcome.

The single wave is derived, not chosen: `cross_owner_import_relation_defects` over this plan reports no defect. Agent 4's tests live in new modules because `tests/test_claude_models.py`, `tests/test_workflow_codex.py` and `tests/test_implementation_authorship.py` import files Agent 1 or Agent 2 owns, and the report-route margin lives in `resolve_route`, so no agent owns `tools/round_close.py`.

Context budget: `impl-verify/SKILL.md` grows by 247 B and `impl-guide/SKILL.md` by 104 B (IMPL-11); the delivery family's 1.10 floor leaves 440 B and `start-impl` stays its largest invocation. `references/review-lifecycle.md`, `references/runtime-execution.md` and `references/prototype-delivery-phase-machine.md` keep their byte counts. The orchestrator re-records the context figures once, at the final integration, in two passes.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-01`, `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-02` | `wave_driver.py close` and `close-round`, through `round_close.py integrate` and `round_evidence.py capture --runtime codex`; IMPL-1, Agent 1 | OP-01 reading and OP-02 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-06` | `wave_driver.py close-round --with-run` for a mixed wave; IMPL-2, Agent 1 | OP-06 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-03` | `wave_driver.py close-round` without `--final`; IMPL-3, Agent 1 | OP-03 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-04`, `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-05` | a rerun of `wave_driver.py close-round` after reclaim or after HEAD moved; IMPL-4, Agent 1 | OP-04 reading and OP-05 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-07` | the final `close-round` handover and `wave_driver.py launch-verify`; IMPL-5, Agent 1 | OP-07 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-08` | `wave_driver.py launch-verify`'s protected payload; IMPL-6, Agent 1 | OP-08 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-09` | `wave_driver.py prepare` with `--install-command`; IMPL-7, Agent 1 | OP-09 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-10` | `round_evidence.generate_round` for every integration writer, run by `wave_driver.py launch-verify` and `close-round`; IMPL-8, Agent 2 | OP-10 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-11`, `docs/impl-guides/operator-findings-20261014-1405-transcript-retain-impl-guide-20261014-1438-verify-report-20261014-1603.md#IV-01` | `round_evidence.py capture --runtime claude-code` (the capture step of `close-round`) through `ClaudeNativeRecordAdapter.read_writers`; IMPL-9, Agent 2 | OP-11 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-12`, `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-01` | the Claude terminal owner, which reads `references/` through `--add-dir`; IMPL-10, Agent 2 | OP-12 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-13`, `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-02` | the terminal owner's bound `context_packet.py read-source` calls; IMPL-10, Agent 2 | OP-13 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-14` | `round_close.py report-route` through `implementation_authorship.resolve_route`; IMPL-12, Agent 4 | OP-14 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-15` | `round_close.py report-author` and `report_preflight.draft_errors` through `implementation_authorship.errors`; IMPL-13, Agent 4 | OP-15 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-16` | `wave_driver.py prepare` for a delegated agent through `workflow_codex.stages`; IMPL-14, Agent 4 | OP-16 reading | Orchestrator integrator |
| `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-17` | the verifier writing a verification report under `impl-verify`, its staged gate (`lifecycle_gate_dispatch.py` running `tests.test_falsifiable_card_contract`), and `impl-guide`'s triage; IMPL-11, Agent 3 | OP-17 reading | Orchestrator integrator |

## Cards

### IMPL-1: A delegated workstream's commits reach integration, and its worktree is captured

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-01`, `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-02`
**Severity/Priority:** high
**Workstream:** A — Delegated and mixed wave close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 228.2 s (background it, then block once); `tests.test_workflow_codex` 221.4 s (one expected failure, below); seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

`close()` admits delegated workstreams with `close_receipts` and records each receipt's commits (`git rev-list --reverse base..HEAD` in the worktree) in `close.json`, but its integrate step reads only `inputs.writers`; `close_round` hands close `(*inputs.writers, *heads)`, where `heads` are native captures and `local_writers` excludes every agent with a `workflow_executor`. `round_close.integrate` cherry-picks each `--writer` alone, so a delegated worktree's head alone applies one commit. `close_round_plan` builds capture steps only from `local_writers` with `--runtime claude-code`, so collect refuses `captures do not cover the card subset exactly once` for a delegated agent; `round_evidence.py capture --runtime codex --record <the call's record>` is the route that admits it.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-01` — From the repository root: `python3 -c "import sys,json,hashlib,subprocess,tempfile;from pathlib import Path;from unittest import mock;import tools.wave_driver as w,tools.workflow_codex as wc;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import LAUNCHABLE_GUIDE as G,GUIDE_PATH as P;mock.patch.object(wc,'durable',side_effect=lambda p:Path(p).resolve()).start();d=tempfile.TemporaryDirectory();t=Path(d.name);r=t/'repo';g=lambda c,*a:subprocess.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout.strip();(r/'src').mkdir(parents=True);(r/'docs/impl-guides').mkdir(parents=True);g(r,'init','-q');g(r,'config','user.email','e@x');g(r,'config','user.name','e');(r/P).write_text(G);[(r/'src'/n).write_text(n) for n in ('a.py','b.py','c.py')];g(r,'add','-A');g(r,'commit','-qm','base');b=g(r,'rev-parse','HEAD');u=t/'runs'/'run-d';(u/'records').mkdir(parents=True);x=str(u/'codex-B');wt=u/'worktrees'/'B';g(r,'worktree','add','--detach',str(wt),b);cm=[((wt/f).write_text('delegated'),g(wt,'add','-A'),g(wt,'commit','-qm','IMPL-2\n\nExecuted-by: codex m e (delegated)'),g(wt,'rev-parse','HEAD'))[-1] for f in ('src/b.py','src/c.py')];src=Path(x+'.generated.txt');src.write_text('brief');Path(x+'.brief.txt').write_text('brief');rec=u/'records'/'b.jsonl';rec.write_text(json.dumps({'type':'session_meta','timestamp':'2026-10-14T10:00:00Z','payload':{'session_id':'codex:B'}})+'\n'+json.dumps({'type':'event_msg','payload':{'type':'task_complete'}})+'\n');Path(x+'.launch.json').write_text(json.dumps({'schema':wc.SCHEMA,'root':str(r),'guide':str(r/P),'wave':1,'base':b,'agent':'Agent 2','cards':['IMPL-2'],'prefix':x,'record':str(rec),'worktree':str(wt),'brief_source':str(src),'stdin':x+'.brief.txt','stdin_sha256':hashlib.sha256(b'brief').hexdigest(),'model':'m','effort':'e','install_command':'none','runtime_version':'0','installed_cli':{},'argv':wc.executor_argv(str(u/'codex'),'m','e',wt,Path(x),False,[]),'catalogue':'','calibration':{},'network_access':False,'writable_roots':[],'interpreter':sys.executable}));o='CODEX-EXIT=0\nCODEX-MODEL=m\nCODEX-EFFORT=e\nCODEX-SANDBOX=workspace-write\nCODEX-USAGE='+json.dumps({'type':'turn.completed','usage':{}})+'\nCODEX-DELIVERY='+json.dumps(list(('src/b.py','src/c.py')))+'\nWRAPPER-EXIT=0\nCODEX-FINAL-BEGIN\nok\nCODEX-FINAL-END\n';h=hashlib.sha256(o.encode()).hexdigest();Path(x+'.out').write_text(o);Path(x+'.done').write_text(h);Path(x+'.launcher-return.txt').write_text('CODEX-OUT-SHA256='+h+'\n'+o);Path(x+'.integration.md').write_text(''+chr(124)+' Card '+chr(124)+' Kind '+chr(124)+' Command / reading '+chr(124)+' Exit '+chr(124)+' Observed '+chr(124)+' Commit '+chr(124)+' Measured at '+chr(124)+'\n'+''.join(''+chr(124)+' IMPL-2 '+chr(124)+' '+k+' '+chr(124)+' c '+chr(124)+' 0 '+chr(124)+' ok '+chr(124)+' '+cm[0]+' '+chr(124)+' '+cm[-1]+' '+chr(124)+'\n' for k in ('test','reading')));(u/'calls.json').write_text(json.dumps([{'agent':'Agent 2','workflow_executor':x+'.launch.json','record':str(rec)}]));(u/'launch-input.json').write_text(json.dumps({'guide':P,'wave':1,'base':b,'agents':[{'name':'Agent 2','cards':['IMPL-2'],'workflow_executor':x+'.launch.json','record':str(rec)}],'calls':str(u/'calls.json'),'tier_resolution':str(u/'tr.json'),'cards':['IMPL-2']}));s=w.close(root=r,records_root=t/'runs',run_id='run-d',wave=1,inputs=w.CloseInputs(writers=(cm[-1],),skip_declarations=tuple(n+'=reading' for n in w.CLOSE_STEPS[1:])),toolkit=w.TOOLKIT_ROOT);print([s['steps'][0]['status'],g(r,'diff','--name-only',b,'HEAD').split()])"`

Value at emission: At emission head `77f90a87`: `['ok', ['src/c.py']]`; after this card: `['ok', ['src/b.py', 'src/c.py']]`.

The same close with no `--writer` — from the repository root: `python3 -c "import sys,json,hashlib,subprocess,tempfile;from pathlib import Path;from unittest import mock;import tools.wave_driver as w,tools.workflow_codex as wc;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import LAUNCHABLE_GUIDE as G,GUIDE_PATH as P;mock.patch.object(wc,'durable',side_effect=lambda p:Path(p).resolve()).start();d=tempfile.TemporaryDirectory();t=Path(d.name);r=t/'repo';g=lambda c,*a:subprocess.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout.strip();(r/'src').mkdir(parents=True);(r/'docs/impl-guides').mkdir(parents=True);g(r,'init','-q');g(r,'config','user.email','e@x');g(r,'config','user.name','e');(r/P).write_text(G);[(r/'src'/n).write_text(n) for n in ('a.py','b.py','c.py')];g(r,'add','-A');g(r,'commit','-qm','base');b=g(r,'rev-parse','HEAD');u=t/'runs'/'run-d';(u/'records').mkdir(parents=True);x=str(u/'codex-B');wt=u/'worktrees'/'B';g(r,'worktree','add','--detach',str(wt),b);cm=[((wt/f).write_text('delegated'),g(wt,'add','-A'),g(wt,'commit','-qm','IMPL-2\n\nExecuted-by: codex m e (delegated)'),g(wt,'rev-parse','HEAD'))[-1] for f in ('src/b.py','src/c.py')];src=Path(x+'.generated.txt');src.write_text('brief');Path(x+'.brief.txt').write_text('brief');rec=u/'records'/'b.jsonl';rec.write_text(json.dumps({'type':'session_meta','timestamp':'2026-10-14T10:00:00Z','payload':{'session_id':'codex:B'}})+'\n'+json.dumps({'type':'event_msg','payload':{'type':'task_complete'}})+'\n');Path(x+'.launch.json').write_text(json.dumps({'schema':wc.SCHEMA,'root':str(r),'guide':str(r/P),'wave':1,'base':b,'agent':'Agent 2','cards':['IMPL-2'],'prefix':x,'record':str(rec),'worktree':str(wt),'brief_source':str(src),'stdin':x+'.brief.txt','stdin_sha256':hashlib.sha256(b'brief').hexdigest(),'model':'m','effort':'e','install_command':'none','runtime_version':'0','installed_cli':{},'argv':wc.executor_argv(str(u/'codex'),'m','e',wt,Path(x),False,[]),'catalogue':'','calibration':{},'network_access':False,'writable_roots':[],'interpreter':sys.executable}));o='CODEX-EXIT=0\nCODEX-MODEL=m\nCODEX-EFFORT=e\nCODEX-SANDBOX=workspace-write\nCODEX-USAGE='+json.dumps({'type':'turn.completed','usage':{}})+'\nCODEX-DELIVERY='+json.dumps(list(('src/b.py','src/c.py')))+'\nWRAPPER-EXIT=0\nCODEX-FINAL-BEGIN\nok\nCODEX-FINAL-END\n';h=hashlib.sha256(o.encode()).hexdigest();Path(x+'.out').write_text(o);Path(x+'.done').write_text(h);Path(x+'.launcher-return.txt').write_text('CODEX-OUT-SHA256='+h+'\n'+o);Path(x+'.integration.md').write_text(''+chr(124)+' Card '+chr(124)+' Kind '+chr(124)+' Command / reading '+chr(124)+' Exit '+chr(124)+' Observed '+chr(124)+' Commit '+chr(124)+' Measured at '+chr(124)+'\n'+''.join(''+chr(124)+' IMPL-2 '+chr(124)+' '+k+' '+chr(124)+' c '+chr(124)+' 0 '+chr(124)+' ok '+chr(124)+' '+cm[0]+' '+chr(124)+' '+cm[-1]+' '+chr(124)+'\n' for k in ('test','reading')));(u/'calls.json').write_text(json.dumps([{'agent':'Agent 2','workflow_executor':x+'.launch.json','record':str(rec)}]));(u/'launch-input.json').write_text(json.dumps({'guide':P,'wave':1,'base':b,'agents':[{'name':'Agent 2','cards':['IMPL-2'],'workflow_executor':x+'.launch.json','record':str(rec)}],'calls':str(u/'calls.json'),'tier_resolution':str(u/'tr.json'),'cards':['IMPL-2']}));s=w.close(root=r,records_root=t/'runs',run_id='run-d',wave=1,inputs=w.CloseInputs(skip_declarations=tuple(n+'=reading' for n in w.CLOSE_STEPS[1:])),toolkit=w.TOOLKIT_ROOT);print([s['steps'][0]['status'],g(r,'diff','--name-only',b,'HEAD').split()])"`

Value at guide time: `['failed', []]`; after this card: `['ok', ['src/b.py', 'src/c.py']]`.

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-02` — From the repository root: `python3 -c "import sys,json,hashlib,subprocess,tempfile;from pathlib import Path;from unittest import mock;import tools.wave_driver as w,tools.workflow_codex as wc;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import LAUNCHABLE_GUIDE as G,GUIDE_PATH as P;mock.patch.object(wc,'durable',side_effect=lambda p:Path(p).resolve()).start();d=tempfile.TemporaryDirectory();t=Path(d.name);r=t/'repo';g=lambda c,*a:subprocess.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout.strip();(r/'src').mkdir(parents=True);(r/'docs/impl-guides').mkdir(parents=True);g(r,'init','-q');g(r,'config','user.email','e@x');g(r,'config','user.name','e');(r/P).write_text(G);[(r/'src'/n).write_text(n) for n in ('a.py','b.py','c.py')];g(r,'add','-A');g(r,'commit','-qm','base');b=g(r,'rev-parse','HEAD');u=t/'runs'/'run-d';(u/'records').mkdir(parents=True);x=str(u/'codex-B');wt=u/'worktrees'/'B';g(r,'worktree','add','--detach',str(wt),b);cm=[((wt/f).write_text('delegated'),g(wt,'add','-A'),g(wt,'commit','-qm','IMPL-2\n\nExecuted-by: codex m e (delegated)'),g(wt,'rev-parse','HEAD'))[-1] for f in ('src/b.py',)];src=Path(x+'.generated.txt');src.write_text('brief');Path(x+'.brief.txt').write_text('brief');rec=u/'records'/'b.jsonl';rec.write_text(json.dumps({'type':'session_meta','timestamp':'2026-10-14T10:00:00Z','payload':{'session_id':'codex:B'}})+'\n'+json.dumps({'type':'event_msg','payload':{'type':'task_complete'}})+'\n');Path(x+'.launch.json').write_text(json.dumps({'schema':wc.SCHEMA,'root':str(r),'guide':str(r/P),'wave':1,'base':b,'agent':'Agent 2','cards':['IMPL-2'],'prefix':x,'record':str(rec),'worktree':str(wt),'brief_source':str(src),'stdin':x+'.brief.txt','stdin_sha256':hashlib.sha256(b'brief').hexdigest(),'model':'m','effort':'e','install_command':'none','runtime_version':'0','installed_cli':{},'argv':wc.executor_argv(str(u/'codex'),'m','e',wt,Path(x),False,[]),'catalogue':'','calibration':{},'network_access':False,'writable_roots':[],'interpreter':sys.executable}));o='CODEX-EXIT=0\nCODEX-MODEL=m\nCODEX-EFFORT=e\nCODEX-SANDBOX=workspace-write\nCODEX-USAGE='+json.dumps({'type':'turn.completed','usage':{}})+'\nCODEX-DELIVERY='+json.dumps(list(('src/b.py',)))+'\nWRAPPER-EXIT=0\nCODEX-FINAL-BEGIN\nok\nCODEX-FINAL-END\n';h=hashlib.sha256(o.encode()).hexdigest();Path(x+'.out').write_text(o);Path(x+'.done').write_text(h);Path(x+'.launcher-return.txt').write_text('CODEX-OUT-SHA256='+h+'\n'+o);Path(x+'.integration.md').write_text(''+chr(124)+' Card '+chr(124)+' Kind '+chr(124)+' Command / reading '+chr(124)+' Exit '+chr(124)+' Observed '+chr(124)+' Commit '+chr(124)+' Measured at '+chr(124)+'\n'+''.join(''+chr(124)+' IMPL-2 '+chr(124)+' '+k+' '+chr(124)+' c '+chr(124)+' 0 '+chr(124)+' ok '+chr(124)+' '+cm[0]+' '+chr(124)+' '+cm[-1]+' '+chr(124)+'\n' for k in ('test','reading')));(u/'calls.json').write_text(json.dumps([{'agent':'Agent 2','workflow_executor':x+'.launch.json','record':str(rec)}]));(u/'launch-input.json').write_text(json.dumps({'guide':P,'wave':1,'base':b,'agents':[{'name':'Agent 2','cards':['IMPL-2'],'workflow_executor':x+'.launch.json','record':str(rec)}],'calls':str(u/'calls.json'),'tier_resolution':str(u/'tr.json'),'cards':['IMPL-2']}));s=w.close_round(root=r,records_root=t/'runs',run_id='run-d',wave=1,inputs=w.CloseInputs(writers=tuple(cm),skip_declarations=tuple(n+'=reading' for n in ('retain','re-test','context','install','commit','gate','honouring','prepare-next'))),workflow_dir=None,toolkit=w.TOOLKIT_ROOT);print([[x['step'] for x in s['steps']],s['failed_step']])"`

Value at emission: At emission head `77f90a87`: `[['retain', 'close'], 'close:collect']`; after this card: `[['retain', 'capture-agent-2', 'close'], None]`.

#### What to do

1. In `close()`, after delegated admission, integrate every commit the admitted receipts record (`receipt["commits"][*]["commit"]`), oldest first per worktree, after the declared `--writer`s and deduplicated; the deferral without any writer reads "no --writer declared and no delegated commit admitted".
2. In `close_round_plan`, add a `capture-<agent slug>` step for each agent with a `workflow_executor`, after the native writer steps: run `round_evidence.py capture --root <the spec's worktree> --expected-base <run base> --agent <name> --runtime codex --record <the agent's record>` into `close-round/capture-<slug>.json`, append it to the captures close's collect and the final handover receive, and reject an uncommitted capture with `WAVE_DRIVER_COMMIT` (close-round never commits delegated bytes). Add no head to `heads`.
3. Tests in `tests/test_wave_driver.py`, with a delegated-run fixture whose records root lies outside temporary storage or patches `workflow_codex.durable`: no `--writer` integrates every admitted commit oldest first; `--writer <head>` lists each commit once in `rev-list` order; one admitted and one refused workstream integrate only the admitted commits and record `partial`; a delegated run's plan is `['retain', 'capture-agent-2', 'close']` and its capture argv carries `--runtime codex --record <record>`; collect's argv and the final handover carry `capture-agent-2.json`; a dirty delegated worktree refuses `WAVE_DRIVER_COMMIT`; a native-only run keeps its integrate argv.
4. `tests/test_workflow_codex.py` `WorkflowCodexTests.test_close_persists_its_delegated_execution_record` asserts close never calls `_run`; after step 1 close integrates, so that test errors. It belongs to no agent this round: do not edit it. The orchestrator updates it at integration (one integrate call carrying each admitted commit as `--writer`, in order), so expect that one failure in your worktree.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then. Keep the fixtures the readings import from `tests/test_wave_driver.py` (`LAUNCHABLE_GUIDE`, `GUIDE_PATH`, `GitFixture`, `CloseRoundTests`, `LaunchVerifyTests`, `NativeRecordRetentionTests`) and the stub toolkit's capture and honouring behaviour. Keep `_workflow_final_reply` as it is: another card calls it.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-01's reading prints `['ok', ['src/b.py', 'src/c.py']]` at the round's result commit.
- [ ] The no-`--writer` reading prints `['ok', ['src/b.py', 'src/c.py']]` at the round's result commit.
- [ ] OP-02's reading prints `[['retain', 'capture-agent-2', 'close'], None]` at the round's result commit.
- [ ] `tests/test_workflow_codex.py` passes at the round's result commit, its one close test updated by the orchestrator's integration repair.
- [ ] The new tests pass at the round's result commit, and the no-`--writer` delegated close fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A refused workstream integrates nothing and collect refuses its paths loudly; `close.json` records `partial`.
- Record-only commits integrate as `empty (record-only)`; `Fixed-by:` commits are part of `base..HEAD` and integrate too.
- All workstreams refused still raises `DELEGATED_CLOSE_REFUSED` before integration, as today.

#### Test scenarios
- **Unit:** the integrate argv and the close-round plan for delegated runs.
- **Integration:** a real-tool close where both delegated commits land at HEAD and collect admits the codex owner.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-2: A mixed wave closes in one `close-round` with `--with-run`

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-06`
**Severity/Priority:** medium
**Workstream:** A — Delegated and mixed wave close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 228.2 s (background it, then block once); seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

`prepare` refuses a run mixing native and delegated writers (`WAVE_DRIVER_MIXED_WAVE`), so a mixed wave is two runs with one guide, wave and base. `close` and `close-round` take one run: `round_cards` feeds collect and honouring's `--cards`, honouring reads the one run's `tier_resolution` and records, and `tier_honouring.compare` never flags a plan agent with no record, so a sibling run's tiers go unchecked.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-06` — From the repository root: `python3 -c "import sys,io,os,json,hashlib,subprocess,contextlib;from pathlib import Path;from unittest import mock;import tools.wave_driver as w,tools.workflow_codex as wc,tools.tier_honouring as th;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import CloseRoundTests as C,GUIDE_PATH as P;mock.patch.object(wc,'durable',side_effect=lambda p:Path(p).resolve()).start();c=type('M',(C,),{'PREPARE_CARDS_BY_TEST':{'setUp':('IMPL-1',)}})('setUp');c.setUp();g=lambda q,*a:subprocess.run(['git','-C',str(q),*a],check=True,capture_output=True,text=True).stdout.strip();r=c.root;b=c.base;u=c.records_root/'run-2';(u/'records').mkdir(parents=True);x=str(u/'codex-B');wt=u/'worktrees'/'B';g(r,'worktree','add','--detach',str(wt),b);cm=[((wt/f).write_text('delegated'),g(wt,'add','-A'),g(wt,'commit','-qm','IMPL-2\n\nExecuted-by: codex m e (delegated)'),g(wt,'rev-parse','HEAD'))[-1] for f in ('src/b.py',)];src=Path(x+'.generated.txt');src.write_text('brief');Path(x+'.brief.txt').write_text('brief');rec=u/'records'/'b.jsonl';rec.write_text(json.dumps({'type':'session_meta','timestamp':'2026-10-14T10:00:00Z','payload':{'session_id':'codex:B'}})+'\n'+json.dumps({'type':'event_msg','payload':{'type':'task_complete'}})+'\n');Path(x+'.launch.json').write_text(json.dumps({'schema':wc.SCHEMA,'root':str(r),'guide':str(r/P),'wave':1,'base':b,'agent':'Agent 2','cards':['IMPL-2'],'prefix':x,'record':str(rec),'worktree':str(wt),'brief_source':str(src),'stdin':x+'.brief.txt','stdin_sha256':hashlib.sha256(b'brief').hexdigest(),'model':'m','effort':'e','install_command':'none','runtime_version':'0','installed_cli':{},'argv':wc.executor_argv(str(u/'codex'),'m','e',wt,Path(x),False,[]),'catalogue':'','calibration':{},'network_access':False,'writable_roots':[],'interpreter':sys.executable}));o='CODEX-EXIT=0\nCODEX-MODEL=m\nCODEX-EFFORT=e\nCODEX-SANDBOX=workspace-write\nCODEX-USAGE='+json.dumps({'type':'turn.completed','usage':{}})+'\nCODEX-DELIVERY='+json.dumps(list(('src/b.py',)))+'\nWRAPPER-EXIT=0\nCODEX-FINAL-BEGIN\nok\nCODEX-FINAL-END\n';h=hashlib.sha256(o.encode()).hexdigest();Path(x+'.out').write_text(o);Path(x+'.done').write_text(h);Path(x+'.launcher-return.txt').write_text('CODEX-OUT-SHA256='+h+'\n'+o);Path(x+'.integration.md').write_text(''+chr(124)+' Card '+chr(124)+' Kind '+chr(124)+' Command / reading '+chr(124)+' Exit '+chr(124)+' Observed '+chr(124)+' Commit '+chr(124)+' Measured at '+chr(124)+'\n'+''.join(''+chr(124)+' IMPL-2 '+chr(124)+' '+k+' '+chr(124)+' c '+chr(124)+' 0 '+chr(124)+' ok '+chr(124)+' '+cm[0]+' '+chr(124)+' '+cm[-1]+' '+chr(124)+'\n' for k in ('test','reading')));(u/'calls.json').write_text(json.dumps([{'agent':'Agent 2','workflow_executor':x+'.launch.json','record':str(rec)}]));(u/'launch-input.json').write_text(json.dumps({'guide':P,'wave':1,'base':b,'agents':[{'name':'Agent 2','cards':['IMPL-2'],'workflow_executor':x+'.launch.json','record':str(rec)}],'calls':str(u/'calls.json'),'tier_resolution':str(u/'tr.json'),'cards':['IMPL-2']}));argv=['close-round','1','run-1','--root',str(r),'--records-root',str(c.records_root),'--toolkit',str(c.toolkit),'--records',str(c.records),'--retest','true','--skip','retain=reading','--skip','context=reading','--skip','install=reading','--skip','commit=reading','--skip','prepare-next=reading','--with-run','run-2'];exec('try:\n with contextlib.redirect_stdout(io.StringIO()):\n  code=w.main(argv)\nexcept SystemExit as e:\n code=e.code');log=Path(os.environ['WAVE_DRIVER_STUB_LOG']);calls=json.loads(log.read_text()) if log.exists() else [];col=[x['argv'] for x in calls if x['tool']=='round_evidence.py' and x['argv'][:1]==['collect']];hon=[th._parser().parse_args(x['argv']) for x in calls if x['tool']=='tier_honouring.py'];print([code,col[-1][col[-1].index('--cards')+1] if col else None,[[h.resolution.parent.name,h.cards] for h in hon]])"` — proxy: the argv word after the last collect call's `--cards`; negative control: the same close-round without `--with-run` -> `[0, 'IMPL-1', [['run-1', 'IMPL-1']]]` (executed at the emission head)

Value at emission: At emission head `77f90a87`: `[2, None, []]`; after this card: `[0, 'IMPL-1,IMPL-2', [['run-1', 'IMPL-1'], ['run-2', 'IMPL-2']]]`.

The same close-round without `--with-run` — from the repository root: `python3 -c "import sys,io,os,json,hashlib,subprocess,contextlib;from pathlib import Path;from unittest import mock;import tools.wave_driver as w,tools.workflow_codex as wc,tools.tier_honouring as th;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import CloseRoundTests as C,GUIDE_PATH as P;mock.patch.object(wc,'durable',side_effect=lambda p:Path(p).resolve()).start();c=type('M',(C,),{'PREPARE_CARDS_BY_TEST':{'setUp':('IMPL-1',)}})('setUp');c.setUp();g=lambda q,*a:subprocess.run(['git','-C',str(q),*a],check=True,capture_output=True,text=True).stdout.strip();r=c.root;b=c.base;u=c.records_root/'run-2';(u/'records').mkdir(parents=True);x=str(u/'codex-B');wt=u/'worktrees'/'B';g(r,'worktree','add','--detach',str(wt),b);cm=[((wt/f).write_text('delegated'),g(wt,'add','-A'),g(wt,'commit','-qm','IMPL-2\n\nExecuted-by: codex m e (delegated)'),g(wt,'rev-parse','HEAD'))[-1] for f in ('src/b.py',)];src=Path(x+'.generated.txt');src.write_text('brief');Path(x+'.brief.txt').write_text('brief');rec=u/'records'/'b.jsonl';rec.write_text(json.dumps({'type':'session_meta','timestamp':'2026-10-14T10:00:00Z','payload':{'session_id':'codex:B'}})+'\n'+json.dumps({'type':'event_msg','payload':{'type':'task_complete'}})+'\n');Path(x+'.launch.json').write_text(json.dumps({'schema':wc.SCHEMA,'root':str(r),'guide':str(r/P),'wave':1,'base':b,'agent':'Agent 2','cards':['IMPL-2'],'prefix':x,'record':str(rec),'worktree':str(wt),'brief_source':str(src),'stdin':x+'.brief.txt','stdin_sha256':hashlib.sha256(b'brief').hexdigest(),'model':'m','effort':'e','install_command':'none','runtime_version':'0','installed_cli':{},'argv':wc.executor_argv(str(u/'codex'),'m','e',wt,Path(x),False,[]),'catalogue':'','calibration':{},'network_access':False,'writable_roots':[],'interpreter':sys.executable}));o='CODEX-EXIT=0\nCODEX-MODEL=m\nCODEX-EFFORT=e\nCODEX-SANDBOX=workspace-write\nCODEX-USAGE='+json.dumps({'type':'turn.completed','usage':{}})+'\nCODEX-DELIVERY='+json.dumps(list(('src/b.py',)))+'\nWRAPPER-EXIT=0\nCODEX-FINAL-BEGIN\nok\nCODEX-FINAL-END\n';h=hashlib.sha256(o.encode()).hexdigest();Path(x+'.out').write_text(o);Path(x+'.done').write_text(h);Path(x+'.launcher-return.txt').write_text('CODEX-OUT-SHA256='+h+'\n'+o);Path(x+'.integration.md').write_text(''+chr(124)+' Card '+chr(124)+' Kind '+chr(124)+' Command / reading '+chr(124)+' Exit '+chr(124)+' Observed '+chr(124)+' Commit '+chr(124)+' Measured at '+chr(124)+'\n'+''.join(''+chr(124)+' IMPL-2 '+chr(124)+' '+k+' '+chr(124)+' c '+chr(124)+' 0 '+chr(124)+' ok '+chr(124)+' '+cm[0]+' '+chr(124)+' '+cm[-1]+' '+chr(124)+'\n' for k in ('test','reading')));(u/'calls.json').write_text(json.dumps([{'agent':'Agent 2','workflow_executor':x+'.launch.json','record':str(rec)}]));(u/'launch-input.json').write_text(json.dumps({'guide':P,'wave':1,'base':b,'agents':[{'name':'Agent 2','cards':['IMPL-2'],'workflow_executor':x+'.launch.json','record':str(rec)}],'calls':str(u/'calls.json'),'tier_resolution':str(u/'tr.json'),'cards':['IMPL-2']}));argv=['close-round','1','run-1','--root',str(r),'--records-root',str(c.records_root),'--toolkit',str(c.toolkit),'--records',str(c.records),'--retest','true','--skip','retain=reading','--skip','context=reading','--skip','install=reading','--skip','commit=reading','--skip','prepare-next=reading'];exec('try:\n with contextlib.redirect_stdout(io.StringIO()):\n  code=w.main(argv)\nexcept SystemExit as e:\n code=e.code');log=Path(os.environ['WAVE_DRIVER_STUB_LOG']);calls=json.loads(log.read_text()) if log.exists() else [];col=[x['argv'] for x in calls if x['tool']=='round_evidence.py' and x['argv'][:1]==['collect']];hon=[th._parser().parse_args(x['argv']) for x in calls if x['tool']=='tier_honouring.py'];print([code,col[-1][col[-1].index('--cards')+1] if col else None,[[h.resolution.parent.name,h.cards] for h in hon]])"` — proxy: the argv word after the last collect call's `--cards`; negative control: OP-06's reading at the guide's base -> `[2, None, []]`

Value at guide time: `[0, 'IMPL-1', [['run-1', 'IMPL-1']]]`; after this card: unchanged.

#### What to do

1. Add a repeatable `--with-run RUN_ID` to `close` and `close-round` (`CloseInputs.sibling_runs`). Each sibling's launch input must declare the same guide, wave and base and agents disjoint from the main run's, else `WAVE_DRIVER_SIBLING_RUN` before any step.
2. In `close`: delegated admission and `close.json` per run; writers are every run's native heads plus every admitted delegated commit; collect's cards are `--cards`, else the union of the runs' declared subsets (the whole wave when a run declares none); `no_writer_commit` reads the union of agents; reclaim runs per run; honouring runs once per run with that run's `tier_resolution`, records (`--records` for the main run, `<sibling>/records` for a sibling) and own cards, intersected with `--cards` when given; prepare-next runs once.
3. In `close-round`, the plan includes every run's native writer steps and delegated captures; retain covers only the main run's `--workflow-dir`, so the handover names `wave_driver.py retain <sibling> --workflow-dir <dir>` for a sibling launched by another Workflow.
4. Tests: the plan for a main run plus a sibling; integrate's argv carries run-1's head and run-2's commits; collect gets `--cards IMPL-1,IMPL-2` and both captures; honouring is called twice (assert the parsed `resolution`, `records` and `cards`); reclaim removes both runs' worktrees; the sibling's `close.json` is written in its own run directory; refusals for a mismatched base and a repeated agent; no `--with-run` leaves behaviour unchanged.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then. Keep the fixtures the readings import from `tests/test_wave_driver.py` (`LAUNCHABLE_GUIDE`, `GUIDE_PATH`, `GitFixture`, `CloseRoundTests`, `LaunchVerifyTests`, `NativeRecordRetentionTests`) and the stub toolkit's capture and honouring behaviour. Keep `_workflow_final_reply` as it is: another card calls it.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-06's reading prints `[0, 'IMPL-1,IMPL-2', [['run-1', 'IMPL-1'], ['run-2', 'IMPL-2']]]` at the round's result commit.
- [ ] The reading without `--with-run` prints `[0, 'IMPL-1', [['run-1', 'IMPL-1']]]` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the two-honouring-call test fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A sibling with a different base, guide or wave, or a repeated agent, is refused before any step.
- A sibling whose records were not retained makes honouring refuse loudly.
- The final handover's `collect.json` lives in the main run.

#### Test scenarios
- **Unit:** the sibling validation and the per-run honouring argv.
- **Integration:** a close-round over a native run and a delegated sibling through the stub toolkit.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-3: A non-final `close-round` supplies its own skips

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-03`
**Severity/Priority:** medium
**Workstream:** A — Delegated and mixed wave close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 228.2 s (background it, then block once); seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

Without `--final`, `close` defers `context` and `install` ("not the final wave; pass --final"), defers `commit` without a message file or a final wave, and defers `prepare-next` without `--next`; a deferred step with no `--skip` fails after `reclaim`. `close_round` forwards only the operator's skips, minus retain, and the non-final handover never names these skips. `close` itself must stay strict: `tests/test_wave_driver.py` pins that every unexcused step refuses.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-03` — From the repository root: `python3 -c "import tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import CloseRoundTests as C;c=C('setUp');c.setUp();s=w.close_round(root=c.root,records_root=c.records_root,run_id='run-1',wave=1,inputs=w.CloseInputs(retest=('true',),records=c.records,skip_declarations=('retain=no workflow in the reading',)),workflow_dir=None,toolkit=c.toolkit);print([s['status'],s['failed_step']])"`

Value at emission: At emission head `77f90a87`: `['failed', 'close:context']`; after this card: `['ok', None]`.

#### What to do

1. In `close_round`'s close step, add a code-owned skip for every step the operator did not skip: when not `inputs.final`, `context`, `install` and `commit`, each `=not the final wave; close-round --final runs this step`; when `inputs.next_wave is None`, `prepare-next=close-round names the next wave's prepare in its handover`. The operator's own skip wins, with no `SKIP_STEP_DUPLICATE`.
2. Leave `close` strict and `re-test` live: `--retest` is a real measurement.
3. Tests: a non-final close-round with `--retest` and only `--skip retain` ends `ok`, and close's inner steps show the four code-owned reasons; an operator `--skip context=X` keeps X; `--next 2` keeps prepare-next live; `--final` keeps context and install live; `close` is unchanged.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then. Keep the fixtures the readings import from `tests/test_wave_driver.py` (`LAUNCHABLE_GUIDE`, `GUIDE_PATH`, `GitFixture`, `CloseRoundTests`, `LaunchVerifyTests`, `NativeRecordRetentionTests`) and the stub toolkit's capture and honouring behaviour. Keep `_workflow_final_reply` as it is: another card calls it.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-03's reading prints `['ok', None]` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the non-final close-round test fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A consumer's `--final` close still runs this toolkit's context re-record and install (postponed).
- `--next M` keeps prepare-next live.

#### Test scenarios
- **Unit:** the skip set close-round hands close.
- **Integration:** a non-final close-round through the stub toolkit.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-4: A close reruns after reclaim and after HEAD moved

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-04`, `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-05`
**Severity/Priority:** medium
**Workstream:** A — Delegated and mixed wave close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 228.2 s (background it, then block once); seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

`close` reclaims the run's worktrees right after integrate and re-test, and the handover then says "Repair …, then rerun this invocation". On that rerun retain refuses any existing record, even identical bytes; a native capture of a removed worktree fails and `StepLog.command` writes empty stdout over the artifact; delegated admission runs `git rev-list` in the removed worktree and `write_close_record` overwrites `close.json` with a refusal. Separately, `close` passes `--capture-output <run>/capture-integration.json` and never `--capture-base`, and `round_close.integrate` reports an existing capture as `done`, so after HEAD moved the rerun keeps a stale capture (`round_evidence.py` capture's docstring prescribes re-capturing after the last commit).

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-04` — From the repository root: `python3 -c "import sys,json,hashlib,subprocess,tempfile;from pathlib import Path;from unittest import mock;import tools.wave_driver as w,tools.workflow_codex as wc;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import LAUNCHABLE_GUIDE as G,GUIDE_PATH as P;mock.patch.object(wc,'durable',side_effect=lambda p:Path(p).resolve()).start();d=tempfile.TemporaryDirectory();t=Path(d.name);r=t/'repo';g=lambda c,*a:subprocess.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout.strip();(r/'src').mkdir(parents=True);(r/'docs/impl-guides').mkdir(parents=True);g(r,'init','-q');g(r,'config','user.email','e@x');g(r,'config','user.name','e');(r/P).write_text(G);[(r/'src'/n).write_text(n) for n in ('a.py','b.py','c.py')];g(r,'add','-A');g(r,'commit','-qm','base');b=g(r,'rev-parse','HEAD');u=t/'runs'/'run-d';(u/'records').mkdir(parents=True);x=str(u/'codex-B');wt=u/'worktrees'/'B';g(r,'worktree','add','--detach',str(wt),b);cm=[((wt/f).write_text('delegated'),g(wt,'add','-A'),g(wt,'commit','-qm','IMPL-2\n\nExecuted-by: codex m e (delegated)'),g(wt,'rev-parse','HEAD'))[-1] for f in ('src/b.py',)];src=Path(x+'.generated.txt');src.write_text('brief');Path(x+'.brief.txt').write_text('brief');rec=u/'records'/'b.jsonl';rec.write_text(json.dumps({'type':'session_meta','timestamp':'2026-10-14T10:00:00Z','payload':{'session_id':'codex:B'}})+'\n'+json.dumps({'type':'event_msg','payload':{'type':'task_complete'}})+'\n');Path(x+'.launch.json').write_text(json.dumps({'schema':wc.SCHEMA,'root':str(r),'guide':str(r/P),'wave':1,'base':b,'agent':'Agent 2','cards':['IMPL-2'],'prefix':x,'record':str(rec),'worktree':str(wt),'brief_source':str(src),'stdin':x+'.brief.txt','stdin_sha256':hashlib.sha256(b'brief').hexdigest(),'model':'m','effort':'e','install_command':'none','runtime_version':'0','installed_cli':{},'argv':wc.executor_argv(str(u/'codex'),'m','e',wt,Path(x),False,[]),'catalogue':'','calibration':{},'network_access':False,'writable_roots':[],'interpreter':sys.executable}));o='CODEX-EXIT=0\nCODEX-MODEL=m\nCODEX-EFFORT=e\nCODEX-SANDBOX=workspace-write\nCODEX-USAGE='+json.dumps({'type':'turn.completed','usage':{}})+'\nCODEX-DELIVERY='+json.dumps(list(('src/b.py',)))+'\nWRAPPER-EXIT=0\nCODEX-FINAL-BEGIN\nok\nCODEX-FINAL-END\n';h=hashlib.sha256(o.encode()).hexdigest();Path(x+'.out').write_text(o);Path(x+'.done').write_text(h);Path(x+'.launcher-return.txt').write_text('CODEX-OUT-SHA256='+h+'\n'+o);Path(x+'.integration.md').write_text(''+chr(124)+' Card '+chr(124)+' Kind '+chr(124)+' Command / reading '+chr(124)+' Exit '+chr(124)+' Observed '+chr(124)+' Commit '+chr(124)+' Measured at '+chr(124)+'\n'+''.join(''+chr(124)+' IMPL-2 '+chr(124)+' '+k+' '+chr(124)+' c '+chr(124)+' 0 '+chr(124)+' ok '+chr(124)+' '+cm[0]+' '+chr(124)+' '+cm[-1]+' '+chr(124)+'\n' for k in ('test','reading')));(u/'calls.json').write_text(json.dumps([{'agent':'Agent 2','workflow_executor':x+'.launch.json','record':str(rec)}]));(u/'launch-input.json').write_text(json.dumps({'guide':P,'wave':1,'base':b,'agents':[{'name':'Agent 2','cards':['IMPL-2'],'workflow_executor':x+'.launch.json','record':str(rec)}],'calls':str(u/'calls.json'),'tier_resolution':str(u/'tr.json'),'cards':['IMPL-2']}));k=lambda *n:w.close_round(root=r,records_root=t/'runs',run_id='run-d',wave=1,inputs=w.CloseInputs(writers=tuple(cm),retest=('true',),skip_declarations=tuple(x+'=reading' for x in ('retain','context','install','commit','collect','gate','prepare-next',*n))),workflow_dir=None,toolkit=w.TOOLKIT_ROOT);f=k();s=k('honouring');print([f['failed_step'],s['status'],s['failed_step'],json.loads((u/'close.json').read_text())['partial_result']['status']])"`

Value at emission: At emission head `77f90a87`: `['close:honouring', 'failed', 'close', 'refused']`; after this card: `['close:honouring', 'ok', None, 'complete']`.

Retain twice over the same workflow directory — from the repository root: `python3 -c "import tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import NativeRecordRetentionTests as N;n=N('setUp');n.setUp();[n.transcript('worker-'+str(i),c['arguments']['prompt']) for i,c in enumerate(n.calls,1)];(n.workflow/'journal.jsonl').write_text(''.join(n.result_event('worker-'+str(i))+chr(10) for i in (1,2)));first=len(w.retain_workflow_records(n.run_dir,n.workflow)['retained']);exec('try:\n second=len(w.retain_workflow_records(n.run_dir,n.workflow)[chr(114)+chr(101)+chr(116)+chr(97)+chr(105)+chr(110)+chr(101)+chr(100)])\nexcept w.WaveDriverError as e:\n second=str(e).partition(chr(58))[0]');print([first,second])"` — proxy: the refusal text before its first colon; negative control: the first retain of the same transcripts -> `2` (no refusal), executed in the same reading

Value at guide time: `[2, 'WAVE_DRIVER_RETAIN']`; after this card: `[2, 2]`.

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-05` — From the repository root: `python3 -c "import json,subprocess,tempfile;from pathlib import Path;import tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import LAUNCHABLE_GUIDE as G,GUIDE_PATH as P;d=tempfile.TemporaryDirectory();t=Path(d.name);r=t/'repo';g=lambda c,*a:subprocess.run(['git','-C',str(c),*a],check=True,capture_output=True,text=True).stdout.strip();(r/'src').mkdir(parents=True);(r/'docs/impl-guides').mkdir(parents=True);g(r,'init','-q');g(r,'config','user.email','e@x');g(r,'config','user.name','e');(r/P).write_text(G);[(r/'src'/n).write_text(n) for n in ('a.py','b.py')];g(r,'add','-A');g(r,'commit','-qm','base');b=g(r,'rev-parse','HEAD');u=t/'runs'/'run-n';wt=u/'worktrees'/'A';g(r,'worktree','add','--detach',str(wt),b);(wt/'src/a.py').write_text('writer');g(wt,'commit','-qam','writer');c1=g(wt,'rev-parse','HEAD');(u/'launch-input.json').write_text(json.dumps({'guide':P,'wave':1,'base':b,'agents':[],'tier_resolution':str(u/'tr.json')}));k=lambda:w.close(root=r,records_root=t/'runs',run_id='run-n',wave=1,inputs=w.CloseInputs(writers=(c1,),skip_declarations=tuple(n+'=reading' for n in w.CLOSE_STEPS[1:])),toolkit=w.TOOLKIT_ROOT);k();first=json.loads((u/'capture-integration.json').read_text())['expected_base'];(r/'docs/cycle-state').mkdir(parents=True);(r/'docs/cycle-state/ledger.md').write_text('row');g(r,'add','-A');g(r,'commit','-qm','ledger row after the capture');s=k();c=json.loads((u/'capture-integration.json').read_text());print([s['status'],c['observed_head']==s['integration_head'],c['expected_base']==first])"`

Value at emission: At emission head `77f90a87`: `['ok', False, True]`; after this card: `['ok', True, True]`.

#### What to do

1. retain refuses only a destination holding different bytes; a destination holding identical bytes means this retain already ran, so it writes only the missing paths.
2. close-round's writer steps: when a writer's worktree is gone and `close-round/capture-<slug>.json` exists, precommit, stage and commit report `done: <worktree> was reclaimed after integration`, and capture reuses the retained file (appended to `captures`; a committed native capture's `observed_head` appended to `heads`) and never runs on the missing worktree. The delegated capture step behaves the same way.
3. `close`: a delegated workstream keeps its recorded receipt when its spec worktree is gone and its run's `close.json` records an admitted receipt for it; every other workstream is admitted afresh, and `close.json` is rewritten `complete`, never overwritten by a reclaim-caused refusal.
4. Integrate step: when the integration capture exists, read its `expected_base`, write the fresh capture to `capture-integration.next.json` with `--capture-base <expected_base>`, and only after success set the old file aside as `capture-integration.superseded-<head12>-<stamp>.json` and rename the new one; remove a `.next.json` left by a crash first. Do not edit `tools/round_close.py`.
5. Tests: retain twice returns the same `retained` list and writes nothing, while different bytes still refuse; a native close-round whose stub honouring exits 1 ends `ok` on the same rerun, integrate's argv carries the retained heads and the details say "reclaimed"; a delegated rerun keeps `close.json` `complete` with the same receipt; a never-existing delegated worktree with no `close.json` refuses with `close_receipts`' own reason; a reclaimed worktree with no retained capture fails by name; the second close passes `--capture-base <first expected_base>` (parse the argv with `round_close._parser()`), keeps the superseded file, and an integrate failure keeps the earlier capture.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then. Keep the fixtures the readings import from `tests/test_wave_driver.py` (`LAUNCHABLE_GUIDE`, `GUIDE_PATH`, `GitFixture`, `CloseRoundTests`, `LaunchVerifyTests`, `NativeRecordRetentionTests`) and the stub toolkit's capture and honouring behaviour. Keep `_workflow_final_reply` as it is: another card calls it.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-04's reading prints `['close:honouring', 'ok', None, 'complete']` at the round's result commit.
- [ ] The double-retain reading prints `[2, 2]` at the round's result commit.
- [ ] OP-05's reading prints `['ok', True, True]` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the delegated-rerun test fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A worktree deleted by hand before integration is treated as reclaimed; integrate re-picks the retained head only if a ref still reaches it.
- An unreadable capture without `expected_base` is set aside and re-captured from the post-pick HEAD.
- HEAD reset below the old base makes capture's ancestry check refuse loudly.

#### Test scenarios
- **Unit:** retain's identical-bytes rule and the capture set-aside argv.
- **Integration:** native and delegated reruns through the stub toolkit and the real `round_close`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-5: The final handover's integration base is admitted, and launch-verify refuses a mismatched one

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-07`
**Severity/Priority:** medium
**Workstream:** A — Delegated and mixed wave close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 228.2 s (background it, then block once); seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

close-round prints `--integration-base {integrated}`, where `integrated` is HEAD after close, and launch-verify uses it as its own integration capture's base. `_writer_provenance` requires the admitted tree's change set from the common origin to equal the union of receipt paths, and `generate_round` limits the unnamed integration writer to that wave's boundary, so the final capture must start exactly where the earlier collections' coverage ends: the run's declared base with no earlier collection, else the head the latest earlier collection reaches (its integration receipt's head).

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-07` — From the repository root: `python3 -c "import shlex,tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import CloseRoundTests as C;c=C('setUp');c.setUp();s=w.close_round(root=c.root,records_root=c.records_root,run_id='run-1',wave=1,inputs=w.CloseInputs(final=True,retest=('true',),records=c.records,skip_declarations=('retain=reading','context=reading','install=reading','commit=reading','prepare-next=reading')),workflow_dir=None,toolkit=c.toolkit);x=w._parser().parse_known_args(shlex.split(s['next_command'])[2:])[0].integration_base;print([s['status'],x==c.base,x==s['integration_head']])"`

Value at emission: At emission head `77f90a87`: `['ok', False, True]`; after this card: `['ok', True, False]`.

launch-verify with an earlier collection reaching another head — from the repository root: `python3 -c "import json,tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import LaunchVerifyTests as L;c=L('setUp');c.setUp();o='orchestrator:integration-w1';c.earlier.write_text(json.dumps({'writers':[{'owner':o}],'receipts':[{'owner':o,'final_head':c.head}],'manifest':{'workers':[{'owner':o,'role':'integration','cards':[],'owned_paths':[]}]}}));code,res,err=c.launch_verify();print([code,len(res.get('steps',[]))])"`

Value at guide time: `[0, 11]`; after this card: `[2, 0]`.

The same launch with that collection reaching the passed base — from the repository root: `python3 -c "import json,tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import LaunchVerifyTests as L;c=L('setUp');c.setUp();o='orchestrator:integration-w1';c.earlier.write_text(json.dumps({'writers':[{'owner':o}],'receipts':[{'owner':o,'final_head':c.base}],'manifest':{'workers':[{'owner':o,'role':'integration','cards':[],'owned_paths':[]}]}}));code,res,err=c.launch_verify();print([code,len(res.get('steps',[]))])"`

Value at guide time: `[0, 11]`; after this card: unchanged.

#### What to do

1. The final handover prints `--integration-base {base}`, the run's declared base, and its trailing note says that with `--collection` the base is the head the last of them reaches.
2. `launch_verify`, before any step, reads each `--collection`'s integration receipt (the manifest entry with role `integration`, matched to its receipt by owner), takes the head that descends from all the others (refusing a fork), and refuses `WAVE_DRIVER_VERIFY: --integration-base X is not H, the head the last --collection reaches` when they differ; a collection with no integration receipt skips the check.
3. Tests: the final handover's base is the declared base (read with `parse_known_args`); launch-verify refuses a mismatched base with exit 2 and no steps, accepts the matching base, and refuses forked collections; a real-tool single wave with an integration commit, a ledger row and a report admits the printed base through `generate_round` and `admitted_probe`.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then. Keep the fixtures the readings import from `tests/test_wave_driver.py` (`LAUNCHABLE_GUIDE`, `GUIDE_PATH`, `GitFixture`, `CloseRoundTests`, `LaunchVerifyTests`, `NativeRecordRetentionTests`) and the stub toolkit's capture and honouring behaviour. Keep `_workflow_final_reply` as it is: another card calls it.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-07's reading prints `['ok', True, False]` at the round's result commit.
- [ ] The mismatched-collection reading prints `[2, 0]` and its control prints `[0, 11]` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the mismatched-base refusal test fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A repair round's earlier waves belong to the previous round, so the declared-base rule applies.
- A commit between two earlier waves cannot be covered by any base; it rides the next integration commit or an `--integration-path` declaration.

#### Test scenarios
- **Unit:** the printed base and the launch-verify guard.
- **Integration:** a real-tool single wave admitted at the printed base.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-6: launch-verify binds every guide source

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-08`
**Severity/Priority:** medium
**Workstream:** A — Delegated and mixed wave close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 228.2 s (background it, then block once); seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

`SOURCE_LINE` and `*SOURCE_LINE.findall(guide_text)[:1]` keep only the first backticked span of the first `**Source:**` line anywhere in the guide: an unbackticked header drops the source report (or picks a card's `path#ID`, which `context_packet._safe_path` refuses), and a multi-source header keeps one path. The progress reader `_entries(_first_fields(guide_text).get("Source") or "")` in `tools/round_close.py` reads the first reader-visible header with backticked or comma-separated entries.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-08` — From the repository root: `python3 -c "import json,subprocess,tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import LaunchVerifyTests as L,GUIDE_PATH as P;c=L('setUp');c.setUp();g=lambda *a:subprocess.run(['git','-C',str(c.root),*a],check=True,capture_output=True,text=True).stdout.strip();q=c.root/P;q.write_text(q.read_text().replace('**Start profile:**','**Source:** docs/audits/a.md, docs/audits/b.md'+chr(10)+'**Start profile:**',1));(c.root/'docs/audits').mkdir(parents=True);[(c.root/'docs/audits'/n).write_text('# r') for n in ('a.md','b.md')];g('add','-A');g('commit','-qm','sources');c.head=g('rev-parse','HEAD');c.launch_verify();print(json.loads((c.out/'launch-context.json').read_text())['protected_dispatch']['source_paths'][2:])"`

Value at emission: At emission head `77f90a87`: `[]`; after this card: `['docs/audits/a.md', 'docs/audits/b.md']`.

The same header with backticked paths — from the repository root: `python3 -c "import json,subprocess,tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import LaunchVerifyTests as L,GUIDE_PATH as P;c=L('setUp');c.setUp();g=lambda *a:subprocess.run(['git','-C',str(c.root),*a],check=True,capture_output=True,text=True).stdout.strip();q=c.root/P;q.write_text(q.read_text().replace('**Start profile:**','**Source:** '+chr(96)+'docs/audits/a.md'+chr(96)+', '+chr(96)+'docs/audits/b.md'+chr(96)+chr(10)+'**Start profile:**',1));(c.root/'docs/audits').mkdir(parents=True);[(c.root/'docs/audits'/n).write_text('# r') for n in ('a.md','b.md')];g('add','-A');g('commit','-qm','sources');c.head=g('rev-parse','HEAD');c.launch_verify();print(json.loads((c.out/'launch-context.json').read_text())['protected_dispatch']['source_paths'][2:])"`

Value at guide time: `['docs/audits/a.md']`; after this card: `['docs/audits/a.md', 'docs/audits/b.md']`.

#### What to do

1. Add `guide_source_paths(guide)`: each entry of `round_close._entries(round_close._first_fields(guide).get("Source") or "")`, `#…` suffix stripped, kept when it matches a `.md` path without spaces or backticks, in order, deduplicated, minus the guide and the report. `launch_verify` uses all of them; delete `SOURCE_LINE`. Do not edit `tools/round_close.py`.
2. Tests: a plain two-path header binds both; a backticked multi-path header binds all; a prose Source adds nothing; an `#OP-01` suffix is stripped; the fixture guide with no Source keeps its envelope unchanged.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then. Keep the fixtures the readings import from `tests/test_wave_driver.py` (`LAUNCHABLE_GUIDE`, `GUIDE_PATH`, `GitFixture`, `CloseRoundTests`, `LaunchVerifyTests`, `NativeRecordRetentionTests`) and the stub toolkit's capture and honouring behaviour. Keep `_workflow_final_reply` as it is: another card calls it.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-08's reading prints `['docs/audits/a.md', 'docs/audits/b.md']` at the round's result commit.
- [ ] The backticked-header reading prints `['docs/audits/a.md', 'docs/audits/b.md']` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the plain-header test fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A source missing at `--head` makes the payload refuse, which fails closed.
- A replan guide whose Source is a verification report is unchanged.

#### Test scenarios
- **Unit:** `guide_source_paths` over header shapes.
- **Integration:** the launch context's `source_paths` for a plain and a backticked header.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-7: prepare's free-disk check counts what a declared install materializes

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-09`
**Severity/Priority:** medium
**Workstream:** A — Delegated and mixed wave close
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_wave_driver` 228.2 s (background it, then block once); seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

The check compares `len(agents) * _tree_bytes(root, base)` with `shutil.disk_usage(root).free`. A declared `--install-command` is copied into every brief's `## Workspace setup` and runs in each native and delegated worktree (the delegated launcher stage excepted), materializing gitignored dependencies there; `--codex-writable-root` only adds a shared cache outside the worktrees. `tests/test_wave_driver.py` pins the exact refusal message without an install command.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-09` — From the repository root: `python3 -c "import subprocess;from pathlib import Path;from types import SimpleNamespace;from unittest import mock;import tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import GitFixture as F,GUIDE_PATH as P;f=F('setUp');f.setUp();g=lambda *a:subprocess.run(['git','-C',str(f.root),*a],check=True,capture_output=True,text=True).stdout.strip();(f.root/'.gitignore').write_text('vendor/');(f.root/'vendor').mkdir();(f.root/'vendor/dep.bin').write_bytes(bytes(100000));g('add','.gitignore');g('commit','-qm','ignore vendor');b=g('rev-parse','HEAD');n=2*w._tree_bytes(f.root,b)+100000;mock.patch.object(w.shutil,'disk_usage',return_value=SimpleNamespace(free=n)).start();ok='admitted';cmd='composer install';exec('try:\n w.prepare(root=f.root,guide=Path(P),wave=1,base=b,records_root=f.records_root,run_id=ok,execution_budget=f.budget,claude_catalogue=f.claude_catalogue,install_command=cmd);v=ok\nexcept w.WaveDriverError as e:\n v=str(e).partition(chr(58))[0]');print(v)"` — proxy: the WaveDriverError text before its first colon (the refusal code); negative control: `install_command=None` -> `admitted` (executed at the emission head)

Value at emission: At emission head `77f90a87`: `admitted`; after this card: `WAVE_DRIVER_WORKTREE_DISK_SPACE`.

The same prepare with no install command — from the repository root: `python3 -c "import subprocess;from pathlib import Path;from types import SimpleNamespace;from unittest import mock;import tools.wave_driver as w;assert 'tools/wave_driver.py' in w.__file__;from tests.test_wave_driver import GitFixture as F,GUIDE_PATH as P;f=F('setUp');f.setUp();g=lambda *a:subprocess.run(['git','-C',str(f.root),*a],check=True,capture_output=True,text=True).stdout.strip();(f.root/'.gitignore').write_text('vendor/');(f.root/'vendor').mkdir();(f.root/'vendor/dep.bin').write_bytes(bytes(100000));g('add','.gitignore');g('commit','-qm','ignore vendor');b=g('rev-parse','HEAD');n=2*w._tree_bytes(f.root,b)+100000;mock.patch.object(w.shutil,'disk_usage',return_value=SimpleNamespace(free=n)).start();ok='admitted';cmd=None;exec('try:\n w.prepare(root=f.root,guide=Path(P),wave=1,base=b,records_root=f.records_root,run_id=ok,execution_budget=f.budget,claude_catalogue=f.claude_catalogue,install_command=cmd);v=ok\nexcept w.WaveDriverError as e:\n v=str(e).partition(chr(58))[0]');print(v)"` — proxy: the WaveDriverError text before its first colon; negative control: OP-09's reading after this card -> `WAVE_DRIVER_WORKTREE_DISK_SPACE`

Value at guide time: `admitted`; after this card: unchanged.

#### What to do

1. Add `_ignored_bytes(root)`: the sum of the regular-file sizes `git ls-files --others --ignored --exclude-standard -z` lists in the primary checkout, skipping entries ending in `/` (nested repositories and worktrees) and symlinks.
2. When an install command is declared (not `None`, `""` or `"none"`), the bytes per worktree are the tracked bytes plus `_ignored_bytes(root)`, and the refusal names both figures; without one the message stays byte-identical.
3. Tests: an install command over an ignored `vendor/` refuses and names both figures; enough free space admits it; `--install-command none` or none counts no ignored bytes and keeps the pinned message; a nested worktree under an ignored directory and a symlink are not counted.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then. Keep the fixtures the readings import from `tests/test_wave_driver.py` (`LAUNCHABLE_GUIDE`, `GUIDE_PATH`, `GitFixture`, `CloseRoundTests`, `LaunchVerifyTests`, `NativeRecordRetentionTests`) and the stub toolkit's capture and honouring behaviour. Keep `_workflow_final_reply` as it is: another card calls it.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-09's reading prints `WAVE_DRIVER_WORKTREE_DISK_SPACE` at the round's result commit.
- [ ] The no-install reading prints `admitted` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the ignored-`vendor/` refusal test fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A primary checkout that never ran the install adds nothing.
- Ignored caches and logs are counted, which over-estimates on a nearly full disk.

#### Test scenarios
- **Unit:** `_ignored_bytes` over ignored files, nested worktrees and symlinks.
- **Integration:** `prepare` with and without an install command under a mocked free-space figure.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-8: The integration boundary admits the `docs/plumbrule` lifecycle directories

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-10`
**Severity/Priority:** medium
**Workstream:** B — Evidence and native capture
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_round_evidence` 267.1 s (background it, then block once); seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

`tools/round_evidence.py` `INTEGRATION_BOUNDARY` lists `docs/audits/`, `docs/cycle-state/` and `docs/impl-guides/`; `integration_boundary()` unions it into an integration writer's admitted paths and `generate_round` refuses every other path that writer changed (`writer '<owner>' changed outside guide ownership`). The toolkit's artifact roots also include `docs/plumbrule/audits/` and `docs/plumbrule/impl-guides/` (`references/finding_guard.py` `ARTIFACT_ROOTS`), with a cycle-state root beside each, so a consumer whose lifecycle lives under `docs/plumbrule/` is refused for its own report and decision registers (E-02 of `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md`). `docs/plumbrule/README.md` is not a lifecycle path, so the boundary must not take `docs/plumbrule/` itself, which `LIFECYCLE_ROOTS` lists.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-10` — From the repository root: `python3 -c "import sys;sys.path.insert(0,'.');import tools.round_evidence as e;assert 'tools/round_evidence.py' in e.__file__;print(e.outside_ownership(e.integration_boundary({}),['docs/plumbrule/impl-guides/r.md','docs/plumbrule/audits/d.md','docs/plumbrule/cycle-state/d.md','docs/plumbrule/README.md','docs/plumbrule/specs/s.md','docs/README.md','docs/impl-guides/r.md']))"`

Value at emission: At emission head `77f90a87`: `['docs/plumbrule/impl-guides/r.md', 'docs/plumbrule/audits/d.md', 'docs/plumbrule/cycle-state/d.md', 'docs/plumbrule/README.md', 'docs/plumbrule/specs/s.md', 'docs/README.md']`; after this card: `['docs/plumbrule/README.md', 'docs/plumbrule/specs/s.md', 'docs/README.md']`.

#### What to do

1. In `tools/round_evidence.py`, add `docs/plumbrule/audits/`, `docs/plumbrule/cycle-state/` and `docs/plumbrule/impl-guides/` to `INTEGRATION_BOUNDARY`, never `docs/plumbrule/`, and extend the comment above it: the same three directories under either artifact root. Leave `LIFECYCLE_ROOTS` unchanged.
2. In `references/review-lifecycle.md`, apply `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/consumer-gaps-20261014/drafts/review-lifecycle.patch` (validated against the guide's base with `git apply --check`): the boundary's source 2 names the three directories under `docs/` or `docs/plumbrule/` (the paragraph below it requires a widening to be stated there), in a same-length rewrite.
3. In `tests/test_round_evidence.py`, update the exact-set pin of the boundary and add: an integration commit writing `docs/plumbrule/impl-guides/<guide>-impl-report-<stamp>.md` and `docs/plumbrule/audits/operator-decisions-<stamp>.md` is admitted with no `--integration-path`; the same commit writing `docs/plumbrule/README.md` refuses with the exact `writer '…' changed outside guide ownership: ['docs/plumbrule/README.md']`; `set(finding_guard.ARTIFACT_ROOTS) <= set(INTEGRATION_BOUNDARY)` and `"docs/plumbrule/" not in INTEGRATION_BOUNDARY`.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `references/review-lifecycle.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-10's reading prints `['docs/plumbrule/README.md', 'docs/plumbrule/specs/s.md', 'docs/README.md']` at the round's result commit.
- [ ] `wc -c < references/review-lifecycle.md` prints `45240` at the round's result commit, as at the guide's base.
- [ ] The new `tests/test_round_evidence.py` tests pass at the round's result commit, and the one admitting the `docs/plumbrule` records fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- `docs/plumbrule/` alone, `docs/plumbrule/README.md` and `docs/plumbrule/specs/*` stay refused.
- An `--integration-path` declaration keeps working, and a now-redundant one stays recorded.
- `context_rerecord_targets()` is unchanged.

#### Test scenarios
- **Unit:** the boundary set, and `outside_ownership` over both roots.
- **Integration:** `generate_round` over a two-commit fixture whose integration commit writes `docs/plumbrule` records.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-9: A native writer's capture reads the transcript's final reply

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-11`, `docs/impl-guides/operator-findings-20261014-1405-transcript-retain-impl-guide-20261014-1438-verify-report-20261014-1603.md#IV-01`
**Severity/Priority:** medium
**Workstream:** B — Evidence and native capture
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_protected_runtime_record` 26.3 s, `tests.test_round_evidence` 267.1 s (background it, then block once); seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

`tools/protected_runtime_record.py` `_claude_transcript_writers` takes `records[-1]` and decides the terminal state with `_claude_returned(last)`, the last-row rule 16.1.2 removed from `tools/wave_driver.py`, whose `_workflow_final_reply` selects the last `assistant` or `user` row instead. The harness appends `attachment` rows of type `prompt_snapshot` after a final reply, so a completed native writer whose transcript ends that way captures as `blocked` (`docs/impl-guides/operator-findings-20261014-1405-transcript-retain-impl-guide-20261014-1438-verify-report-20261014-1603.md#IV-01`). A module-level import of `tools.wave_driver` here would cycle (`tools/wave_driver.py` → `tools/tier_honouring.py` → this module); a function-level import is safe, as this module already does for `tools.round_evidence`.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-11` — From the repository root: `python3 -c "import json,sys,tempfile,pathlib;sys.path.insert(0,'.');import tools.protected_runtime_record as m;assert 'tools/protected_runtime_record.py' in m.__file__;A=m.ClaudeNativeRecordAdapter;d=pathlib.Path(tempfile.mkdtemp());b={'agentId':'a1','sessionId':'s1'};u={**b,'type':'user','timestamp':'2026-10-14T10:00:00.000Z','message':{'content':'task'}};r={**b,'type':'assistant','timestamp':'2026-10-14T10:00:05.000Z','message':{'stop_reason':'end_turn','content':[{'type':'text','text':'done'}]}};s={**b,'type':'attachment','timestamp':'2026-10-14T10:00:05.024Z','attachment':{'type':'prompt_snapshot'}};v={**u,'timestamp':'2026-10-14T10:00:06.000Z'};w=lambda n,rows:(d.joinpath(n).write_text(''.join(json.dumps(x)+chr(10) for x in rows)),[(x['owner'],x['joined_at'],x['terminal_state']) for x in A().read_writers(d/n)['writers']])[1];print(w('reply.jsonl',[u,r]),w('snapshot.jsonl',[u,r,s]),w('user.jsonl',[u,r,s,v]))"`

Value at emission: At emission head `77f90a87`: `[('a1', '2026-10-14T10:00:00.000Z', 'complete')] [('a1', '2026-10-14T10:00:00.000Z', 'blocked')] [('a1', '2026-10-14T10:00:00.000Z', 'blocked')]`; after this card: `[('a1', '2026-10-14T10:00:00.000Z', 'complete')] [('a1', '2026-10-14T10:00:00.000Z', 'complete')] [('a1', '2026-10-14T10:00:00.000Z', 'blocked')]`.

`docs/impl-guides/operator-findings-20261014-1405-transcript-retain-impl-guide-20261014-1438-verify-report-20261014-1603.md#IV-01` — its own `Read how` in that report's `## Expected effects`, run verbatim from the repository root.

Value at guide time: `complete blocked`; after this card: `complete complete`.

#### What to do

1. In `tools/protected_runtime_record.py` `_claude_transcript_writers`, keep the owner and join time it reads now and decide the terminal state from `tools.wave_driver._workflow_final_reply(records)`, imported inside the function: `complete` only when that final reply exists and `_claude_returned` admits it. Update the docstring.
2. In `references/runtime-execution.md`, apply `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/consumer-gaps-20261014/drafts/runtime-execution.patch` (validated against the guide's base with `git apply --check`): the Claude Code row of the runtime record map makes the last non-`attachment` record the terminal evidence, in a same-length rewrite.
3. In `tests/test_protected_runtime_record.py`: a trailing `prompt_snapshot` row reads complete with the same owner and join time; reply, attachment, user reads blocked; a `tool_use` stop followed by an attachment reads blocked; a reply without a text block followed by an attachment reads blocked. In `tests/test_round_evidence.py`: `capture(..., runtime="claude-code")` over such a transcript records `terminal_state` `complete`.
4. Do not edit `tools/wave_driver.py`; `_workflow_final_reply` keeps its name and behaviour.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/protected_runtime_record.py`, `tests/test_protected_runtime_record.py`, `references/runtime-execution.md`, `tests/test_round_evidence.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-11's reading prints `[('a1', '2026-10-14T10:00:00.000Z', 'complete')] [('a1', '2026-10-14T10:00:00.000Z', 'complete')] [('a1', '2026-10-14T10:00:00.000Z', 'blocked')]` at the round's result commit.
- [ ] `docs/impl-guides/operator-findings-20261014-1405-transcript-retain-impl-guide-20261014-1438-verify-report-20261014-1603.md#IV-01`'s own `Read how` prints `complete complete` at the round's result commit.
- [ ] `wc -c < references/runtime-execution.md` prints `85566` at the round's result commit, as at the guide's base.
- [ ] The new tests pass at the round's result commit, and the trailing-`prompt_snapshot` one fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Several trailing attachment rows read complete; a trailing user row, with or without attachments after it, reads blocked.
- No `user` or `assistant` row gives no final reply and reads blocked; a last row without `agentId` gives no writer row, as today.
- Explicit terminal markers from `_native_writers` still win.

#### Test scenarios
- **Unit:** `ClaudeNativeRecordAdapter.read_writers` over the four transcript shapes.
- **Integration:** `round_evidence.capture` with `runtime="claude-code"` over a transcript ending with a `prompt_snapshot` row.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-10: The terminal owner's references state its grant, and `read-source` refuses a repeated binding option

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-12`, `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-13`, `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-01`, `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-02`
**Severity/Priority:** medium
**Workstream:** B — Evidence and native capture
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_context_packet` 36.2 s; seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

Since `13caa70f` a Claude terminal owner's argv preapproves the launch-bound `context_packet.py read-source` reads beside the three bootstrap commands (`tools/terminal_owner.py` `_claude_argv`, `_validate_bootstrap`), yet `references/prototype-delivery-phase-machine.md` (`### Public terminal-owner driver`, the Claude paragraph) still says only the bootstrap commands are preapproved and collection rejects any other Bash command, and `references/full-measurements.md` (`**Claude CLI terminal owner**`) lists only the bootstrap commands (`docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-01`). Separately, `read-source` keeps the last of a repeated `--context`, `--payload-binding`, `--source` or `--selector` (argparse `store`), so a call the grant admits can run against another launch context (`docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-02`); collection refuses such a return. Both IVs were planned by `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218-impl-guide-20261012-2234.md#IMPL-1`, which never ran; this card supersedes it for both.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-12` — From the repository root: `python3 -c 'import pathlib as p; n=lambda f: " ".join(p.Path(f).read_text().split()); d=n("references/prototype-delivery-phase-machine.md"); m=n("references/full-measurements.md"); print({"driver_only_bootstrap_preapproved": "Only those bootstrap commands are preapproved" in d, "driver_rejects_every_non_bootstrap_bash": "rejects any Bash command outside the exact bootstrap set." in d, "measurements_tools_bootstrap_only": "and its read-only bootstrap commands, so it reads" in m})'` (run from the repository root) — proxy: substring presence of the three stale sentences in whitespace-normalised text; negative control: both paths replaced by `references/original-read-on-demand.md` → {'driver_only_bootstrap_preapproved': False, 'driver_rejects_every_non_bootstrap_bash': False, 'measurements_tools_bootstrap_only': False}

Value at emission: At emission head `77f90a87`: `{'driver_only_bootstrap_preapproved': True, 'driver_rejects_every_non_bootstrap_bash': True, 'measurements_tools_bootstrap_only': True}`; after this card: all three keys `False`.

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-13` — From the repository root: `python3 -c 'import subprocess, sys; own="/nonexistent/own/context.json"; other="/nonexistent/other/context.json"; r=subprocess.run([sys.executable, "tools/context_packet.py", "read-source", "--context", own, "--payload-binding", "/nonexistent/own/binding.json", "--source", "docs/audits/a.md", "--selector", "OP-01", "--context", other, "--payload-binding", "/nonexistent/other/binding.json"], capture_output=True, text=True); seen=r.stdout + r.stderr; print({"exit": r.returncode, "reads_other_context": "No such file or directory: " + repr(other) in seen, "reads_own_context": "No such file or directory: " + repr(own) in seen})'` (run from the repository root) — proxy: substring match of the reader's own file-not-found refusal naming each context path; negative control: the same invocation without the trailing `--context` and `--payload-binding` → {'exit': 2, 'reads_other_context': False, 'reads_own_context': True}; unreached: {exit}

Value at emission: At emission head `77f90a87`: `{'exit': 2, 'reads_other_context': True, 'reads_own_context': False}`; after this card: `{'exit': 2, 'reads_other_context': False, 'reads_own_context': False}`.

#### What to do

1. In `references/prototype-delivery-phase-machine.md`, the Claude terminal-owner paragraph states the grant — the three bootstrap commands plus the launch-bound `context_packet.py read-source` invocation, with each bound `--source` and an optional `--selector` collection checks against the ID-or-quoted-heading grammar — and that collection rejects any other Bash command, in a same-length rewrite of those sentences. The Codex route and retained v1 Claude contexts are unchanged.
2. In `references/full-measurements.md`, `**Claude CLI terminal owner**` lists `Read`, `Glob`, `Grep`, its read-only bootstrap commands and its launch-bound `read-source` reads.
3. In `tools/context_packet.py`, `read-source` refuses a repeated `--context`, `--payload-binding`, `--source` or `--selector` before it opens any file (an argparse error naming the option, exit 2).
4. In `tests/test_context_packet.py`: a trailing override of each binding option is refused before any file opens; a single-occurrence call still reads its source.
5. Read `tools/terminal_owner.py` `_claude_argv` and `_validate_bootstrap` to state the grant; do not change them.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/context_packet.py`, `tests/test_context_packet.py`, `references/prototype-delivery-phase-machine.md`, `references/full-measurements.md`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-12's reading prints `{'driver_only_bootstrap_preapproved': False, 'driver_rejects_every_non_bootstrap_bash': False, 'measurements_tools_bootstrap_only': False}` at the round's result commit.
- [ ] OP-13's reading prints `{'exit': 2, 'reads_other_context': False, 'reads_own_context': False}` at the round's result commit.
- [ ] `wc -c < references/prototype-delivery-phase-machine.md` prints `56328` at the round's result commit, as at the guide's base.
- [ ] The new `tests/test_context_packet.py` tests pass at the round's result commit, and the trailing-override one fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Repeating an option with the same value is still a repetition and is refused.
- The Codex terminal route and retained v1 contexts keep their own statements.

#### Test scenarios
- **Unit:** argparse refusal of each repeated binding option.
- **Integration:** a launch-shaped `read-source` call with an ID selector still reads its bound source.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-11: Every new IV declares its trigger and reachability, and triage proposes `rejected` for the unreachable

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-17`
**Severity/Priority:** medium
**Workstream:** C — IV reachability
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** `tests/test_falsifiable_card_contract.py`
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_falsifiable_card_contract` 19.9 s, `tests.test_report_content_contract` 412.0 s and `tests.test_report_content_contract_2` 488.3 s (both pin impl-guide's item 6; background them, then block once); seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

An `IV-nn` row states severity but not whether production input can reach the defect. The operator chose D1-B (`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md`, E-01): the verifier declares each IV's trigger and reachability, a reader enforces it on new verification reports, and impl-guide's triage proposes `rejected` by default for an IV production cannot reach. The declaration goes at the end of the Problem cell because five positional readers require exactly seven cells (`tools/reader_adjudications.py`, `tools/reader_dependencies.py`), so a new column would let an eight-cell `Probe defect` row escape reader-adjudication enforcement. `tests/test_falsifiable_card_contract.py` already runs in the verification role's staged gates (`references/finding_guard.py` `_ROLE_GATES`), so a staged-artifact class there reads exactly the report being committed; 419 committed IV rows in 101 reports carry no clause, so the rule is prospective. A `rejected` row is refused for a finding an active card plans (`docs/audits/operator-decisions-20261014-1730.md`), so the default proposes nothing for such an IV and names its planning card.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-17` — From the repository root: `python3 -c "import sys,importlib,pathlib;sys.path.insert(0,'.');import tools.lifecycle_gate_dispatch as d;C=d.GATE_COMMANDS;ms=[m for g in d._GUARD_MODULE._ROLE_GATES[d.StagedRole.VERIFICATION] if C[g].argv[2:3]==('unittest',) for m in C[g].argv[3:]];fs=[importlib.import_module(m).iv_reach_defects for m in ms if hasattr(importlib.import_module(m),'iv_reach_defects')];t=importlib.import_module('tests.contract_support').markdown_blocks(pathlib.Path('impl-verify/SKILL.md'));P=chr(124);row=lambda *c:P+P.join(c)+P;tab=lambda p:chr(10).join(['## Findings',row('ID','Type','Severity','Source','Location','Problem','Recommendation'),row(*['---']*7),row('IV-01','Guard gap','low','holistic','x',p,'r'),'']);print(len(fs),*[n for f in fs for n in (sum(len(f(b)) for b in t),len(f(tab('p'))),len(f(tab('p. Reach: synthetic; trigger: a forged flag; evidence: collection refuses it'))))])"`

Value at emission: At emission head `77f90a87`: `0`; after this card: `1 0 1 0`.

impl-guide's default — from the repository root: `python3 -c "import sys,pathlib;sys.path.insert(0,'.');import tests.test_report_content_contract as c;t=pathlib.Path('impl-guide/SKILL.md').read_text(encoding='utf-8');a=c.IMPL_GUIDE_STEP_ONE.search(t).end();z=c.IMPL_GUIDE_STEP_TWO.search(t).start();(i,)=c.IMPL_GUIDE_TRIAGE_ITEM_SIX.finditer(t[a:z]);s={k.content for x in c.TABLE_MARKDOWN.parse(i.group(0)) if x.type=='inline' for k in x.children if k.type=='code_inline'};print(sorted({'Reach:','synthetic','none','rejected'}-s))"` — proxy: the inline code spans of `impl-guide/SKILL.md`'s Step 1 item 6; negative control: Step 1 item 7 of the same file -> `['Reach:', 'none', 'rejected', 'synthetic']`

Value at guide time: `['Reach:', 'none', 'rejected', 'synthetic']`; after this card: `[]`.

#### What to do

1. In `impl-verify/SKILL.md`, apply `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/consumer-gaps-20261014/drafts/impl-verify.patch` (validated against the guide's base with `git apply --check`): the sentence after the IV template defines `Reach: {class}; trigger: {input}; evidence: {source}` and the four classes (`production` seen live; `reachable` live input exists, defect unseen; `synthetic` only built or misbehaving-agent input, or a fail-closed refusal; `none` no runtime effect, never text an agent or tool acts on), each of the three template rows carries a clause, and two trims plus one deleted duplicate pay for it (net +247 B, so `start-impl` stays the delivery family's largest invocation).
2. In `impl-guide/SKILL.md`, apply `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/consumer-gaps-20261014/drafts/impl-guide.patch` (validated against the guide's base with `git apply --check`): Step 1 item 6 proposes `rejected` by default, the declared trigger as `Revisit when`, for an IV whose `Reach:` is `synthetic` or `none`, and neither proposal reaches a finding an active card plans (net +104 B; the file must stay at or under the 48,000 B target, which `tools/skill_payload_budget.py` enforces).
3. In `tests/test_falsifiable_card_contract.py`, add `IV_REACH_CLASSES`, `IV_REACH_REJECTED_BY_DEFAULT`, `iv_problem_cells`, `iv_reach_declaration_defect` and `iv_reach_defects`, mirroring `finding_guard._parse_findings` (the guard's own visible-line and header model, IV rows only, Problem read by header name), with the six defects: no clause, unknown class, empty or placeholder trigger, empty or placeholder evidence, two clauses, no Problem column. The validated prototype is `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/consumer-gaps-20261014/drafts/reach_proto.py`.
4. Add `IvReachDeclaresItselfTests` (synthetic and mutation tests at `WHOLE_TREE_SCOPE`; the live template at `STAGED_ARTIFACT_SCOPE`, asserting with `assertEqual` on reader output) and `StagedIvReachTests` at `STAGED_ARTIFACT_SCOPE`, whose subject is `staged_subject_paths()` filtered to `.md` under the four artifact roots and read from `artifact_target_root()`; it skips when no subject is bound, passes a report with no IV rows, and never raises on a guide or implementation report. The item-6 pin and the class-vocabulary pin declare `@assertion_subject(PROSE_CONTRACT_SUBJECT)`. Keep `load_tests = gate_scope_load_tests()`.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `impl-verify/SKILL.md`, `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] OP-17's reading prints `1 0 1 0` at the round's result commit.
- [ ] impl-guide's default reading prints `[]` at the round's result commit.
- [ ] `python3 tools/skill_payload_budget.py` exits 0 and `wc -c < impl-guide/SKILL.md` prints `47848` at the round's result commit; `wc -c < impl-verify/SKILL.md` prints `45966`.
- [ ] The staged class refuses a staged verification-shaped report with one undeclared IV and admits it once the clause is added: in a `git clone --shared` scratch checkout of the result commit, `LIFECYCLE_GATE_SCOPE=staged-artifact LIFECYCLE_GATE_STAGED_PATHS='["<path>"]' LIFECYCLE_GATE_TARGET_ROOT=<clone> python3 -m unittest tests.test_falsifiable_card_contract` exits non-zero naming the IV, then 0.
- [ ] The new tests pass at the round's result commit, and the undeclared-row test fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A downgrade IV owes the clause too; a red existing test is `production`.
- Carried IVs live in `## Carried target IVs` and are never read; a legacy IV without a class gets ordinary triage.
- A pre-admission-blocked report has no IV rows and passes; a literal pipe in the clause must be written `&#124;`.
- The phrase "carried from `…#IV-nn`" must not appear in the evidence: it is the guard's carried-identity declaration.

#### Test scenarios
- **Unit:** the six defects on synthetic tables, HTML-commented and struck-through clauses, CR/OP/EFF rows ignored.
- **Integration:** the staged class over a bound subject in a temporary repository, and the wiring of the falsifiability reader into the verification role.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-12: `report-route` records its model evidence's stale time and refuses too short a window

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-14`
**Severity/Priority:** medium
**Workstream:** D — Signer route and integrator brief
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_claude_models` 1.8 s, `tests.test_implementation_authorship` 42.1 s; seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

`round_close.py report-route` is the only production caller of `implementation_authorship.resolve_route`, which resolves a Claude signer route from catalogue evidence (`tools/claude_models.py` `capture`, `expires_at`) and returns a record report-route prints. `report-author` then judges the signer's launch instant against that evidence's `staleAt`, so a resolution with little time left fails only after the whole signer run (E-02 of `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md`: 184 s left, launched 231 s later). The other two delayed-launch resolvers already refuse before launch (`tools/wave_driver.py` `modelEvidenceExpiresAt`, `tools/workflow_codex.py`).

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-14` — From the repository root: `python3 -c "import json,sys,time,subprocess,tempfile,pathlib;sys.path.insert(0,'.');import tools.implementation_authorship as a;assert 'tools/implementation_authorship.py' in a.__file__;from tests.claude_model_fixture import cache;d=pathlib.Path(tempfile.mkdtemp());n=time.time()*1000;w=lambda s:(d.joinpath(f'{s}.json').write_text(json.dumps({**cache(now=n),'staleAt':n+s*1000})),subprocess.run([sys.executable,'tools/round_close.py','report-route','--role','signer','--runtime','claude-code','--catalogue',str(d/f'{s}.json')],capture_output=True,text=True))[1];print([(x.returncode,'CLAUDE_CATALOGUE_EXPIRING' in x.stderr,'model_evidence_seconds_left' in (json.loads(x.stdout) if x.returncode==0 else {})) for x in (w(184),w(3000))])"` — proxy: the code `CLAUDE_CATALOGUE_EXPIRING` as a substring of `report-route`'s stderr; negative control: the 3000 s catalogue -> no `CLAUDE_CATALOGUE_EXPIRING` (executed at the emission head: `(0, False, False)`)

Value at emission: At emission head `77f90a87`: `[(0, False, False), (0, False, False)]`; after this card: `[(1, True, False), (0, False, True)]`.

#### What to do

1. In `tools/claude_models.py`, add `LAUNCH_MARGIN_SECONDS = 600`, `validity(evidence)` returning the evidence's stale time (RFC 3339, UTC) and the whole seconds from `evidence["resolved_at"]` to `expires_at(evidence)`, and `require_launch_margin(evidence)`, which raises `ModelRefusal("CLAUDE_CATALOGUE_EXPIRING: model evidence is stale at <time>, <N> s after resolution, under the 600 s launch margin; run `python3 tools/claude_models.py refresh`, then resolve again")` when fewer than 600 s remain (exactly 600 is admitted). Leave the CLI's output unchanged.
2. In `tools/implementation_authorship.py` `resolve_route`, for a route carrying Claude `model_evidence`, call `require_launch_margin` and add `model_evidence_stale_at` and `model_evidence_seconds_left` to the returned record. A Codex route is unchanged.
3. In the new `tests/test_report_route_launch_margin.py` (import only `tools.claude_models`, `tools.implementation_authorship` and test fixtures, never `tools.wave_driver` or `tools.round_close`): `validity` for a 3,600 s fixture evidence and for a probes evidence; the margin admits 600 s and refuses 599 s with the exact message; `python3 tools/round_close.py report-route` as a subprocess with 184 s left exits 1 with the refusal on stderr and nothing on stdout, and with 3,000 s left exits 0 with both new fields in its record; the Codex route is unchanged.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/claude_models.py`, `tools/implementation_authorship.py`, `tests/test_report_route_launch_margin.py`
- New files: `tests/test_report_route_launch_margin.py`
- Dependencies: none

#### Definition of Done
- [ ] OP-14's reading prints `[(1, True, False), (0, False, True)]` at the round's result commit.
- [ ] `tests/test_claude_models.py` and `tests/test_implementation_authorship.py` pass unchanged at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the 184 s refusal test fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Exactly 600 s is admitted; probes evidence expires at its earliest observation plus one hour.
- A route without `model_evidence` (Codex) gets no field and no refusal.

#### Test scenarios
- **Unit:** `validity` and `require_launch_margin` at 600 and 599 s.
- **Integration:** `report-route` as a subprocess against 184 s and 3,000 s catalogues.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-13: A signer's card keys are compared in card identity

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-15`
**Severity/Priority:** medium
**Workstream:** D — Signer route and integrator brief
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: `tests.test_implementation_authorship` 42.1 s; seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

`implementation_authorship.errors` compares the signer's `card_outcomes` map with `card_outcomes(subject)` key by key. The report's keys come from `finding_guard`, which folds `docs/plumbrule/impl-guides/…` refs to `docs/impl-guides/…` (`_canonical_artifact_path`), so a signer that keys its decisions by the real `docs/plumbrule` path is refused `REPORT_UNSIGNED_CARD_OUTCOME` although every outcome matches (E-02 of `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md`). The parse path `card_outcomes` uses is not the cause: every path folds the same way.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-15` — From the repository root: `python3 -c "import sys,tempfile,pathlib;sys.path.insert(0,'.');import tools.implementation_authorship as a;assert 'tools/implementation_authorship.py' in a.__file__;from tests.test_implementation_authorship import REPORT;from tests.report_authorship_fixture import author;d=pathlib.Path(tempfile.mkdtemp());t=REPORT.replace('docs/impl-guides/','docs/plumbrule/impl-guides/');s=author(d,'signer');h=a.content_digest(t);e=lambda k:a.errors(a.embed(t,{'schema':a.SCHEMA,'signer':s,'decisions':{'signer_run_id':s['launch_receipt']['no_history_run_id'],'report_sha256':h,'card_outcomes':k},'admission':{'head':'a'*40,'preflight':0,'finding_guard':0,'report_sha256':h}}));print([e({'docs/plumbrule/impl-guides/guide.md#IMPL-1':'implemented'}),e({'docs/impl-guides/guide.md#IMPL-1':'implemented'}),e({'docs/plumbrule/impl-guides/guide.md#IMPL-1':'failed'})])"`

Value at emission: At emission head `77f90a87`: `[['REPORT_UNSIGNED_CARD_OUTCOME: signer did not record every card outcome'], [], ['REPORT_UNSIGNED_CARD_OUTCOME: signer did not record every card outcome']]`; after this card: `[[], [], ['REPORT_UNSIGNED_CARD_OUTCOME: signer did not record every card outcome']]`.

#### What to do

1. In `tools/implementation_authorship.py`, fold the signer's keys with the guard's own `_canonical_artifact_path` (through `tools.report_preflight._guard()`) before the comparison in `errors()`; two spellings of one card after folding refuse, and a non-mapping refuses. Signed decisions keep the signer's raw keys; `card_outcomes` keeps its signature.
2. In the new `tests/test_signer_card_keys.py` (import only `tools.implementation_authorship`, `tools.report_preflight` and test fixtures): a `docs/plumbrule` report signed with physical keys has no errors; canonical keys still pass; a physical key with a wrong outcome refuses; both spellings refuse; a non-artifact path such as `docs/plumbrule/README.md#IMPL-1` is not folded and refuses.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/implementation_authorship.py`, `tests/test_signer_card_keys.py`
- New files: `tests/test_signer_card_keys.py`
- Dependencies: none

#### Definition of Done
- [ ] OP-15's reading prints `[[], [], ['REPORT_UNSIGNED_CARD_OUTCOME: signer did not record every card outcome']]` at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the physical-key test fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- Zero-padding (`IMPL-01` against `IMPL-1`) stays strict.
- Committed reports with canonical keys still validate.

#### Test scenarios
- **Unit:** `errors()` over signed reports with physical, canonical and colliding keys.
- **Integration:** the plumbrule-rooted report through `sign()` and `errors()`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

### IMPL-14: The integrator brief names the `test` row of a card with no test of its own

**Source:** `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-16`
**Severity/Priority:** medium
**Workstream:** D — Signer route and integrator brief
**Wave:** 1
**Reasoning tier:** standard
**Test baseline:** `Ran 5186 tests in 1963.9s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `7b6ab0347374147ef1cb3fa2e71c14eca724ad13` (log SHA-256 `c37ade32611f206fa5e3a92f7ef7b46239c5d355f10f8f72bd9cc670f7964845`), the 16.1.2 release gate; the tree at the guide's base differs from it only under `docs/`. Modules: unmeasured (the new module only); seconds from the 16.1.2 release gate's own runner, retained only to size the run.

#### Context

`tools/workflow_codex.py` `stages()` renders the delegated integrator brief, which says "Include test and reading rows for every card, real exit/observation and full commit IDs.", and `_close_agent` refuses a card lacking either kind (`DELEGATED_REMEASUREMENT_REQUIRED: {card} lacks named tests/readings`). A consumer's documentation cards got only `reading` rows and its wave needed a successor run with an operator criterion (E-02 of `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md`). No test pins the brief sentence.

#### Reading at guide time

`docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#OP-16` — From the repository root: `python3 -c "import re,sys,pathlib,tempfile,types;sys.path.insert(0,'.');import tools.workflow_codex as w;assert 'tools/workflow_codex.py' in w.__file__;from tests.claude_model_fixture import evidence;N=types.SimpleNamespace;d=pathlib.Path(tempfile.mkdtemp());a=N(plan=N(assigned_tier='standard',start_profile='default',cards=('IMPL-1',)),workstream='A',label='Agent 1');s={'prefix':str(d/'codex-A'),'worktree':'/r/wt','base':'0'*40,'brief_source':'/r/b.md','guide':'g.md','interpreter':'python3','cards':['IMPL-1'],'model':'m','effort':'e','stdin':'/r/in.md'};st={x['role']:pathlib.Path(x['brief']).read_text() for x in w.stages(agent=a,spec=s,spec_path=d/'codex-A.launch.json',model_evidence=evidence(),toolkit=pathlib.Path('.').resolve())};print({r:re.findall(r'A card with no test of its own[^.]*\.',st[r]) for r in ('integrator','fix')})"` — proxy: the sentence starting "A card with no test of its own" in each rendered stage brief; negative control: the rendered fix-stage brief -> `[]` (executed at the emission head: `[]`)

Value at emission: At emission head `77f90a87`: `{'integrator': [], 'fix': []}`; after this card: the integrator list holds the sentence and the fix list stays `[]`.

#### What to do

1. In `tools/workflow_codex.py`, replace the integrator sentence "Include test and reading rows for every card, real exit/observation and full commit IDs. " with: "Every card needs at least one row of Kind `test` and one of Kind `reading`, each with its exact command, real exit and observation and full commit IDs; close refuses a card that lacks either. A card with no test of its own (a documentation or configuration card) still gets a `test` row: the existing-tests-pass command its DoD names, or else the existing tests its Test scenarios keep green, run at the card's commit. " Keep `_close_agent` unchanged.
2. In the new `tests/test_integrator_brief_rows.py`: the rendered integrator brief carries exactly that second sentence (`assertEqual` on the extracted list) and the fix and launcher briefs carry none.

Before rewording any sentence, run `grep -rn` for it under `tests/`; a sentence a test outside this card's Scope pins stays byte-identical. Never edit `CLAUDE.md`, `tests/fixtures/skill-behaviour/context-budget.json` or `tests/test_skill_behaviour.py`: the orchestrator re-records the context figures and updates `CLAUDE.md` once, at the final integration, so a `tests.test_skill_behaviour` failure naming only recorded context figures is expected until then.

#### Scope
- Files: `tools/workflow_codex.py`, `tests/test_integrator_brief_rows.py`
- New files: `tests/test_integrator_brief_rows.py`
- Dependencies: none

#### Definition of Done
- [ ] OP-16's reading prints `{'integrator': ["A card with no test of its own (a documentation or configuration card) still gets a `test` row: the existing-tests-pass command its DoD names, or else the existing tests its Test scenarios keep green, run at the card's commit."], 'fix': []}` at the round's result commit.
- [ ] `tests/test_workflow_codex.py` passes unchanged at the round's result commit.
- [ ] The new tests pass at the round's result commit, and the integrator-sentence test fails against the code at the guide's base.
- [ ] The corpus sweeps the gate commands declare pass at the round's result commit: `tests.test_finding_guard`, `tests.test_falsifiable_card_contract`, `tests.test_goal_loop_contract`, `tests.test_lightweight_contract`, `tests.test_report_content_contract`, `tests.test_report_content_contract_2`, `tests.test_review_cycle_change_brief_contract`, `tests.test_runtime_execution_contract` and `tests.test_gate_reader_scope_contract` (derived from the live census of `GATE_COMMANDS` modules declaring `corpus-sweep` tests).
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- The brief digest changes, so a delegated run prepared before this change and resumed after it refuses `DELEGATED_RESUME_ROUTE`; such a run needs a successor run (a release-note line, not a card change).
- A measure-only card still needs both kinds plus its `measure-only` row.

#### Test scenarios
- **Unit:** the rendered stage briefs.
- **Integration:** the unchanged admission through `tests/test_workflow_codex.py`.

#### Dependencies
- Blocked by: none
- Blocks: nothing

## Execution plan

Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt. Each agent owns its listed files, and no agent line carries a tier range. Every agent runs natively on Claude.

### Guide execution wave 1 (parallel)
- **Agent 1 — Workstream A: Delegated and mixed wave close** — IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py` — complexity: L — reasoning: standard
- **Agent 2 — Workstream B: Evidence and native capture** — IMPL-8, IMPL-9, IMPL-10 — files: `tools/round_evidence.py`, `tests/test_round_evidence.py`, `references/review-lifecycle.md`, `tools/protected_runtime_record.py`, `tests/test_protected_runtime_record.py`, `references/runtime-execution.md`, `tools/context_packet.py`, `tests/test_context_packet.py`, `references/prototype-delivery-phase-machine.md`, `references/full-measurements.md` — complexity: M — reasoning: standard
- **Agent 3 — Workstream C: IV reachability** — IMPL-11 — files: `impl-verify/SKILL.md`, `impl-guide/SKILL.md`, `tests/test_falsifiable_card_contract.py` — complexity: M — reasoning: standard
- **Agent 4 — Workstream D: Signer route and integrator brief** — IMPL-12, IMPL-13, IMPL-14 — files: `tools/claude_models.py`, `tools/implementation_authorship.py`, `tests/test_report_route_launch_margin.py`, `tests/test_signer_card_keys.py`, `tools/workflow_codex.py`, `tests/test_integrator_brief_rows.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 14 | L | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

Worker targeted commands: each card's own readings plus `python3 -m unittest` of its `#### Scope` test modules and of every test module that names a file the card changes. The orchestrator runs the integrated whole-tree gate once at the round's final integration commit through `round_evidence.py gate-run` under the host lock with a frozen `ASYSTENT_REPRO_ROOT`.

## Handoff
- Source: `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md`, `docs/impl-guides/operator-findings-20261014-1405-transcript-retain-impl-guide-20261014-1438-verify-report-20261014-1603.md`, `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md`
- Scope: `docs/audits/operator-findings-20261014-1827-consumer-delivery-gaps.md#{OP-01,OP-02,OP-03,OP-04,OP-05,OP-06,OP-07,OP-08,OP-09,OP-10,OP-11,OP-12,OP-13,OP-14,OP-15,OP-16,OP-17}`, `docs/impl-guides/operator-findings-20261014-1405-transcript-retain-impl-guide-20261014-1438-verify-report-20261014-1603.md#IV-01`, `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-01`, `docs/impl-guides/operator-findings-20261012-1701-terminal-owner-on-demand-reads-impl-guide-20261012-1703-verify-report-20261012-2218.md#IV-02`
- State: `planned`
- Evidence: `9bf657e34b54015b6c2dae1b1c586560791560f9`; each reading re-run at that commit reproduces its value at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261014-1827-consumer-delivery-gaps-impl-guide-20261014-1831.md`
