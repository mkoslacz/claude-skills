# Implementation guide — source-repair P1: unblock the guardian, releases, gates and small fixes; new repair rules

**Toolkit version:** 16.13.7
**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md`
**Generated:** 2026-12-22 22:46:15 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230-goal.md`
**First guide:** `docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261222-2140.md`
**Acceptance sweep:** none

## Triage notes

`finding_guard.py open` at `015a7327cf2bbfa5f686ce85844a3f7b75180c3e` lists the twelve source findings as `unplanned`, `no guide`. The `medium` filter selects all twelve. The planner re-ran all twelve `Read how` cells verbatim in a clean clone of that commit. Each exited 0 and printed its recorded value. No row warrants a rejection, a `landed` claim or an operator decision. `docs/plumbrule/repo-conventions.md` does not exist.

| Finding | Card | What it moves | Why standard |
|---|---|---|---|
| OP-06 | IMPL-1 | the bridge knows its guardian by the stamp | the deleted conditions and a test per claim are fixed here |
| OP-05 | IMPL-2 | `start` replaces a provable leftover | the six facts and the order of acts are fixed here |
| OP-03 | IMPL-3 | requests belong to the toolkit root | the wire form, the claim rule and the reader rule are fixed here |
| OP-04 | IMPL-4 | an interim answer leaves a request open | as OP-03 |
| OP-08 | IMPL-5 | a related finding is not `singular` | one comparison in one reader |
| OP-12 | IMPL-6 | leading assignments are skipped | one helper with a closed list of shapes |
| OP-09 | IMPL-7, IMPL-13 | one reader of the gate declaration; `close-round` follows after 16.13.8 | the fields, the commit each caller reads and the refusals are fixed here |
| OP-10 | IMPL-8 | a declared limit ends the gate | the outcome, the signals and the exceptions are fixed here |
| OP-11 | IMPL-9 | the inline route runs the declared command | one branch and one deletion |
| OP-01 | IMPL-10 | the guardian only takes in, commissions and answers | text with the content given |
| OP-02 | IMPL-11 | the delivering session releases, one at a time | text with the content given, and a deletion |
| OP-07 | IMPL-12 | the repair rules replace the census | text with the operator's words |

### Source claims checked against the code

The source report holds. These points complete it or decide what it left to the plan:

1. **The OP-09 reading names a run that does not exist.** So `close-round` must refuse an undeclared target before it reads the run (IMPL-13, step 3).
2. **`close-round` reads the declaration at the round's base, `gate-run` at HEAD.** Without a link, a round that turns `heavy` into `light` would run its own gate as `light`. `gate-run --declared-at <commit>` is that link (IMPL-7, IMPL-13).
3. **`close-round` has no opt-in flag, but the shared hint names one.** That is the contradiction OP-11 repairs on the inline route. IMPL-13 must not repeat it.
4. **The `__main__`-script shape goes (IMPL-9).** The planner read a copy of asystent-2 at `32af823b7da106f9f0ede9db8ec88629aadf2dd4`. Its six such files are reached only by themselves, never by a product file. Its history holds no `Inline-repair:` commit, and it has a `check.sh` it can declare.
5. **OP-12 needs more than a word loop.** `shlex` splits `d=$(mktemp -d)` into two words.
6. **OP-08 changes one committed test and no committed verdict.** With a throwaway stand-in only `test_prior_fix_clauses_follow_the_consumer_row_grammar` failed, in five cases. The committed rows it names are the three of source E-11.
7. **Only one planned file moves a recorded context figure:** `references/runtime-execution.md`, in wave 3. Edits to `references/guardian-mode.md`, `toolkit-repair/SKILL.md` and `references/finding-class.md` left `context_budget_rerecord.py check` and `tests.test_skill_behaviour` green in a trial.
8. **The code cap is the tight constraint.** At the 16.13.8 writer commit `db1f89b5` orchestration code reads 4,412,260 B of 4,420,000 B. `### Shared controls` gives each agent its share of the rest.

### Prior cycles and scope

- Guardian start and attach (OP-05, OP-06): `docs/audits/operator-findings-20261126-0005-guardian-mode.md#OP-02` and `#OP-04`, cards `docs/impl-guides/operator-findings-20261126-0005-guardian-mode-impl-guide-20261126-0049.md#IMPL-2` and `#IMPL-4`, `partial` twice: two live observations were never made. That is one attempted cycle without a fresh finding, and the design it measured was replaced by the shared host. The two refs stay legacy integrity.
- Guardian bridge (OP-03 to OP-06): `docs/audits/operator-findings-20261126-1719-guardian-unattended.md`, `docs/audits/operator-findings-20261214-1315-b14-swiftpm-guardian-and-gitlink.md` and `docs/audits/operator-findings-20261219-0818-b17-guardian-wait-chain-shape-and-progress.md` closed the findings they named. Converged, count zero.
- Repair route (OP-01, OP-02, OP-07): `docs/audits/operator-findings-20261203-1439-toolkit-repair.md` closed all its findings. Converged.
- Inline route (OP-11): `docs/audits/operator-findings-20261030-1233-inline-repair-and-opus-high.md#OP-01` and `docs/audits/operator-findings-20261221-0905-b20-consumer-inline-repair-and-guide-readings.md#OP-01` closed. Converged; OP-11 is fresh growth.
- Slot pool (OP-09, OP-10): `docs/audits/operator-findings-20261213-1915-b13-simplification-unblockers-slots-and-cost.md#OP-03` closed. Converged.
- Report readers (OP-08, OP-12): `docs/audits/operator-findings-20261129-1105-finding-class.md#OP-01` and `docs/audits/operator-findings-20261209-1602-b7-review-blind-spots-and-cycle-fixes.md#OP-06` closed. Converged.

The highest attempted count is one, so the convergence gate does not fire. Every earlier cycle changed `tools/`, `tests/` or `references/`, so there is no paperwork run. No parked branch carries these subjects; `guardian/native-writer-resume-20261222` is the running 16.13.8 delivery.

### Shared controls

Work only in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules` on `claude/p1-unblock-and-repair-rules-20261222`; writers work in the worktree their brief names. Run every toolkit command and gate as `tools/plumbrule-env <command>`. Guardian is off for this toolkit target. `G-466` and `G-467` in `docs/audits/operator-decisions-20261222-2133-source-repair-p1.md` are the whole approval. Writers launch only through `tools/wave_driver.py prepare` and the Workflow tool, as native Claude writers; nothing is delegated to Codex.

No card edits `version.txt`, `CHANGELOG.md` or the `- Version:` line of `CLAUDE.md`, and none merges, tags, pushes, releases or runs `./install.sh`. No card changes `references/worker-execution-protocol.md` or `RECOVERY_CONTRACT`: live briefs pin that digest. **Before the merge of 16.13.8, no card touches** `tools/wave_driver.py`, `tools/inner_redispatch.py`, `references/runtime-execution.md`, `references/execution-cost-controls.md` or `references/implementation-report-authorship.md`. Consumer repositories are read by committed bytes or copies only.

**Each repair removes something.** A card names its cause, the one owner of the fact afterwards, and what it deletes. New rule text replaces old text. No card adds an exemption list, a cross-module census or a test whose only subject is new wording. No card weakens a protection against losing or rewriting committed review data.

**Byte shares.** The cap of 4,420,000 B is not raised. Net growth of `tools/*.py` and `references/*.py`: Agent 1 at most 3,000 B, Agent 2 at most 900 B, Agent 3 at most 1,500 B, Agent 4 below zero, Agent 5 at most 1,300 B. Whoever needs more removes something first. If the joined tree would still break the cap, stop and ask the operator.

**Fast tests.** The full gate is throughput-bound, so a new test must cost little. Expected added test time, for sizing only and never a threshold: IMPL-1 under 1 s, IMPL-2 1 s, IMPL-3 1 s, IMPL-4 1 s, IMPL-5 and IMPL-6 under 1 s together, IMPL-7 3 s, IMPL-8 8 s, IMPL-9 3 s, IMPL-10 to IMPL-12 none, IMPL-13 5 s. Prefer an in-process call with a fake over a subprocess, and one prepared fixture restored between cases over a fixture per case.

`docs/plumbrule/critical-paths.md` records no running application. The baseline below is historical. Integration records a fresh command, count, commit, exit status and `Failing records:` set.

### Hazards for the writers

1. **Never reach the live guardian.** Every bridge test uses its own `HOME` and `TMUX_TMPDIR`, or the fake tmux of `SharedGuardianTests`. Never use the host's tmux server, mailbox, binding or `gh`.
2. **The source readings are part of the contract.** They import `runtime_record` from `tests/test_guardian_host.py` and `steps` from `tests/test_toolkit_repair_contract.py`; keep both names. They fix the reply kind `interim`, the fields `lock_class` and `limit_seconds`, and the line `HOST_GATE_LIMIT:`.
3. **Shards stay with their base.** `tests/test_wave_driver.py` and its `_2` shard have one owner.
4. **No prose pins.** Compare exit statuses, codes, exact values and behaviour. A test that replaces an old wording assertion keeps the assertion's subject or removes it; the report lists each replaced assertion and why its old behaviour is gone.
5. **Refusals carry a route.** `tools/wave_driver.py` is a complete file for the refusal census, and `tools/round_evidence.py` has a route table. Each new refusal ends with `next_step(…)`.
6. **Regression tests state the invariant.** A test that covers only the reported case does not meet its card.
7. **Agents in one wave share no file.** `tests/test_lifecycle_path_census.py` belongs to Agent 3 alone.

## Cards

### IMPL-1: a bound guardian is recognised by marker, pane and stamp

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-06`
**Severity/Priority:** high
**Workstream:** A — guardian bridge
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_guardian_host 1.5 s, tests.test_guardian_register 14.8 s, tests.test_lifecycle_path_census 2.9 s

#### Context

The path is `guardian_host.py receive` → `observe_caller` → `_host` → `own`, and for a client `start` → `_host`. **Cause:** the bridge asks for facts that change while the guardian runs. Four conditions do it: the record's directory equals the process directory (`_caller`), the process directory equals the root (`own`), the pane directory equals the root, and the process name is `claude`, `codex` or a version number (`_host`). The version pattern is an earlier tolerance for the same mistake (source E-09).

**Owner after the repair:** the stamp. It already covers root, session, pane, PID, marker and UUID. **Deleted:** the three directory conditions for the guardian, and the process-name list with its version pattern.

#### Reading at guide time

The reading runs the real `tools/guardian_host.py` on a private tmux server.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-06` — Read how: `python3 -c "import json,os,shutil,subprocess as S,sys,tempfile,time;from pathlib import Path;sys.path.insert(0,'.');from tests.test_guardian_host import runtime_record as Q;h=Path(tempfile.mkdtemp()).resolve();b=h/'bin';b.mkdir();[shutil.copy(shutil.which('tmux'),b/x) for x in ('claude.exe','2.1.400')];new=os.path.abspath('tools/guardian_host.py');E={'HOME':str(h),'TMUX_TMPDIR':str(h),'PATH':str(b)+':'+os.environ['PATH']};T=lambda *a:S.run(['tmux',*a],env=E,capture_output=True,text=True).stdout.strip();R=lambda n:((p:=h/n),(p/'references').mkdir(parents=True),[(p/x).touch() for x in ('version.txt','references/guardian-mode.md','references/finding_guard.py')])[0];B=lambda e,*a,d='a':S.run([sys.executable,new,'--root',str(h/'a'),*a],env={**E,**e},cwd=h/d,capture_output=True,text=True).returncode;U=lambda n:'00000000-0000-4000-8000-00000000000'+str(n);[R(x) for x in 'ab'];m='claude-'+'1'*32;z=lambda x,d='a',u=1:Q(h,h/d,'claude',U(u));c=z(0,u=9);G=lambda x='2.1.400',d='a',mark=m:(T('kill-session','-t','=plumbrule-guardian'),T('new-session','-d','-s','plumbrule-guardian','-c',str(h/d),*(['-e','PLUMBRULE_GUARDIAN='+mark] if mark else []),str(b/x),'wait-for','x'),time.sleep(.6),(e:={'TMUX_PANE':T('display','-p','-t','=plumbrule-guardian:','#{pane_id}'),'PLUMBRULE_GUARDIAN':m}),B({**z(0),**e},'bind'),e)[3];e=G();o={'bound guardian receives':{'at the root':B({**z(0),**e},'receive'),'process moved':B({**z(0),**e},'receive',d='b'),'record moved':B({**z(0,'b'),**e},'receive'),'both moved':B({**z(0,'b'),**e},'receive',d='b')}};z(0);o['refused']={'no marker':B(z(0),'receive'),'other pane':B({**z(0),**e,'TMUX_PANE':'%77'},'receive'),'other session':B({**z(0,u=2),**e},'receive'),'other session, moved':B({**z(0,'b',2),**e},'receive',d='b')};o['client attaches']={'2.1.400':B(c,'start')};e=G('claude.exe');o['client attaches']['claude.exe']=B(c,'start');e=G(d='b');o['client attaches']['pane directory moved']=B(c,'start');e=G('claude.exe',mark='');o['refused']['claude.exe, no marker']=B(c,'start');T('kill-server');print(o)"` — from the toolkit root; needs tmux

Value at emission: `{'bound guardian receives': {'at the root': 0, 'process moved': 2, 'record moved': 2, 'both moved': 2}, 'refused': {'no marker': 2, 'other pane': 2, 'other session': 2, 'other session, moved': 2, 'claude.exe, no marker': 2}, 'client attaches': {'2.1.400': 0, 'claude.exe': 2, 'pane directory moved': 2}}` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: every value under `bound guardian receives` and `client attaches` is 0, every value under `refused` stays 2

#### What to do

1. In `tools/guardian_host.py`, `_caller` reports whether the record's directory equals the process directory instead of refusing by itself. The refusal moves to where the relation is known. Every caller that is not the guardian of the marked pane still gets it, and so does the registration tool, which uses the same function.
2. `_host` drops the pane-directory test and the process-name list. It keeps one live pane, the ID shapes and the marker shape. `own` is runtime, pane and marker. The root stays inside the stamp, so a guardian of another toolkit root still fails.
3. Add one answer to "does this pane run a shell now", for any shell the host lists. A marked pane that runs one is refused. IMPL-2 uses the same answer.
4. Keep the stamp, the recorded option and the binding byte for byte: a live 16.13.7 guardian stays bound with no rebind. Keep the recorded option's f-string inside `_host`; `NOT_LIFECYCLE` in the path census keys it by that function, and the census file belongs to Agent 3.
5. In `references/guardian-mode.md` §3 (Discovery) and §5 (first paragraph), replace the directory and process-name conditions. The directory rule stays, for clients only, with its reason: a client has no marker, pane or stamp, so that line is the only link to its record.
6. In `tests/test_guardian_host.py`, replace the assertions that pin the deleted conditions: `test_host_precedence_collision_and_unknown_state`, `test_concurrent_loser_checks_winner_including_wrong_root`, `test_claude_caller_is_admitted_on_session_identity_and_cwd` and `test_claude_guardian_accepts_semver_pane_current_command_and_refuses_shell`.

Reuse: `stamp` in `_host`; `Host.own`; the `SharedGuardianTests` fake tmux and `runtime_record`.

#### Scope

- Files: `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`, `tests/test_guardian_register.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-06 reading above prints its target: every value under `bound guardian receives` and `client attaches` is 0, every value under `refused` is 2.
- [ ] judgment: **Invariant test:** a guardian that holds marker, pane and stamp keeps its inbox whatever directory it or its record is in and whatever name tmux shows. The test fails when any one of the deleted conditions comes back.
- [ ] judgment: `bind` before a stamp exists still needs the launch marker and the right pane.
- [ ] judgment: A client whose process or record moved is refused by `start`, `send` and `read`, and the registration tool refuses it too and still refuses `danger-full-access`.
- [ ] judgment: For fixed inputs the stamp and the binding equal the values the 16.13.7 code computes.
- [ ] judgment: In one pass, `tests.test_guardian_host`, `tests.test_guardian_register` and `tests.test_lifecycle_path_census` pass.

#### Edge cases

- An unmarked process called `claude.exe` is refused by `start`, and its pane stays.
- A caller with another session's record is refused, moved or not.
- A guardian that changes directory while `receive --wait` waits still claims the next request.

#### Test scenarios

- **Unit:** `_host` returns the same `Host` for process names `claude`, `claude.exe` and `2.1.400`, and refuses `sh`.
- **Integration:** The fake tmux server serves a guardian whose pane and record are in another directory: `receive` exits 0, and a client's `start` prints `attached`.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2

### IMPL-2: `start` replaces a provably dead leftover, and nothing else

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-05`
**Severity/Priority:** high
**Workstream:** A — guardian bridge
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_guardian_host 1.5 s, tests.test_guardian_register 14.8 s

#### Context

After a host restart tmux restores the name `plumbrule-guardian` with a plain shell. `start` → `_host` answers "guardian collision" for every cycle until somebody repairs it by hand. **Cause:** one test and one refusal answer three questions: is this a live guardian, a dead leftover, or somebody else's session. The bare name therefore reserves the slot for ever. §3 ("Leave it untouched") and the safety boundary ("never kills or reuses a tmux session it did not create") decide the same thing in text.

**Owner after the repair:** one classification in the bridge, with one narrow rule in §3. **Deleted:** the two absolute sentences, for this one state. C-01 of the source records that `G-466` accepted this after those sentences were written.

#### Reading at guide time

The reading runs `start` in `tools/guardian_host.py` over seven states of a session on a private tmux server.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-05` — Read how: `python3 -c "import json,os,shutil,subprocess as S,sys,tempfile,time;from pathlib import Path;sys.path.insert(0,'.');from tests.test_guardian_host import runtime_record as Q;h=Path(tempfile.mkdtemp()).resolve();b=h/'bin';b.mkdir();shutil.copy(shutil.which('tmux'),b/'codex');(b/'claude').write_text('#!/bin/sh'+chr(10)+'exec sleep 60');(b/'claude').chmod(0o755);new=os.path.abspath('tools/guardian_host.py');E={'HOME':str(h),'TMUX_TMPDIR':str(h),'PATH':str(b)+':'+os.environ['PATH']};T=lambda *a:S.run(['tmux',*a],env=E,capture_output=True,text=True).stdout.strip();R=lambda n:((p:=h/n),(p/'references').mkdir(parents=True),[(p/x).touch() for x in ('version.txt','references/guardian-mode.md','references/finding_guard.py')])[0];B=lambda e,*a,t=new,r='a':S.run([sys.executable,t,'--root',str(h/r),*a],env={**E,**e},cwd=h/r,capture_output=True,text=True);U=lambda n:'00000000-0000-4000-8000-00000000000'+str(n);R('a');c=Q(h,h/'a','claude',U(9));V=lambda f:T('display','-p','-t','=plumbrule-guardian:',f);W=lambda e,*a:(T('kill-session','-t','=plumbrule-guardian'),T('new-session','-d','-s','plumbrule-guardian','-c',str(h/'a'),*e,*a),time.sleep(.8));M=['-e','PLUMBRULE_GUARDIAN=codex-'+'1'*32];w=[str(b/'codex'),'wait-for','x'];K={'idle leftover shell':lambda:W([],'/bin/sh'),'shell, background child':lambda:W([],'sh','-c','sleep 60 & exec sh'),'shell, foreground child':lambda:W([],'sh','-c','sleep 60; exec sh'),'runtime, no marker':lambda:W([],*w),'shell, marker':lambda:W(M,'/bin/sh'),'two panes':lambda:(W([],'/bin/sh'),T('split-window','-t','=plumbrule-guardian:','/bin/sh')),'live guardian':lambda:(W(M,*w),B({**Q(h,h/'a','codex',U(1)),'TMUX_PANE':V('#{pane_id}'),'PLUMBRULE_GUARDIAN':M[1][19:]},'bind'))};o={k:(m(),(p:=V('#{session_id} #{pane_pid}')),B(c,'start').returncode,V('#{session_id} #{pane_pid}')==p,V('#{PLUMBRULE_GUARDIAN}')[:6])[2:] for k,m in K.items()};T('kill-server');print(o)"` — from the toolkit root; needs tmux; about 7 s

Value at emission: `{'idle leftover shell': (2, True, ''), 'shell, background child': (2, True, ''), 'shell, foreground child': (2, True, ''), 'runtime, no marker': (2, True, ''), 'shell, marker': (2, True, 'codex-'), 'two panes': (2, True, ''), 'live guardian': (0, True, 'codex-')}` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: `idle leftover shell` reads `(0, False, 'claude')` and the other six are unchanged

#### What to do

1. A **dead leftover** is exactly this: one window with one pane, no launch marker, no bound address, the pane alive, a shell in it by IMPL-1's answer, and no child process of the pane's PID. Every other state keeps today's refusal. A fact that cannot be read, the process list included, is a refusal.
2. For a leftover, build the complete launch command first. A report-only caller, an unobservable model or a bad configuration then refuses with the pane untouched.
3. Read the child processes last, then end the session by its session ID, never by its name, and launch in the ordinary way with a generated marker. The new guardian binds itself. No marker or binding is ever written by hand.
4. When that session ID is already gone, another `start` was faster. Run the detection again and follow it: attach, or defer to a guardian that has not bound yet.
5. In `references/guardian-mode.md`, §3 carries the narrow rule. The `## Safety boundary` sentence and the failure row "name collision or legacy session" point to it.
6. Test the two simultaneous calls by interleaving them: the first `start` inspects the leftover, a complete second `start` runs, then the first one goes on. This is deterministic and needs no sleep.

Reuse: IMPL-1's shell answer; `_child_command`, `require_management` and the duplicate-session branch of `_startup`; the fake tmux of `SharedGuardianTests`, extended with session IDs and a process list.

#### Scope

- Files: `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-05 reading above prints its target: `idle leftover shell` reads `(0, False, 'claude')` and the other six states are unchanged.
- [ ] judgment: **Invariant test:** `start` ends a session only when every one of the six facts of step 1 holds. The test turns each fact off alone and expects a refusal with the pane still there.
- [ ] judgment: Two simultaneous `start` calls on one leftover leave exactly one guardian, the one the faster call launched. The slower call never ends it.
- [ ] judgment: Finite shapes. **Supported shapes:** a pane whose command is the base name of a shell the host lists, in any directory. **Out-of-scope shapes:** a shell with a foreground or background child, a marked pane, a runtime without a marker, two panes or windows, the legacy `-codex` name. Each supported and each out-of-scope shape has its own case.
- [ ] judgment: A report-only caller, an unreadable configuration and an unreadable process list refuse with the pane untouched.
- [ ] judgment: In one pass, `tests.test_guardian_host` and `tests.test_guardian_register` pass.

#### Edge cases

- A leftover shell in another directory than the root is replaced.
- A session whose ID disappears between the inspection and the end of it is never ended by name.
- `has-session` still answers for the bare name and proves no identity.

#### Test scenarios

- **Unit:** The classification returns `leftover` for the six facts and refuses when the process list exits non-zero.
- **Integration:** With the interleaved second `start`, the server holds one `plumbrule-guardian` session, and its marker is the second call's.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-3

### IMPL-3: a request belongs to the toolkit root and survives its guardian

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-03`
**Severity/Priority:** high
**Workstream:** A — guardian bridge
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_guardian_host 1.5 s, tests.test_guardian_register 14.8 s

#### Context

The path is `send` → a file in the mailbox → `receive` → `reply` → `read`. **Cause:** a request is addressed to one process. Its file name starts with a hash of session, pane, PID, marker and UUID, and five steps apply that address on their own: `send` names the file with it, `receive` filters by it, `reply` and `read` rebuild the name from the live guardian, the envelope check recomputes it, and `run` compares it before it looks for the message. §4 and §6 state it as a rule.

**Owner after the repair:** the mailbox of the toolkit root. The binding in a file name is only the handle the client holds for its own exchange. **Deleted:** "Never redirect an outstanding message to a replacement", "retire outstanding IDs", the per-guardian filter in `receive`, and the binding comparison for `read`.

#### Reading at guide time

The reading runs the present `tools/guardian_host.py` and the 16.13.7 one, taken from Git, on a private tmux server.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-03` — Read how: `python3 -c "import json,os,shutil,subprocess as S,sys,tempfile,time;from pathlib import Path;sys.path.insert(0,'.');from tests.test_guardian_host import runtime_record as Q;h=Path(tempfile.mkdtemp()).resolve();b=h/'bin';b.mkdir();shutil.copy(shutil.which('tmux'),b/'codex');old=h/'old.py';old.write_bytes(S.run(['git','show','0478d772:tools/guardian_host.py'],capture_output=True,check=True).stdout);new=os.path.abspath('tools/guardian_host.py');E={'HOME':str(h),'TMUX_TMPDIR':str(h),'PATH':str(b)+':'+os.environ['PATH']};T=lambda *a:S.run(['tmux',*a],env=E,capture_output=True,text=True).stdout.strip();R=lambda n:((p:=h/n),(p/'references').mkdir(parents=True),[(p/x).touch() for x in ('version.txt','references/guardian-mode.md','references/finding_guard.py')])[0];B=lambda e,*a,t=new,r='a':S.run([sys.executable,t,'--root',str(h/r),*a],env={**E,**e},cwd=h/r,capture_output=True,text=True);U=lambda n:'00000000-0000-4000-8000-00000000000'+str(n);G=lambda n,t=new,r='a':(T('kill-session','-t','=plumbrule-guardian'),T('new-session','-d','-s','plumbrule-guardian','-c',str(h/r),'-e','PLUMBRULE_GUARDIAN=codex-'+str(n)*32,str(b/'codex'),'wait-for','x'),time.sleep(.6),(e:={**Q(h,h/r,'codex',U(n)),'TMUX_PANE':T('display','-p','-t','=plumbrule-guardian:','#{pane_id}'),'PLUMBRULE_GUARDIAN':'codex-'+str(n)*32}),B(e,'bind',t=t,r=r))[3];J=lambda p:json.loads(p.stdout or '{}');I=lambda e,i,t=new:J(B(e,'receive',t=t)).get('id')==i;X=[];A=lambda e,k,i,t=new:(B(e,'reply',i,'notice','done',t=t),X.append(B(Q(h,h/'a','codex',U(8)),'read',k,i).stdout),J(B(c,'read',k,i)).get('text')=='done')[2];[R(x) for x in 'ab'];c=Q(h,h/'a','codex',U(9));O=lambda t=new:((g:=G(1,t)),(k:=B(c,'start',t=t).stdout.split()[-1]),(i:=B(c,'send',k,'report','x',t=t).stdout.strip()),(g,k,i))[3];o={};g,k,i=O();n=G(2);o['unclaimed']=[I(n,i),A(n,k,i)];g,k,i=O();I(g,i);n=G(2);o['claimed']=[I(n,i),A(n,k,i)];g,k,i=O(old);I(g,i,old);n=G(2);o['claimed under 16.13.7']=[I(n,i),A(n,k,i)];g,k,i=O();I(g,i);B(g,'reply',i,'notice','done');T('kill-session','-t','=plumbrule-guardian');o['answered, guardian gone']=J(B(c,'read',k,i)).get('text')=='done';g,k,i=O(old);j=B(c,'send',k,'report','y').stdout.strip();o['live 16.13.7 guardian']=[A(g,k,i) if {i,j}=={J(B(g,'receive',t=old)).get('id'),J(B(g,'receive')).get('id')} else False,A(g,k,j)];g,k,i=O();o['refused: other client, other root']=[not any(X),B(G(3,r='b'),'receive',r='b').stdout==''];T('kill-server');print(o)"` — from the toolkit root; needs tmux; about 10 s

Value at emission: `{'unclaimed': [False, False], 'claimed': [False, False], 'claimed under 16.13.7': [False, False], 'answered, guardian gone': False, 'live 16.13.7 guardian': [True, True], 'refused: other client, other root': [True, True]}` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: every value True

#### What to do

1. **Keep the request on the wire exactly as 16.13.7 writes it:** the file name `{binding}.{id}`, the envelope keys and the seal. A 16.13.7 `receive --wait` process compares the whole envelope, so it claims a new request only in this form. That is the answer to point 3 of the finding: the old process claims it, and no restart of the wait is needed.
2. The envelope check proves a message from itself: the name matches its own binding and ID, the root is the asked root, the seal and the fields agree. It no longer recomputes the live guardian's address.
3. `receive`, for the bound guardian only, hands over every open request of its root once: the pending ones, and the ones an earlier guardian claimed. The printed JSON says when an earlier guardian had claimed it and which one, so the new guardian does not commission the same fix twice.
4. `reply` finds the request by its ID under any binding. Only the bound guardian that has received it may answer.
5. `read` needs no live guardian and no tmux. The client proves itself by its own record. Its runtime and address must equal the ones in the envelope, before and after a replacement.
6. A damaged file, or one of another root, is named on stderr, left in place until it expires, and never stops `receive` from claiming or waiting for the others.
7. `send` with a retired binding keeps today's refusal, before anything is written.
8. In `references/guardian-mode.md`, replace the last sentences of the §4 introduction, the §6 sentences on correlation, stale bindings and expiry, and the failure row "host replacement or exit".
9. In `tests/test_guardian_host.py`, `test_malformed_wrong_recipient_and_stale_exchange` and `test_symlinks_expiration_and_replay_are_refused` pin the old address rule. Replace those assertions: an altered envelope is never delivered, and a stale one is inherited. The permanent tests use an envelope written out in the 16.13.7 shape; only the source reading loads the old bridge from Git.

Reuse: `_seal`, `_publish`, `INBOX_NAME`, `_directory`; the size, count and mode limits stay.

#### Scope

- Files: `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`, `tests/test_guardian_register.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-03 reading above prints its target: every value is True.
- [ ] judgment: **Invariant test:** no request of a root is lost while it is open, whichever guardian is bound (a pending request stays open for 24 hours, as today). For an unclaimed, a claimed and an answered request, the replacement receives what is open, and the client reads the answer with the binding and ID it already holds.
- [ ] judgment: A second client, a guardian of another toolkit root, and a replaced or unbound guardian get nothing, before and after a replacement.
- [ ] judgment: With one damaged file in the mailbox, `receive` still claims the next good request, and an altered envelope is never delivered.
- [ ] judgment: A request that `send` writes is equal, key by key and in its file name, to one the 16.13.7 code writes for the same input.
- [ ] judgment: File mode, checksum, size and count limits are unchanged.
- [ ] judgment: In one pass, `tests.test_guardian_host` and `tests.test_guardian_register` pass.

#### Edge cases

- `read` with the wrong binding or ID is refused and deletes nothing.
- The same guardian receives a request once, not again on every drain.
- A replacement that receives an already claimed request sees who claimed it.

#### Test scenarios

- **Unit:** The envelope check accepts a 16.13.7 request, a claimed one and a reply under a retired binding, and refuses each when one field changes.
- **Integration:** Guardian 1 claims a request and is replaced. Guardian 2 receives it, replies, and the client's `read` with the first binding returns the text once.

#### Dependencies

- Blocked by: IMPL-2
- Blocks: IMPL-4

### IMPL-4: an interim answer leaves the request open

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-04`
**Severity/Priority:** medium
**Workstream:** A — guardian bridge
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_guardian_host 1.5 s, tests.test_guardian_register 14.8 s, tests.test_toolkit_repair_contract 0.5 s

#### Context

**Cause:** answering and closing are one act. `reply` overwrites the request with the answer, `read` deletes it, and each request kind admits exactly one reply kind. The contract already needs two answers: §6 tells the guardian to keep release reports open for the hand-back, and to acknowledge only in its own session, where the reporter does not see it. A second limit blocks long work: the bridge refuses a final reply 24 hours after the last write and then deletes the request (source E-07).

**Owner after the repair:** the final reply is the only act that closes a request. **Deleted:** the §6 workaround of acknowledging in the guardian's own session, and the expiry of a claimed request.

#### Reading at guide time

The reading sends interim and final answers through `tools/guardian_host.py` on a private tmux server.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-04` — Read how: `python3 -c "import json,os,shutil,subprocess as S,sys,tempfile,time;from pathlib import Path;sys.path.insert(0,'.');from tests.test_guardian_host import runtime_record as Q;h=Path(tempfile.mkdtemp()).resolve();b=h/'bin';b.mkdir();shutil.copy(shutil.which('tmux'),b/'codex');new=os.path.abspath('tools/guardian_host.py');E={'HOME':str(h),'TMUX_TMPDIR':str(h),'PATH':str(b)+':'+os.environ['PATH']};T=lambda *a:S.run(['tmux',*a],env=E,capture_output=True,text=True).stdout.strip();R=lambda n:((p:=h/n),(p/'references').mkdir(parents=True),[(p/x).touch() for x in ('version.txt','references/guardian-mode.md','references/finding_guard.py')])[0];B=lambda e,*a,t=new,r='a':S.run([sys.executable,t,'--root',str(h/r),*a],env={**E,**e},cwd=h/r,capture_output=True,text=True);U=lambda n:'00000000-0000-4000-8000-00000000000'+str(n);G=lambda n,t=new,r='a':(T('kill-session','-t','=plumbrule-guardian'),T('new-session','-d','-s','plumbrule-guardian','-c',str(h/r),'-e','PLUMBRULE_GUARDIAN=codex-'+str(n)*32,str(b/'codex'),'wait-for','x'),time.sleep(.6),(e:={**Q(h,h/r,'codex',U(n)),'TMUX_PANE':T('display','-p','-t','=plumbrule-guardian:','#{pane_id}'),'PLUMBRULE_GUARDIAN':'codex-'+str(n)*32}),B(e,'bind',t=t,r=r))[3];J=lambda p:json.loads(p.stdout or '{}');R('a');c=Q(h,h/'a','codex',U(9));g=G(1);k=B(c,'start').stdout.split()[-1];P=lambda i,w:B(g,'reply',i,w,w).returncode;D=lambda i:J(B(c,'read',k,i)).get('kind');N=lambda:((i:=B(c,'send',k,'report','x').stdout.strip()),B(g,'receive'),i)[2];i=N();o={'interim, read, interim, read, final, read':[P(i,'interim'),D(i),P(i,'interim'),D(i),P(i,'notice'),D(i)],'after the final':[P(i,'interim'),P(i,'notice'),D(i)]};i=N();o['interim and final unread, last read']=[P(i,'interim'),P(i,'notice'),[x for x in (D(i),D(i),D(i)) if x][-1:]];T('kill-server');print(o)"` — from the toolkit root; needs tmux

Value at emission: `{'interim, read, interim, read, final, read': [2, None, 2, None, 0, 'notice'], 'after the final': [2, 2, None], 'interim and final unread, last read': [2, 0, ['notice']]}` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: `{'interim, read, interim, read, final, read': [0, 'interim', 0, 'interim', 0, 'notice'], 'after the final': [2, 2, None], 'interim and final unread, last read': [0, 0, ['notice']]}`

#### What to do

1. `reply {id} interim '{text}'` answers a received request of any kind, any number of times, and leaves it open. `ready`, `answer` and `notice` stay final, one per request.
2. The client reads an interim answer under its own kind and consumes it. A newer interim answer may replace an unread older one. The final reply removes an unread interim answer, so the last thing a client reads is the final one.
3. Keep an interim answer in a file whose name the 16.13.7 `INBOX_NAME` pattern does not match. An old waiting process then never opens it. The clean-up still removes it with its request.
4. A claimed request stays open until its final reply, however long the work takes. Pending requests and written replies keep the 24-hour limit.
5. In `references/guardian-mode.md`, add the one table row in §4 and replace the §6 text on acknowledging and on expiry. An interim answer says that work goes on, never that it is finished.
6. In `tests/test_toolkit_repair_contract.py`, `SharedGuardianContractTests` lists the commands of the table. Add the new form to that list; add no other wording check.

Reuse: `REPLIES`, `_message`, `_publish`; IMPL-3's lookup by ID.

#### Scope

- Files: `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`, `tests/test_guardian_register.py`, `tests/test_toolkit_repair_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-04 reading above prints its target.
- [ ] judgment: **Invariant test:** a request has one final reply, consumed once, and any number of interim ones before it. A second final reply, an interim one after the final one, and either from anyone but the bound guardian are refused.
- [ ] judgment: A test sets a claimed request's file time back by more than a day: the final reply is still accepted and read. A pending request of the same age still expires.
- [ ] judgment: An unread interim answer never hides, replaces or outlives the final one.
- [ ] judgment: At the end of this agent's work `references/guardian-mode.md` measures at most 28,219 B, and `tools/guardian_host.py` at most 26,600 B (23,561 B at the base).
- [ ] judgment: In one pass, `tests.test_guardian_host`, `tests.test_guardian_register`, `tests.test_toolkit_repair_contract` and `tests.test_lightweight_contract` pass.

#### Edge cases

- `interim` before `receive` is refused.
- A replacement guardian answers `interim` and then the final reply for a request it inherited.
- The mailbox limits count interim files too.
- A 16.13.7 process that still waits deletes files older than 24 hours. It ends 24 hours after its own start, so no file written after the installation reaches that age under it.

#### Test scenarios

- **Unit:** For each request kind, `interim` is accepted and any final kind that belongs to another request kind is refused.
- **Integration:** interim, read, interim, read, final, read returns the kinds `interim`, `interim`, `notice`; afterwards `read` refuses and the mailbox is empty.

#### Dependencies

- Blocked by: IMPL-3
- Blocks: IMPL-10, IMPL-11

### IMPL-5: a finding that names an earlier fix of its class is not singular

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-08`
**Severity/Priority:** medium
**Workstream:** B — report readers
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_falsifiable_card_contract.py
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_falsifiable_card_contract 12.5 s, tests.test_report_preflight 49.5 s, tests.test_first_found_by 0.6 s

#### Context

The path is a staged report → the class reader → the staged gate's refusal. **Cause:** two clauses of one row answer one question: has this invariant failed before. `_finding_class_declarations` checks each clause for its form and never compares them. `toolkit-repair` step 3 and `references/finding-class.md` ("The reader checks that a reason is present") decide it from the reason text alone.

**Owner after the repair:** the relation letter decides; the reason text does not. **Deleted:** the sentence in `references/finding-class.md` that a reason is enough. IMPL-12 deletes the matching stop condition of step 3. This is the package's only new check, as the accepted repair rules say.

#### Reading at guide time

The reading runs `finding_class_errors` of `tools/report_preflight.py`.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-08` — Read how: `python3 -c "import subprocess as S,sys;sys.path.insert(0,'.');from tools import report_preflight as r;q=chr(96);N=chr(10);row=lambda *c:chr(124)+chr(124).join(' '+x+' ' for x in c)+chr(124);p=lambda k:'Prior fix: none found — '+q+'git log --oneline'+q if k=='none found' else 'Prior fix: '+q+'docs/audits/x.md#CR-01'+q+' — '+k+': quoted';R=lambda k,cls,val:N.join(['## Findings',row('ID','Severity','Problem'),row('---','---','---'),row('CR-01','low','text. First found by: consumer — seen. '+cls+'. '+p(k)),'','## Expected effects',row('Finding','Observable','Read how','Value at emission'),row(*['---']*4),row(q+'docs/audits/y.md#CR-01'+q,'sites',q+'git grep -l foo'+q,val),'']);one='Class: singular — the only reader of its kind';swp='Class: every foo reads the owner; sweep: '+q+'git grep -l foo'+q+'; instances: 1';e=lambda *a:len(r.finding_class_errors(R(*a)));o={k:e(k,one,'1') for k in ('a','b','c','none found')};o['c with a sweep']=e('c',swp,'1 instances: '+q+'src/a.py'+q+'; target: 0');v=S.run(['git','show','0478d772:docs/audits/pragmatic-review-report-v178.md'],capture_output=True,text=True,check=True).stdout;o['committed v178 still read as singular']=r.finding_classes(v)[0]['CR-01'].singular;print(o)"` — from the toolkit root

Value at emission: `{'a': 0, 'b': 0, 'c': 0, 'none found': 0, 'c with a sweep': 0, 'committed v178 still read as singular': True}` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: `a`, `b` and `c` are 1, the rest unchanged

#### What to do

1. In `_finding_class_declarations`, a row that declares `singular` and carries a `Prior fix:` relation `a`, `b` or `c` is an error. The message names the lawful form: a class clause with a sweep, which may print one instance.
2. The error is reported beside the declaration, never instead of it. A row that reads as singular today still reads as singular, so a guide that cites a committed row such as v178 `CR-01` reads as before. The refusal reaches new reports only, through the gates that already call the reader.
3. Replace the sentence in `references/finding-class.md`. Say that a related finding with one instance left declares the class with a sweep that prints that instance.
4. In `tests/test_falsifiable_card_contract.py`, `test_prior_fix_clauses_follow_the_consumer_row_grammar` builds its relation cases on a singular class. Give those five cases a class with a sweep, and keep what each case checks.

Reuse: the clause texts `_finding_class_declarations` already collects; `SINGULAR_DECLARATION`. Add no list of old reports.

#### Scope

- Files: `tools/report_preflight.py`, `references/finding-class.md`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-08 reading above prints its target: `a`, `b` and `c` are 1, the rest is unchanged.
- [ ] judgment: **Invariant test:** no row is both singular and related to an earlier fix. It covers the prefixes `CR-`, `LCR-` and `IV-` and the three letters, and `Prior fix: none found` with `singular` still passes.
- [ ] judgment: `finding_classes` returns the same declarations as before for every committed report of this repository. The three committed rows of source E-11 stay readable as singular.
- [ ] judgment: Two relations with one instance left pass when the class carries a sweep.
- [ ] judgment: In one pass, `tests.test_falsifiable_card_contract`, `tests.test_report_preflight` and `tests.test_first_found_by` pass.

#### Edge cases

- A relation inside an HTML comment or a strikethrough is invisible, as today.
- A row with a malformed relation keeps its present error and gets no second one for the same clause.

#### Test scenarios

- **Unit:** For relation `c` and `singular`, the reader returns one error naming the finding and the lawful form.
- **Integration:** A staged review report with such a row is refused by the staged reader before it is committed; the same row in a report active at HEAD is not judged again.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-12

### IMPL-6: a leading assignment is not the program a reading starts

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-12`
**Severity/Priority:** medium
**Workstream:** B — report readers
**Wave:** 1
**Reasoning tier:** standard
**Gate reader:** tests/test_falsifiable_card_contract.py
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_falsifiable_card_contract 12.5 s, tests.test_report_preflight 49.5 s, tests.test_finding_guard 52.4 s

#### Context

The path is a `Read how` cell → `read_how_command` → `proxy_reading_reasons` → the refusal in the draft preflight and in `finding_guard.py check`. **Cause:** the reader takes the first word of the cell for the program and calls everything outside a short list prose. A cell that begins with `PATH="…" python3` therefore counts as manual, and its undeclared proxy is admitted. Three functions repeat that first-word reading: `read_how_command`, `proxy_reading_reasons` and `_dash_c_payload`.

**Owner after the repair:** one answer to "which program does this start", used by all three. **Deleted:** the two repeated first-word readings, and the `read_how_command` docstring's promise that an unknown first word is always prose, for this case.

#### Reading at guide time

The reading runs `proxy_reading_defects` of `tools/report_preflight.py` over seven one-row tables.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-12` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tools.report_preflight import proxy_reading_defects as D;q=chr(96);b=chr(124);Q=chr(34);m=chr(36);t='grep -c x f';py='python3 -c '+Q+'import re;print(len(re.findall(chr(120),open(chr(102)).read())))'+Q;d=' — proxy: lines holding x; negative control: an empty f → 0';row=lambda c:chr(10).join(['## Expected effects',b+' Finding '+b+' Observable '+b+' Read how '+b+' Value at emission '+b,b+'---'+b+'---'+b+'---'+b+'---'+b,b+' '+q+'docs/audits/x.md#OP-01'+q+' '+b+' o '+b+' '+c+' '+b+' 1 '+b]);C=lambda s,x='':q+s+q+x;P='PATH='+Q+'/opt/x bin:'+m+'PATH'+Q+' ';M='d='+m+'(mktemp -d) && ';k={'no assignment':C(py),'PATH= before python3 -c':C(P+py),'two assignments before grep':C('LC_ALL=C '+P+t),'d=... && grep':C(M+t),'declared proxy':C(P+t,d),'exact command':C(P+'python3 -m unittest tests.test_x'),'prose':'X=1 is shown by grep on the settings page'};print({n:len(D(row(c))) for n,c in k.items()})"` — from the toolkit root

Value at emission: `{'no assignment': 1, 'PATH= before python3 -c': 0, 'two assignments before grep': 0, 'd=... && grep': 0, 'declared proxy': 0, 'exact command': 0, 'prose': 0}` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: the first four are 1, the last three stay 0

#### What to do

1. Add one helper that drops leading assignments and returns the words from the program on. All three functions use it.
2. It skips an assignment as a prefix (`NAME=value command`, one or several) and as a first statement (`NAME=value && command`). A value may be quoted and may hold spaces, and so may a command substitution: `shlex` splits `d=$(mktemp -d)` into two words, so a loop over single words is not enough.
3. Prose stays prose. A cell that begins with `NAME=value` and goes on in words has no known program after the assignment.
4. The refusal comes from the existing prospective checks, before the source is committed. Committed reports are not judged again; add nothing for history.
5. Put the cases into the existing reader tests of `tests/test_falsifiable_card_contract.py`.

Reuse: `READ_HOW_COMMAND_HEADS`; `shlex`. `normalise_corpus_command` in the writer checks compares whole commands and serves another purpose; leave it.

#### Scope

- Files: `tools/report_preflight.py`, `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-12 reading above prints its target: the first four values are 1, the last three are 0.
- [ ] judgment: **Invariant test:** the program of a reading is the same with and without leading assignments. The test compares each pair and fails when any of the three functions reads the first word again.
- [ ] judgment: Finite shapes. **Supported shapes:** `NAME=value command`; two or more such prefixes; `NAME="quoted value" command`; `NAME=value && command`; `NAME=$(command words) && command`. **Out-of-scope shapes:** `printf`, `cp` or `mkdir` after the assignment, `.venv/bin/python`, `env NAME=value command`, `export NAME=value`, and later commands of a chain. Each supported shape has a positive and a negative case, and each out-of-scope shape reads as it does today.
- [ ] judgment: A declared proxy, an exact command behind a prefix and prose that begins with `NAME=value` are admitted.
- [ ] judgment: At the end of this agent's work `tools/report_preflight.py` measures at most 168,000 B (167,065 B at the base).
- [ ] judgment: In one pass, `tests.test_falsifiable_card_contract`, `tests.test_report_preflight` and `tests.test_finding_guard` pass.

#### Edge cases

- An assignment with no program after it is manual.
- A cell that does not parse stays exact, as today.

#### Test scenarios

- **Unit:** `read_how_command` returns the full text of `LC_ALL=C PATH="/opt/x bin:$PATH" grep -c x f`, and `proxy_reading_reasons` names `grep`.
- **Integration:** `finding_guard.py check` refuses a new report whose effect cell starts with an assignment and hides an undeclared proxy, and passes the same report once it is active at HEAD.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-7: one reader of the repository's gate declaration serves `gate-run` and the staged gate

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09`
**Severity/Priority:** high
**Workstream:** C — repository gate declaration
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_round_evidence 162.9 s, tests.test_lifecycle_gate_dispatch 173.5 s, tests.test_foreign_repo_gate 38.7 s, tests.test_lifecycle_path_census 2.9 s, tests.test_refusal_route_census 11.1 s, tests.test_full_measurements_contract 0.9 s

#### Context

The path is a gate command → `gate-run` or the staged gate → `host_gate_lock` → slots. **Cause:** no one owns the fact "this repository's gate is this command and weighs this much". It is decided apart in `gate-run` (a `heavy` default, twice), in `close-round` (no class, the command typed per call), in the staged gate (command from the declaration, class from a default) and in the shell wrapper (a guess). The committed declaration that could own it is read by one route and named in no document.

**Owner after the repair:** `.plumbrule/integration-gate.json`, through one reader. **Deleted:** the per-caller class defaults of `gate-run` and the staged gate, and `gate-run --lock-class`, a caller overruling the repository. `close-round` and the "never run at once" sentence wait for 16.13.8 and belong to IMPL-13.

#### Reading at guide time

The reading runs `tools/round_evidence.py` `gate-run`, the staged gate of `tools/lifecycle_gate_dispatch.py` and `close-round` in a scratch repository with its own slot pool.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09` — Read how: `python3 -c "import json,os,subprocess as S,sys,tempfile;from pathlib import Path;k=Path.cwd();h=Path(tempfile.mkdtemp()).resolve();r=h/'r';out=h/'out';E={**os.environ,'PLUMBRULE_HOST_GATE_LOCK':str(h/'l.lock'),'PLUMBRULE_HOST_GATE_SLOTS':'6','PLUMBRULE_HOST_GATE_HOLDER':'','PLUMBRULE_ALLOW_PROJECT_GATE':'1','OUT':str(out)};X=lambda *a:S.run(a,cwd=r,env=E,capture_output=True,text=True);g=lambda *a:X('git','-c','user.name=a','-c','user.email=a@b','-c','core.hooksPath='+os.devnull,*a);(r/'.plumbrule').mkdir(parents=True);g('init','-q');(r/'gate.py').write_text('import json,os,pathlib as p;L=p.Path(os.environ[^PLUMBRULE_HOST_GATE_LOCK^]);r=[json.loads(t) for f in L.parent.glob(^*slot-*^) if (t:=f.read_text())];p.Path(os.environ[^OUT^]).write_text(r[0][^class^]+str(r[0][^slots^]))'.replace('^',chr(39)));(r/'app.py').write_text('X = 1');f=r/'.plumbrule'/'integration-gate.json';base={'schema':'plumbrule-integration-gate-v1','argv':['python3','gate.py'],'reason':'one core'};D=lambda d:(g('reset','-q','--hard'),f.write_text(json.dumps(d)) if d else f.unlink(missing_ok=True),g('add','-A'),g('commit','-qm','x','--allow-empty'));P=lambda:out.read_text() if out.exists() else 'did not run';n=iter(range(99));run=lambda *a:(out.unlink(missing_ok=True),X('python3',str(k/'tools/round_evidence.py'),'gate-run','--root',str(r),'--gate','full regression','--log',str(h/(str(next(n))+'.log')),'--',*a),P())[2];stg=lambda:(out.unlink(missing_ok=True),(r/'app.py').write_text('X = 2'),g('add','-A'),X('python3',str(k/'tools/lifecycle_gate_dispatch.py'),'--root',str(r),'--internal-python-integration'),P())[4];cls=lambda:{'WAVE_DRIVER_FOREIGN_GATE_COMMAND:'}<=set(X('python3',str(k/'tools/wave_driver.py'),'close-round','1','run-x','--root',str(r)).stderr.split());D({**base,'lock_class':'light','limit_seconds':60});o={'light declared':{'gate-run':run('python3','gate.py'),'another argv':run('python3','gate.py','x'),'staged gate':stg(),'close-round asks for the command':cls()}};D(base);o['three keys']={'gate-run':run('python3','gate.py'),'staged gate':stg()};D(None);o['undeclared']={'gate-run':run('python3','gate.py'),'close-round asks for the command':cls()};print(o)"` — from the toolkit root

Value at emission: `{'light declared': {'gate-run': 'heavy6', 'another argv': 'heavy6', 'staged gate': 'did not run', 'close-round asks for the command': True}, 'three keys': {'gate-run': 'heavy6', 'staged gate': 'heavy6'}, 'undeclared': {'gate-run': 'heavy6', 'close-round asks for the command': True}}` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: under `light declared` both gates read `light1` and `close-round` no longer asks; every other value unchanged

#### What to do

1. Move the declaration reader out of the dispatcher and into `tools/round_evidence.py`, beside the reader of the other committed gate file. It returns the command, the class and the limit, and it is the only reader. `lock_class` (`light`, `medium`, `heavy`) and `limit_seconds` (a positive whole number) are optional. File, schema name and the three present keys stay. A three-key file means `heavy` with no limit.
2. It reads a named commit, HEAD by default, never the index or the worktree.
3. `gate-run` compares its argv with the declared command, element by element. Equal: the declared class and limit apply. Different, or nothing declared: `heavy`, no limit. Remove `--lock-class` and the `lock_class` parameter of `full_gate_run`.
4. `gate-run` gains `--declared-at <commit>`: read the declaration at this ancestor of HEAD. `close-round` needs it in IMPL-13, because the round's own work may change the declaration. It selects a commit, never a class.
5. The staged gate holds the declared class. Its opt-in and its HEAD rule do not change.
6. `references/full-measurements.md` becomes the one document that describes the file: its fields, who reads it at which commit, the opt-in, and that a typed command which differs is undeclared. The other documents that send a consumer to `gate-run` already point there. In `CLAUDE.md`, rewrite the paragraph "Two full gate blocks never overlap on one host" to match; do not append to it.
7. Update what the move touches: the row of the reader in `tests/test_lifecycle_path_census.py`, the `round_evidence.py` rows of `tests/refusal_routes_round_evidence.py`, and `test_gate_run_holds_its_explicit_lock_class_and_heavy_without_one` in `tests/test_round_evidence.py`, which pins the deleted option.

Reuse: `full_gate_boundary` for the shape of a committed-file reader; `_unique_json_object`; `host_gate_lock.LOCK_CLASSES`; `patch.object(lock, "hold", wraps=lock.hold)` in the present test. A `search` for another reader of the file finds only `_declared_integration_gate`.

#### Scope

- Files: `tools/round_evidence.py`, `tools/lifecycle_gate_dispatch.py`, `references/full-measurements.md`, `CLAUDE.md`, `tests/test_round_evidence.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_foreign_repo_gate.py`, `tests/test_lifecycle_path_census.py`, `tests/refusal_routes_round_evidence.py`
- New files: none
- Pinned text: `the declaration must be an object of exactly schema, argv and reason`
- Omitted on purpose: `tools/wave_driver.py` and `references/runtime-execution.md`, which the finding's Area names too; IMPL-13 owns them after the merge
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-09 reading above prints its target for `gate-run`, `another argv`, `staged gate`, `three keys` and `undeclared`. Only `close-round asks for the command` under `light declared` still reads True; IMPL-13 moves it.
- [ ] judgment: **Invariant test:** the class and the limit of a gate come from the repository's committed declaration or are `heavy` and none. One table covers `gate-run` and the staged gate, declared, three keys, undeclared, and a command that differs by one element.
- [ ] judgment: An unknown class, zero, a negative or non-integer limit, a boolean limit and every shape refused today are refused by name.
- [ ] judgment: A declaration that is staged or only in the worktree changes nothing. `--declared-at` an older commit reads that commit's file, and a commit that is no ancestor of HEAD is refused.
- [ ] judgment: The shell wrapper's `--lock-class` and its guess, and the protected measurement's class argument, are unchanged.
- [ ] judgment: `_declared_integration_gate` is gone from the dispatcher and no second reader exists.
- [ ] judgment: In one pass, `tests.test_round_evidence`, `tests.test_lifecycle_gate_dispatch`, `tests.test_foreign_repo_gate`, `tests.test_lifecycle_path_census`, `tests.test_refusal_route_census`, `tests.test_full_measurements_contract`, `tests.test_host_gate_route_census` and `tests.test_version_consistency` pass.

#### Edge cases

- A declared command typed with one more argument holds all slots.
- A `full-gate-run-v1` record keeps its exact keys; class and limit are not written into it, so `gate-reuse` reads old and new records alike.
- `light` in a pool of one slot takes that slot and does not refuse.

#### Test scenarios

- **Unit:** The reader returns (`argv`, `heavy`, none) for three keys and (`argv`, `light`, 60) for five, and names the bad field otherwise.
- **Integration:** In a scratch repository a declared `light` gate reads one held slot from inside itself, through `gate-run` and through the staged gate.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-8, IMPL-9, IMPL-13

### IMPL-8: a declared limit ends the gate and what it started, and says so

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-10`
**Severity/Priority:** medium
**Workstream:** C — repository gate declaration
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_host_gate_lock 42.8 s, tests.test_round_evidence 162.9 s, tests.test_foreign_repo_gate 38.7 s, tests.test_protected_workspace 13.7 s

#### Context

The path is `gate-run` or the staged gate → `host_gate_lock.spawn` → the gate's exit status. **Cause:** `spawn` starts every held gate and waits with no bound; only the wait for a slot has one. Ending a gate signals one process, because the gate shares its holder's process group, so its children go on. A gate that hangs therefore keeps its slots until somebody kills it, and after an hour every waiting session reads `HOST_GATE_BUSY`.

**Owner after the repair:** `spawn` owns how a gate ends. **Deleted:** the statements in the module docstring and in `references/full-measurements.md` that a gate's own processes can outlive the slots, for this ending.

#### Reading at guide time

The reading runs `gate-run` of `tools/round_evidence.py` with a declared limit of 3 seconds; `tools/host_gate_lock.py` `spawn` waits for the gate.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-10` — Read how: `python3 -c "import json,os,subprocess as S,sys,tempfile,time;from pathlib import Path;k=Path.cwd();h=Path(tempfile.mkdtemp()).resolve();r=h/'r';out=h/'out';E={**os.environ,'PLUMBRULE_HOST_GATE_LOCK':str(h/'l.lock'),'PLUMBRULE_HOST_GATE_SLOTS':'6','PLUMBRULE_HOST_GATE_HOLDER':'','OUT':str(out)};X=lambda *a:S.run(a,cwd=r,env=E,capture_output=True,text=True);g=lambda *a:X('git','-c','user.name=a','-c','user.email=a@b','-c','core.hooksPath='+os.devnull,*a);(r/'.plumbrule').mkdir(parents=True);g('init','-q');(r/'gate.py').write_text('import os,subprocess as s,sys,time,pathlib as p;c=s.Popen([^sleep^,^90^]);p.Path(os.environ[^OUT^]).write_text(str(c.pid));time.sleep(int(sys.argv[1]))'.replace('^',chr(39)));D=lambda n:((r/'.plumbrule'/'integration-gate.json').write_text(json.dumps({'schema':'plumbrule-integration-gate-v1','argv':['python3','gate.py',n],'reason':'one core','lock_class':'light','limit_seconds':3})),g('add','-A'),g('commit','-qm','x'));Z=lambda p:S.run(['kill','-0',p],capture_output=True).returncode==0;M=lambda n:(D(n),(t:=time.time()),(x:=X('python3',str(k/'tools/round_evidence.py'),'gate-run','--root',str(r),'--gate','full regression','--log',str(h/(n+'.log')),'--','python3','gate.py',n)),(s:=time.time()-t),(p:=out.read_text()),{'exit 0':x.returncode==0,'ended by 18 s':s<18,'child still runs':Z(p),'HOST_GATE_LIMIT line':{'HOST_GATE_LIMIT:'}<=set(x.stderr.split())},S.run(['kill',p],capture_output=True))[5];print({'runs 20 s, limit 3 s':M('20'),'runs 1 s, limit 3 s, exit 0':M('1')['exit 0']})"` — from the toolkit root; about 25 s

Value at emission: `{'runs 20 s, limit 3 s': {'exit 0': True, 'ended by 18 s': False, 'child still runs': True, 'HOST_GATE_LIMIT line': False}, 'runs 1 s, limit 3 s, exit 0': True}` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: `{'runs 20 s, limit 3 s': {'exit 0': False, 'ended by 18 s': True, 'child still runs': False, 'HOST_GATE_LIMIT line': True}, 'runs 1 s, limit 3 s, exit 0': True}`

#### What to do

1. `spawn` takes an optional limit, counted from the start of the gate and not from the queue. Past it, the gate and every process it started get SIGTERM, then SIGKILL after the present grace.
2. The caller prints one line that begins with `HOST_GATE_LIMIT:` and names the command, the limit and the elapsed time, and exits with a documented status of its own. That status is not 75, 78 or 130: those say that the gate did not run.
3. The ending is never a pass and never a record: `gate-run` prints no `full-gate-run-v1` record for it, so `gate-reuse` has nothing to admit. The staged gate returns the status and commits nothing. The log stays and the line names it.
4. To reach the children, a gate **with a limit** gets its own process group. The holder then passes on what a terminal sends to the group today: Ctrl-C, Ctrl-Z and the continue after it. A gate **without a limit** starts exactly as today.
5. Pass the declared limit from both callers. Update the module docstring, the paragraph "One gate block per host" of `references/full-measurements.md`, and the exit-status sentence of `CLAUDE.md`.
6. Keep each new test under two seconds of gate time: a limit of one second is enough.

Reuse: `_end`, `_deferred`, `_handled` and `STOP_GRACE_SECONDS`; the `HostGateCase` helpers in `tests/test_host_gate_lock.py`.

#### Scope

- Files: `tools/host_gate_lock.py`, `tools/round_evidence.py`, `tools/lifecycle_gate_dispatch.py`, `references/full-measurements.md`, `CLAUDE.md`, `tests/test_host_gate_lock.py`, `tests/test_round_evidence.py`, `tests/test_foreign_repo_gate.py`, `tests/refusal_routes_round_evidence.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-10 reading above prints its target.
- [ ] judgment: **Invariant test:** when a gate ends at its limit, no process it started is alive and its slots are free, and the result is neither a pass nor "did not run". The test covers a gate that ignores SIGTERM and a gate with a child and a grandchild.
- [ ] judgment: A gate that ends in time is not touched, and neither is a child it left. A gate without a limit keeps its holder's process group.
- [ ] judgment: With a limit, SIGINT to the holder ends the gate, and a stop and a continue of the holder stop and continue the gate.
- [ ] judgment: A gate inside another holder is ended at its limit, and the outer holder keeps its slots.
- [ ] judgment: `gate-reuse` over a report that quotes such a run admits nothing.
- [ ] judgment: In one pass, `tests.test_host_gate_lock`, `tests.test_round_evidence`, `tests.test_foreign_repo_gate`, `tests.test_protected_workspace`, `tests.test_refusal_route_census` and `tests.test_full_measurements_contract` pass.

#### Edge cases

- Waiting an hour for a slot does not use up the limit.
- A gate that ends in the same moment as its limit has one outcome, not two.
- A process that detached into its own session is outside the promise, and the documents say so.

#### Test scenarios

- **Unit:** `spawn` with a limit of one second returns the limit outcome for `sleep 30` and the gate's own status for `exit 3`.
- **Integration:** `gate-run` with a declared limit writes `HOST_GATE_LIMIT:` to stderr, prints nothing on stdout, exits with the documented status, and the next `gate-run` gets the slots at once.

#### Dependencies

- Blocked by: IMPL-7
- Blocks: IMPL-9, IMPL-13

### IMPL-9: the inline route runs the declared command

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-11`
**Severity/Priority:** medium
**Workstream:** C — repository gate declaration
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_lifecycle_gate_dispatch 173.5 s, tests.test_foreign_repo_gate 38.7 s, tests.test_finding_guard_2 36.4 s

#### Context

The path is `--commit-index --inline-repair` or `--targeted-gate` → `gated_commit` → `targeted_gate` → a commit. **Cause:** the route decides for itself what the target's tests are (file names and imports) and how they start (a `unittest` class or a `__main__` block). The declaration answers both, and the staged route in the same file already reads it. The command line adds a second block: the opt-in hint names `--allow-project-gate`, and `--commit-index` refuses that flag.

**Owner after the repair:** the declaration, where HEAD holds one. **Deleted:** the "cannot be run" branch as a dead end, and the `__main__`-script shape of `_run_test_file`. The planner looked for an undeclared repository that needs that shape and found none: source claim 4 above.

#### Reading at guide time

The reading runs both gated commit forms of `tools/lifecycle_gate_dispatch.py` in scratch repositories.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-11` — Read how: `python3 -c "import json,os,shutil,subprocess as S,tempfile;from pathlib import Path;k=Path.cwd();h=Path(tempfile.mkdtemp()).resolve();r=h/'r';q=chr(96);b=chr(124);N=chr(10);E={**os.environ,'PLUMBRULE_HOST_GATE_LOCK':str(h/'l.lock'),'PLUMBRULE_HOST_GATE_HOLDER':'','PLUMBRULE_ALLOW_PROJECT_GATE':'','REFRESH_ALLOW_PACKAGE_SCRIPTS':''};X=lambda *a,**e:S.run(a,cwd=r,env={**E,**e},capture_output=True,text=True);g=lambda *a:X('git','-c','user.name=a','-c','user.email=a@b','-c','core.hooksPath='+os.devnull,*a);row=lambda *c:b+b.join(' '+x+' ' for x in c)+b;f='docs/audits/operator-findings-20261222-1000-x.md';src=N.join(['# Operator findings','','## Findings',row('ID','Severity','Area','Finding'),row(*['---']*4),row('OP-01','medium','app','X is 1 in '+q+'scripts/app.py'+q+'; make it 2'),'','## Expected effects',row('Finding','Observable','Read how','Value at emission'),row(*['---']*4),row(q+f+'#OP-01'+q,'X',q+'python3 scripts/app.py'+q,'1; target: 2'),'','## Handoff','- Source: '+q+'operator request'+q,'- Scope: '+q+'OP-01'+q,'- State: '+q+'reviewed'+q,'- Evidence: '+q+'HEAD'+q,'- Next: '+q+'none'+q,'']);plain='import app'+N+'assert app.X == 2'+N;unit='import unittest,app'+N+'class T(unittest.TestCase):'+N+' def test_x(self):'+N+'  self.assertEqual(app.X,2)'+N;W=lambda p,t:((r/p).parent.mkdir(parents=True,exist_ok=True),(r/p).write_text(t));D='plumbrule-integration-gate-v1';Q=lambda test,declared,value,*flag,**e:(shutil.rmtree(r,ignore_errors=True),r.mkdir(),g('init','-q'),g('config','user.name','a'),g('config','user.email','a@b'),W('scripts/app.py','X = 1'+N),W('scripts/test_app.py',test),W(f,src),declared and W('.plumbrule/integration-gate.json',json.dumps({'schema':D,'argv':['python3','scripts/test_app.py'],'reason':'plain script'})),g('add','-A'),g('commit','-qm','base'),W('scripts/app.py','X = '+value+N),g('add','-A'),(h/'m').write_text('fix'),(x:=X('python3',str(k/'tools/lifecycle_gate_dispatch.py'),'--root',str(r),'--commit-index','--inline-repair',f+'#OP-01','--message-file',str(h/'m'),*flag,**e).returncode),[x,int(g('rev-list','--count','HEAD').stdout)-1])[-1];Y={'PLUMBRULE_ALLOW_PROJECT_GATE':'1'};print({'plain script, declared, opted in by environment':Q(plain,1,'2',**Y),'by --allow-project-gate':Q(plain,1,'2','--allow-project-gate'),'not opted in':Q(plain,1,'2'),'declared gate red':Q(plain,1,'3',**Y),'plain script, undeclared':Q(plain,0,'2',**Y),'unittest, undeclared':Q(unit,0,'2')})"` — from the toolkit root

Value at emission: `{'plain script, declared, opted in by environment': [1, 0], 'by --allow-project-gate': [1, 0], 'not opted in': [1, 0], 'declared gate red': [1, 0], 'plain script, undeclared': [1, 0], 'unittest, undeclared': [0, 1]}` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: the first two read `[0, 1]`, the other four unchanged

#### What to do

1. In `targeted_gate`, where HEAD holds a declaration, run the declared command once instead of choosing modules, with its class and limit and through the staged gate's own opt-in. The readers that the staged paths select still run after it.
2. A staged set that holds only lifecycle and documentation paths runs no declared command, as the staged route today.
3. Keep bytecode out of the tree while the declared command runs, as the targeted gate does for modules. Without it a green gate in a tree with no ignore rule ends as `COMMIT_SUBJECT_CHANGED`.
4. The two gated forms of `--commit-index` accept the opt-in flag in both spellings that the hint names. The plain form runs no gate and keeps refusing it.
5. Without a declaration, `unittest` modules run as today and need no opt-in. A test file that defines no `unittest.TestCase` is refused, and the refusal names the declaration as the way out. Remove the `__main__`-script shape with its tests in `tests/test_lifecycle_gate_dispatch.py`.
6. In `references/inline-repair.md`, replace the sentence on what the targeted gate runs. Bound, trailer, single attempt and `landed` row stay word for word. The file does not grow (4,132 B).
7. Fund the package's code: shorten the history comments beside `GATE_COMMANDS` and the docstrings of the functions you change. Keep every reason a reader still needs.

Reuse: the reader of IMPL-7; `project_execution_consent` and `CONSENT_HINT`; the declared-gate runner of the staged route.

#### Scope

- Files: `tools/lifecycle_gate_dispatch.py`, `references/inline-repair.md`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_foreign_repo_gate.py`
- New files: none
- Pinned text: `cannot be run`
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-11 reading above prints its target: the first two read `[0, 1]`, the other four are unchanged.
- [ ] judgment: **Invariant test:** the gate that admits a small fix is the one the repository declares; where none is declared, it is the `unittest` selection of today. Both forms, `--inline-repair` and `--targeted-gate`, are covered.
- [ ] judgment: Refused with HEAD and the index unchanged: no opt-in, a red gate, a gate ended at its limit, a declaration that is staged but not at HEAD, and anything outside the inline bound.
- [ ] judgment: A declared gate that writes bytecode into a tree with no ignore rule still commits.
- [ ] judgment: This repository commits no declaration, so its own targeted gate selects the same modules as before.
- [ ] judgment: At the end of this agent's work `tools/round_evidence.py`, `tools/lifecycle_gate_dispatch.py` and `tools/host_gate_lock.py` together measure at most 440,000 B (438,519 B at the base).
- [ ] judgment: In one pass, `tests.test_lifecycle_gate_dispatch`, `tests.test_foreign_repo_gate`, `tests.test_gate_depth` and `tests.test_finding_guard_2` pass.

#### Edge cases

- An undeclared pytest-style file is refused and the message names `.plumbrule/integration-gate.json`.
- The declared command runs once, even when the staged paths reach many modules.
- An opt-in in the environment and one on the command line behave the same.

#### Test scenarios

- **Unit:** With a declaration at HEAD, `targeted_gate` launches exactly one process beside the readers: the declared argv.
- **Integration:** In a scratch repository with a plain-script test, a declaration and an opt-in, `--commit-index --inline-repair` makes one commit with its trailer; with a red script it makes none.

#### Dependencies

- Blocked by: IMPL-7, IMPL-8
- Blocks: IMPL-12

### IMPL-10: the guardian takes in, commissions and answers

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-01`
**Severity/Priority:** high
**Workstream:** D — roles, release and repair rules
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_toolkit_repair_contract 0.5 s, tests.test_lightweight_contract 27.0 s, tests.test_continuous_mode_contract 1.1 s

#### Context

**Cause:** the contract decides who does the work from the size of the fix. §8 item 2 sends an inline-sized fix into the guardian's worktree, and §6 tells a busy guardian to drain its inbox between its own steps. Its reason for a separate session, a clean context, does not depend on size. `toolkit-repair` step 6 decides the same thing again and names no session, and `references/inline-repair.md` speaks only of "the orchestrator".

**Owner after the repair:** `references/guardian-mode.md` §8 says who works where. `toolkit-repair` says what the ten steps are. **Deleted:** the inline clause of §8 item 2, the busy-guardian rule of §6, and the safety-boundary bullet about the guardian's own cycle.

#### Reading at guide time

The reading counts clauses in `references/guardian-mode.md`.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-01` — Read how: `python3 -c "from pathlib import Path;c=lambda p,*w:sum(' '.join(Path(p).read_text().split()).count(x) for x in w);r=lambda p:[c(p,'own isolated worktree','between delivery steps','before starting delivery','own toolkit cycle'),c(p,'in its own tmux session')];print(r('references/guardian-mode.md'))"` — from the toolkit root; proxy: whitespace-folded literal clauses; negative control: `references/continuous-mode.md` in place of the subject → [0, 0]

Value at emission: `[4, 0]` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: first number 0, second at least 1

#### What to do

1. In `references/guardian-mode.md` §6 and §8, the guardian takes in, commissions and answers. It edits nothing, runs no gate and integrates nothing. Creating the isolated worktree and writing the brief are part of the commission.
2. Every admitted fix runs in its own tmux session, in an isolated worktree, with guardian mode off for itself. A small one starts from a short brief: symptom, evidence, finding, required result, limits. It follows `references/inline-repair.md` and needs no specification (`G-467`). A larger one is a full `review-cycle`. `toolkit-repair` steps 2 to 9 run in that session.
3. The commission carries the request IDs it answers. When the session has released, stopped or blocked, it tells the guardian with the bridge's ordinary `report` message, after a `start` that gives it the current binding. The guardian then sends the reporter the final answer. The bridge gains no command.
4. A guardian whose runtime cannot start a session says so and hands the commission to the operator.
5. In `toolkit-repair/SKILL.md` steps 1 and 6, and in the opening of `references/inline-repair.md`, name the commissioned session where the text now leaves the actor open.
6. Keep word for word: the opt-out, `guardian: off — toolkit target`, and the `backlog-intake` stop of §8 item 2 with its two clauses, which `BacklogIntakeTriageTests` reads.

Reuse: the present sentence on the dedicated tmux session of a full cycle; it now covers every fix.

#### Scope

- Files: `references/guardian-mode.md`, `toolkit-repair/SKILL.md`, `references/inline-repair.md`, `tests/test_toolkit_repair_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-01 reading above prints its target: the first number is 0, the second at least 1.
- [ ] judgment: No sentence in the three files still gives the guardian delivery work, a gate, an edit or an integration. The verifier reads all three for it.
- [ ] judgment: A peer message is still neither an approval nor a commission outside the toolkit repository.
- [ ] judgment: The text says how the guardian learns the end of a commission, and names only existing bridge commands.
- [ ] judgment: In one pass, `tests.test_toolkit_repair_contract`, `tests.test_lightweight_contract` and `tests.test_continuous_mode_contract` pass, with no new wording test.

#### Edge cases

- A commissioned session that finds a replaced guardian reads the current binding again and still reports.
- With the opt-out nothing changes, and the operator is the reporter's address as today.

#### Test scenarios

- **Unit:** not testable, and why: the role is an instruction to a model; the reading and the verifier's reading of the three files are its check.
- **Integration:** not testable, and why: the first real commission is the operating proof; the hand-back records it.

#### Dependencies

- Blocked by: IMPL-4
- Blocks: IMPL-11

### IMPL-11: the session that delivered a fix releases it, one release at a time

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-02`
**Severity/Priority:** high
**Workstream:** D — roles, release and repair rules
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_guardian_host 1.5 s, tests.test_guardian_register 14.8 s, tests.test_toolkit_repair_contract 0.5 s, tests.test_host_gate_route_census 0.6 s

#### Context

**Cause:** who may release is decided by the role of one process, not by who delivered the fix, so a dead guardian stops a ready release. Four places decide it: `references/guardian-mode.md` §9 and §10, `toolkit-repair` steps 8 and 9, the owner-session paragraph, and the bridge, which tests for the bound guardian before it asks GitHub. Serialization is only a side effect of there being one such process.

**Owner after the repair:** `toolkit-repair` step 9 says who releases, and `references/guardian-mode.md` §9 says how. Neither repeats the other. **Deleted:** the guardian's release acts in §8 item 3, §9 and §10; the batch rule in §2 and §9; the owner-session paragraph and its failure row; and the bridge commands `gh-login` and `gh-owner`. Nothing needs them: they existed for the guardian's own release, and only §4, §9 and tests name them.

#### Reading at guide time

The reading asks `tools/guardian_host.py` for its identity commands on a private tmux server, and reads the owner in step 9 of `toolkit-repair/SKILL.md`.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-02` — Read how: `python3 -c "import os,shutil,subprocess as S,sys,tempfile,time;from pathlib import Path;sys.path.insert(0,'.');from tests.test_guardian_host import runtime_record as Q;from tests.test_toolkit_repair_contract import steps,SKILL_PATH;h=Path(tempfile.mkdtemp()).resolve();b=h/'bin';b.mkdir();shutil.copy(shutil.which('tmux'),b/'codex');new=os.path.abspath('tools/guardian_host.py');E={'HOME':str(h),'TMUX_TMPDIR':str(h),'PATH':str(b)+':'+os.environ['PATH']};T=lambda *a:S.run(['tmux',*a],env=E,capture_output=True,text=True).stdout.strip();R=lambda n:((p:=h/n),(p/'references').mkdir(parents=True),[(p/x).touch() for x in ('version.txt','references/guardian-mode.md','references/finding_guard.py')])[0];B=lambda e,*a,t=new,r='a':S.run([sys.executable,t,'--root',str(h/r),*a],env={**E,**e},cwd=h/r,capture_output=True,text=True);U=lambda n:'00000000-0000-4000-8000-00000000000'+str(n);G=lambda n,t=new,r='a':(T('kill-session','-t','=plumbrule-guardian'),T('new-session','-d','-s','plumbrule-guardian','-c',str(h/r),'-e','PLUMBRULE_GUARDIAN=codex-'+str(n)*32,str(b/'codex'),'wait-for','x'),time.sleep(.6),(e:={**Q(h,h/r,'codex',U(n)),'TMUX_PANE':T('display','-p','-t','=plumbrule-guardian:','#{pane_id}'),'PLUMBRULE_GUARDIAN':'codex-'+str(n)*32}),B(e,'bind',t=t,r=r))[3];R('a');c=Q(h,h/'a','codex',U(9));g=G(1);(b/'gh').write_text('#!/bin/sh'+chr(10)+'echo owner');(b/'gh').chmod(0o755);v=lambda e:[B(e,x).returncode==0 for x in ('gh-login','gh-owner')];w=lambda t:' '.join(t.split('Owner:')[1].split('.')[0].replace(chr(96),'').split());o={'identity checks only the guardian can run':sum(x and not y for x,y in zip(v(g),v(c))),'owner of the release':[w(t) for n,l,t in steps(SKILL_PATH.read_text()) if n==9][0]};T('kill-server');print(o)"` — from the toolkit root; needs tmux; proxy: the text from `Owner:` to the first full stop of the step numbered 9; negative control: the step numbered 10 → the session of step 1, sending it to the reporter

Value at emission: `{'identity checks only the guardian can run': 2, 'owner of the release': "the coordinator, under G-162's release authority in the owner case; otherwise a pull request under G-423"}` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: 0, and the owner is the session that delivered the fix, no longer the coordinator

#### What to do

1. In `toolkit-repair/SKILL.md`, the owner of step 9 is the session that delivered the fix, after its own green release gate and replay. Step 8 has the same owner. Adjust the `G-162` bullet; its register path stays.
2. Rewrite §9 for that session. It reads `gh api user --jq .login` and `gh api repos/mkoslacz/claude-skills --jq .owner.login` itself, again before each outward act. An unknown login blocks every outward act. When the check does not read the owner, the session opens the pull request of §10.
3. **One release at a time, with what exists.** The slot pool is freed by the kernel when its holder ends, so a dead releaser holds nobody. Before its release gate a session reads `host_gate_lock.py status`; a holder whose purpose names a release means wait. The release then runs as one held block, `--lock-class heavy` with a purpose that names the version: fetch, build on the released commit, take the next free patch number, run the gate, check the identity, push fast-forward, tag, publish.
4. A push that is refused means another release won: fetch, build on it, take the next free number, run the gate again. A release that is still waiting gives way to a blocking hotfix (`G-426`) and starts again from the fetch.
5. Keep: patch versions only, a green gate at the release commit, fast-forward only, no force push. A minor or major version needs the operator's words typed in the releasing session.
6. In `tools/guardian_host.py`, remove both identity commands, their two `match` shapes and the `gh` call. Update `tests/test_guardian_host.py` (`test_guardian_role_is_bound_and_only_its_identity_checks_run`, `test_report_only_denies_other_operations_no_host_no_launch` and the refused shapes) and the command list in `tests/test_toolkit_repair_contract.py`.

Reuse: `host_gate_lock.py status` and `run --purpose`; add no lock, marker file or registry. A line of these documents that shows the wrapper carries `--lock-class heavy`, or the route census refuses it.

#### Scope

- Files: `references/guardian-mode.md`, `toolkit-repair/SKILL.md`, `tools/guardian_host.py`, `tests/test_guardian_host.py`, `tests/test_guardian_register.py`, `tests/test_toolkit_repair_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-02 reading above prints its target: 0 identity checks belong to the guardian alone, and the owner of the release is the session that delivered the fix.
- [ ] judgment: One place says who releases and one says how. No sentence still gives a release act to the guardian or to "the coordinator", and no batch rule or owner-session rule is left.
- [ ] judgment: The text covers two sessions ready at once, a hotfix that arrives between them, a refused push, and a releaser that died, each in one step the reader can follow.
- [ ] judgment: `gh-login` and `gh-owner` are refused as unknown commands, and `tools/guardian_host.py` is smaller than at the start of the wave.
- [ ] judgment: (coordinator, after integration; the writer reports it as pending for `final-integration`) The release rehearsal of `## Coordinator steps after integration` passed and its record is in the implementation report.
- [ ] judgment: In one pass, `tests.test_guardian_host`, `tests.test_guardian_register`, `tests.test_toolkit_repair_contract` and `tests.test_host_gate_route_census` pass.

#### Edge cases

- An unknown login blocks the push, the tag, the release and the pull request alike.
- The same version number chosen by two sessions is published once.

#### Test scenarios

- **Unit:** The bridge refuses `gh-login` and `gh-owner` for the guardian and for a client, and starts no `gh` process.
- **Integration:** The rehearsal with two clones of a scratch bare origin; it needs real processes and Git, so it is a coordinator step and not a suite test.

#### Dependencies

- Blocked by: IMPL-4, IMPL-10
- Blocks: IMPL-12

### IMPL-12: repairs start from the cause: the new rules replace the census

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-07`
**Severity/Priority:** medium
**Workstream:** D — roles, release and repair rules
**Wave:** 2
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_toolkit_repair_contract 0.5 s, tests.test_lightweight_contract 27.0 s, tests.test_skill_payload_budget 0.7 s, tests.test_finding_guard_2 36.4 s

#### Context

**Cause:** the procedure looks for other places with the same spelling, not for the cause. Step 3 asks where the text occurs, and its stop condition turns "no sweep found" into `singular`. Steps 2 to 4 have one owner who reproduces, counts, reviews and, in blocker mode, returns patches, so the diagnosis starts from a patch (source E-10).

**Owner after the repair:** `toolkit-repair` steps 3, 4 and 6 carry the rules the operator accepted. `references/finding-class.md` keeps the form of a class clause. **Deleted:** the census procedure of step 3 (the seed sentence, "no bounded sweep exists", "scopes the prior fix's sites") and the matching entries of `STEP_OBLIGATIONS`.

#### Reading at guide time

The reading counts phrases in `toolkit-repair/SKILL.md` and the bytes of that file, `references/guardian-mode.md` and `references/inline-repair.md`.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-07` — Read how: `python3 -c "from pathlib import Path;F=('toolkit-repair/SKILL.md','references/guardian-mode.md','references/inline-repair.md');c=lambda p,*w:sum(' '.join(Path(p).read_text().lower().split()).count(x)>0 for x in w);r=lambda p,*a:[c(p,'which fact did the toolkit decide wrongly','is the check needed','what does this repair delete','which other lawful input breaks next','open root finding','the second failure of a class','never the proposed patch','states the invariant'),c(p,'the census seed in','no bounded sweep exists','a card citing such a finding scopes'),sum(Path(x).stat().st_size for x in (p,*a))];print(r(*F))"` — from the toolkit root; proxy: lower-cased, whitespace-folded literal phrases; negative control: `references/finding-class.md` alone → [0, 0, 4424]

Value at emission: `[0, 3, 45830]` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: 8, 0, and at most 45830

#### What to do

1. Replace the text of steps 3, 4 and 6 of `toolkit-repair/SKILL.md` with these rules. Do not put them beside the old ones.
   - **Two lanes.** *Unblock*: a small patch may ship, marked as temporary, with an open root finding. *Source*: a separate session removes the cause and that patch together.
   - **The second failure of a class** opens the source lane. Until the cause is gone, no feature lands in that area.
   - **Four questions:** Which fact did the toolkit decide wrongly, and who else decides it on their own? Is the check needed, and what does it protect? What does this repair delete? Which other lawful input breaks next?
   - **A fresh agent diagnoses.** It gets the symptom and the evidence, never the proposed patch, including one the reporter sent.
   - **The regression test states the invariant,** not only the reported case.
   - A single, first-time defect gets a simple fix, with no lane and no extra step.
2. Keep: ten steps, each with an owner and a stop condition; `## Blocker mode`; the delete-first order and its `**Chain shape:**` words; the `Prior fix:` clause and the class form, which the readers need. A related finding with one instance left uses the class form (IMPL-5).
3. In `references/inline-repair.md`, one clause: the `landed` row of a temporary patch closes the symptom's finding and never the root finding.
4. In `references/guardian-mode.md` §8, remove what now repeats the lanes.
5. In `tests/test_toolkit_repair_contract.py`, replace the entries of `STEP_OBLIGATIONS` for the changed steps, and follow a changed label of step 3 through `STEPS` and `prior_fix_placement_defects`. The entries name what the readers need; add no test for the new wording.
6. Work this card last and trim until the three files together are no larger than before.

Reuse: the operator's own words in `docs/specs/source-repair-program-20261222-2140.md` `### Repair rules (topic 5)`.

#### Scope

- Files: `toolkit-repair/SKILL.md`, `references/inline-repair.md`, `references/guardian-mode.md`, `tests/test_toolkit_repair_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-07 reading above prints its target: 8, 0, and at most 45,830.
- [ ] judgment: The verifier finds no old rule left beside a new one, in the three files and in the skill's own description.
- [ ] judgment: A temporary patch without an open root finding is still refused by the text, and OP-08's comparison is the only new check.
- [ ] judgment: `toolkit-repair` still has ten steps in order, each with an owner and a stop condition, and the section readers of its contract test pass.
- [ ] judgment: In one pass, `tests.test_toolkit_repair_contract`, `tests.test_lightweight_contract`, `tests.test_skill_payload_budget` and `tests.test_finding_guard_2` pass.

#### Edge cases

- A first-time defect takes no lane and no extra step.
- A reporter's patch is kept as evidence and is not shown to the diagnosing agent.

#### Test scenarios

- **Unit:** `step_defects`, `rule_defects` and `prior_fix_placement_defects` return no defect over the shipped text.
- **Integration:** not testable, and why: whether a session follows the rules shows only in its next repairs; the verifier reads the text.

#### Dependencies

- Blocked by: IMPL-5, IMPL-9, IMPL-11
- Blocks: nothing

### IMPL-13: `close-round` runs the declared command with its class and limit

**Source:** `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09`
**Severity/Priority:** high
**Workstream:** E — close-round
**Wave:** 3
**Reasoning tier:** standard
**Gate reader:** tests/test_runtime_execution_contract.py
**Critical business path:** none — `docs/plumbrule/critical-paths.md` records no running application
**Test baseline:** 7,631 tests across 196 modules, `python3 tools/concurrent_test_run.py` at `0478d772ac815873f204565301a8b744e155f6e9`, every module exit 0 (this host's gate-timing log). `015a7327` adds only documents to that commit. Historical; the seconds size the run and are no threshold. modules: tests.test_wave_driver 220.1 s, tests.test_wave_driver_2 463.4 s, tests.test_refusal_route_census 11.1 s, tests.test_runtime_execution_contract 10.1 s, tests.test_skill_behaviour 16.7 s, tests.test_implementation_authorship 20.3 s

#### Context

This is the second half of OP-09. It starts after 16.13.8 is merged, because it changes two files that release owns. The path is `close-round` → `require_gate_command_for_root` → `target_gate_arguments` → `gate-run`. **Cause:** as in IMPL-7. `close-round` passes no class, takes its command from the command line, and sends the caller to copy it out of `CLAUDE.md`.

**Owner after the repair:** the declaration, read by IMPL-7's reader at the round's base. **Deleted:** the advice to copy the command where a declaration exists, and the sentence "two full gate blocks never run at once regardless of checkout" (source C-06).

#### Reading at guide time

The reading asks `close-round` of `tools/wave_driver.py` whether it still wants the command.

`docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09` — Read how: `python3 -c "import json,os,subprocess as S,sys,tempfile;from pathlib import Path;k=Path.cwd();h=Path(tempfile.mkdtemp()).resolve();r=h/'r';out=h/'out';E={**os.environ,'PLUMBRULE_HOST_GATE_LOCK':str(h/'l.lock'),'PLUMBRULE_HOST_GATE_SLOTS':'6','PLUMBRULE_HOST_GATE_HOLDER':'','PLUMBRULE_ALLOW_PROJECT_GATE':'1','OUT':str(out)};X=lambda *a:S.run(a,cwd=r,env=E,capture_output=True,text=True);g=lambda *a:X('git','-c','user.name=a','-c','user.email=a@b','-c','core.hooksPath='+os.devnull,*a);(r/'.plumbrule').mkdir(parents=True);g('init','-q');(r/'gate.py').write_text('import json,os,pathlib as p;L=p.Path(os.environ[^PLUMBRULE_HOST_GATE_LOCK^]);r=[json.loads(t) for f in L.parent.glob(^*slot-*^) if (t:=f.read_text())];p.Path(os.environ[^OUT^]).write_text(r[0][^class^]+str(r[0][^slots^]))'.replace('^',chr(39)));(r/'app.py').write_text('X = 1');f=r/'.plumbrule'/'integration-gate.json';base={'schema':'plumbrule-integration-gate-v1','argv':['python3','gate.py'],'reason':'one core'};D=lambda d:(g('reset','-q','--hard'),f.write_text(json.dumps(d)) if d else f.unlink(missing_ok=True),g('add','-A'),g('commit','-qm','x','--allow-empty'));P=lambda:out.read_text() if out.exists() else 'did not run';n=iter(range(99));run=lambda *a:(out.unlink(missing_ok=True),X('python3',str(k/'tools/round_evidence.py'),'gate-run','--root',str(r),'--gate','full regression','--log',str(h/(str(next(n))+'.log')),'--',*a),P())[2];stg=lambda:(out.unlink(missing_ok=True),(r/'app.py').write_text('X = 2'),g('add','-A'),X('python3',str(k/'tools/lifecycle_gate_dispatch.py'),'--root',str(r),'--internal-python-integration'),P())[4];cls=lambda:{'WAVE_DRIVER_FOREIGN_GATE_COMMAND:'}<=set(X('python3',str(k/'tools/wave_driver.py'),'close-round','1','run-x','--root',str(r)).stderr.split());D({**base,'lock_class':'light','limit_seconds':60});o={'light declared':{'gate-run':run('python3','gate.py'),'another argv':run('python3','gate.py','x'),'staged gate':stg(),'close-round asks for the command':cls()}};D(base);o['three keys']={'gate-run':run('python3','gate.py'),'staged gate':stg()};D(None);o['undeclared']={'gate-run':run('python3','gate.py'),'close-round asks for the command':cls()};print(o)"` — from the toolkit root

Value at emission: `{'light declared': {'gate-run': 'heavy6', 'another argv': 'heavy6', 'staged gate': 'did not run', 'close-round asks for the command': True}, 'three keys': {'gate-run': 'heavy6', 'staged gate': 'heavy6'}, 'undeclared': {'gate-run': 'heavy6', 'close-round asks for the command': True}}` at `7a53b10f` (source), re-measured as the same value at `015a7327`; target: under `light declared` both gates read `light1` and `close-round` no longer asks; every other value unchanged

#### What to do

1. In `tools/wave_driver.py`, when `--gate-command` is absent and the target is not this toolkit, `close-round` takes the declared command, final or not. It reads the declaration at the round's base, so work of the round cannot choose its own gate, and it passes that base to `gate-run` with `--declared-at`.
2. The declared command needs the staged gate's opt-in. The refusal names only spellings that `close-round` accepts: today's hint also names a flag it does not have.
3. **Order of refusals.** The reading calls `close-round` for a run that does not exist. A target that declares nothing at HEAD keeps today's refusal, before the run is read. With a declaration at HEAD but none at the round's base, the same refusal follows once the run is read.
4. An explicit `--gate-command` works as today. When it equals the declared command, `gate-run` applies the class and the limit by itself.
5. Reword the refusal `WAVE_DRIVER_FOREIGN_GATE_COMMAND`: declare the gate, or pass the command. It still names both in its `Next:`. Update `tests/test_wave_driver_2.py` and, if a site moves, `tests/refusal_routes_wave_driver.py`.
6. In `references/full-measurements.md`, the paragraph on `close-round --final --gate-command` names the declaration first. In `CLAUDE.md`, complete the paragraph IMPL-7 rewrote.
7. **Last edit of the wave.** In `references/runtime-execution.md` `## Cross-invocation concurrency`, replace the machine-contention rule. A `heavy` gate never runs beside another gate. A repository's declared `light` or `medium` gates may overlap, up to the slot pool, because the rule's reason is a saturated host and the pool already decides that. The table rows follow. Keep the file's size: count the bytes before and after. Change the two matching constants and assertions in `tests/test_runtime_execution_contract.py` in place.

Reuse: IMPL-7's reader; `project_execution_consent`; `next_step` and `_driver`; the close-round fixture of `tests/test_wave_driver_2.py`.

#### Scope

- Files: `tools/wave_driver.py`, `references/runtime-execution.md`, `references/full-measurements.md`, `CLAUDE.md`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/refusal_routes_wave_driver.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Pinned text: `WAVE_DRIVER_FOREIGN_GATE_COMMAND`
- Omitted on purpose: `tools/round_evidence.py` and `tools/lifecycle_gate_dispatch.py`, which the finding's Area names too; IMPL-7 finished them in wave 1
- Dependencies: none added

#### Definition of Done

- [ ] judgment: The OP-09 reading above prints its full target.
- [ ] judgment: **Invariant test:** the gate step of a close is the one the repository had declared before the round began. A `close-round` test shows the declared command, class and limit in its gate step, and a second case shows that a declaration changed by the round's own commit is not used.
- [ ] judgment: Without the opt-in, `close-round` stops before any step and names a spelling that works; that spelling is run in the test.
- [ ] judgment: A gate ended at its limit fails the gate step, and the step names `HOST_GATE_LIMIT:`.
- [ ] judgment: This toolkit's own close, with no declaration, runs its implicit gate as before.
- [ ] judgment: `references/runtime-execution.md` has the size it had at the start of the wave, and `python3 tools/context_budget_rerecord.py check --root .` reports 0 files changed.
- [ ] judgment: `tools/wave_driver.py` grows by at most 1,300 B over the wave's base, and `python3 tools/skill_payload_budget.py` exits 0.
- [ ] judgment: In one pass, `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_refusal_route_census`, `tests.test_runtime_execution_contract`, `tests.test_full_measurements_contract` and `tests.test_skill_behaviour` pass. While step 7 is uncommitted, `report-author` refuses with `REPORT_CONTRACT_IDENTITY`; list `tests.test_implementation_authorship` and the chain modules as pending for `final-integration`, never as passed.

#### Edge cases

- A malformed declaration at the base is refused by name and never falls back to `heavy` with a typed command.
- A non-final close of a wave the plan marks `cross-module` uses the declared command too.

#### Test scenarios

- **Unit:** `target_gate_arguments` carries `--declared-at` with the round's base and no class.
- **Integration:** A fixture close with a declared `light` command and an opt-in finishes, and its `target-gate` record names the declared argv.

#### Dependencies

- Blocked by: IMPL-7, IMPL-8
- Blocks: nothing

## Merge of 16.13.8

**Conclusion.** A merge commit of `main` may enter this branch at any wave boundary of one attempt, and before wave 1. No second delivery round is needed. It does not enter between a wave's `prepare` and its close: the wave's integration capture would then mix the merge with the wave's own work. The final close must then name every path the merge changed. This package therefore keeps one attempt with three waves, and the merge is the entry condition of wave 3.

**Evidence.** `tools/wave_driver.py` `operator_act_commits` refuses a merge commit between collections, but it runs only when the close is given `--collection`. Without that option `tools/round_evidence.py` `_gap_commits_admitted` reads the gap. It admits a commit when the closing wave declares each changed path as an integration path, with a reason that names the commit. The planner ran this on the delivery-flow fixture in a scratch clone of `015a7327`, from `prepare` to `terminal`:

| Shape | Result |
|---|---|
| merge between waves 1 and 2, final close with `--collection` | refused: `WAVE_DRIVER_OPERATOR_ACT: merge commit … appears between collections` |
| the same, without `--collection` and without pairs | refused: the paths no admission covers |
| the same, without `--collection`, each path paired with a reason that names the merge | close, verification, outcome and `terminal` pass, `cycle_complete` true |
| three waves, merge after wave 1 or after wave 2, with a conflict in a wave-1 file and a change in a wave-3 file | the same pass |
| merge before wave 1, no pairs | the same pass |

The probe is kept in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/source-repair-program-20261222/p1/merge-probe/`; copy its two modules into `tests/` of a scratch clone and run them with `python3 -m unittest`. A trial merge of the present 16.13.8 writer commit into `015a7327` had no conflict, and `--commit-index` kept both parents.

**The step.** The coordinator does it once, as soon as a wave boundary is reached after the tag exists, and at the latest before wave 3 is prepared. If the tag exists before wave 1 is prepared, merge first; steps 6 and 7 then fall away.

1. `git ls-remote --tags origin refs/tags/v16.13.8` prints the tag. After `git fetch origin main --tags`, `git merge-base --is-ancestor v16.13.8 origin/main` exits 0.
2. The last close has ended, its stage row is committed, the tree is clean and no writer is out.
3. `git merge --no-ff --no-commit v16.13.8`, then commit with `tools/plumbrule-env python3 tools/lifecycle_gate_dispatch.py --root . --commit-index --message-file <file>`. Call the result `M`; `git rev-list --parents -n 1 M` prints three commits.
4. **Conflicts.** None is expected. `tests/test_lifecycle_path_census.py` and `CLAUDE.md` change on both sides, in different places: keep both. Where the two sides decide the same behaviour, stop and give the question to a judgment owner; never drop a side.
5. **Checks on `M`:** `finding_guard.py check --root . --base HEAD^1` passes; `git diff --quiet v16.13.8 HEAD --` over the five files listed in `### Shared controls` exits 0; `tools/context_budget_rerecord.py check --root .` reports 0 files changed; `tools/skill_payload_budget.py` exits 0. Waves 1 and 2 move no recorded byte figure and 16.13.8 is byte-neutral, so nothing is re-recorded here and no figure is edited by hand. If the context check reports a change, leave it to the `context` step of the final close.
6. Prepare the next wave at the new HEAD. Before the final close, run the kept probe once in a scratch clone of `M`, because the close then runs 16.13.8 code.
7. **Final close of wave 3:** do not pass `--collection`; the close finds the earlier waves' collections itself, one run per wave under one records root. Pass one pair for every path of `git diff --name-only --no-renames M^1 M`: `--integration-path P --integration-repair "P=merge of v16.13.8 in <full M>"`. A path that an integration repair of this round also touches gets one reason that names both commits. `launch-verify` and `launch-outcome` still take every wave's `collect.json`, as usual.
8. A later merge of `main`, for a hotfix or another package, follows the same steps. A path that two merges change names both in its reason.

**Open set.** Refs that only this merge brings appear in `entered(n)`. They belong to the 16.13.8 session, which `G-466` keeps apart, so they are legacy integrity here: recorded, never carded, and no scope change.

**Alternatives, not taken.** Two delivery rounds would also be lawful. They cost one more implementation report with its signer, one more protected verification and one more final full gate. Waiting for 16.13.8 before wave 1 costs nothing extra, but every card waits for another session.

## Coordinator steps after integration

The coordinator runs these after the final close has integrated wave 3 and before the implementation report is signed. No writer runs them. The report records the commands and results, and the verifier reads them.

1. **Release rehearsal (OP-02).** In a scratch directory make a bare origin and two clones, with a stand-in gate, a stand-in `gh` and an isolated `PLUMBRULE_HOST_GATE_LOCK`. Follow §9 of `references/guardian-mode.md` as written. It passes only when all of these hold: both clones start with the same next number; one publishes it; a push from the other's old base is refused as non-fast-forward; the other then releases the next number; the origin holds two releases in one line of history; and a releaser killed with `kill -9` while it holds the pool delays nobody.
2. **Consumer replay (OP-08, OP-12, and the program's third common rule).** For each consumer repository, make a shared clone at its committed HEAD in the scratch root. Run the same readings with a clone of the merged `v16.13.8` and with this branch: `finding_guard.py check`, `open` and `closed`, the class declarations and the proxy defects of every committed report, and `round_close.py resume` for each package that has a live ledger and a committed verification. No consumer command runs and no consumer file is written. It passes when every verdict is equal, or each difference is explained by the card that causes it. A committed report with a changed verdict is a failure of OP-08 or OP-12.
3. **Own pane (source A-03).** Read `tmux display -p '#{pane_current_command}'` in the coordinator's own pane once and record the value.

## Release steps, outside every card

They follow the cycle and spend no round. The delivery brief owns them; this list only names what this package adds.

- `DELIVERY-STATUS.md` states what was deleted and the net AST statement count. The base is 47,347 statements over `tools/*.py` and `references/*.py` at `015a7327`, counted as `ast.stmt` nodes; count the merged `v16.13.8` the same way.
- **A live 16.13.7 guardian** keeps its marker, stamp and binding, and its waiting `receive` claims new requests. Its prompt still holds the old role, so it must be told, or restarted, before the release replaces the installed bridge. `DELIVERY-STATUS.md` says so and names three facts for it: it no longer delivers or releases, `gh-login` and `gh-owner` are gone, and `interim` exists.
- Repeat the consumer replay only if `tools/` or `references/*.py` changed after step 2 above.
- Merge `main` again if it moved. The version is the next free patch number.

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One reader of the repository's gate declaration: command, class and limit, at a named commit | IMPL-7 | `tools/round_evidence.py` | IMPL-7, IMPL-8, IMPL-9, IMPL-13 |

## Execution plan

**Internal redispatch limit:** 1

Use the runtime and workspace rules in `references/runtime-execution.md`. Writers and the verifier launch only through `tools/wave_driver.py` and the Workflow tool, with explicit per-agent model and effort. All three waves belong to this guide's initial `/start-impl` attempt, and its fresh verification completes one delivery round. A dirty exact repair starts the next round. Each agent owns its listed files, works its cards in the order given, and carries one tier. No card's Scope names a lifecycle document, so no `corpus-sweep` reader owes a line. Integration in every wave checks the writers' path ownership and re-runs that wave's readings.

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — IMPL-1 to IMPL-4 change one bridge file and its section of the contract, so Agent 1 runs them in sequence
- Relation forced by: dependency — IMPL-8 and IMPL-9 use IMPL-7's reader, so Agent 3 runs them in sequence
- **Agent 1 — Workstream A: guardian bridge** — IMPL-1, IMPL-2, IMPL-3, IMPL-4 — files: `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`, `tests/test_guardian_register.py`, `tests/test_toolkit_repair_contract.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: report readers** — IMPL-5, IMPL-6 — files: `tools/report_preflight.py`, `references/finding-class.md`, `tests/test_falsifiable_card_contract.py` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: repository gate declaration** — IMPL-7, IMPL-8, IMPL-9 — files: `tools/round_evidence.py`, `tools/lifecycle_gate_dispatch.py`, `references/full-measurements.md`, `CLAUDE.md`, `tests/test_round_evidence.py`, `tests/test_lifecycle_gate_dispatch.py`, `tests/test_foreign_repo_gate.py`, `tests/test_lifecycle_path_census.py`, `tests/refusal_routes_round_evidence.py`, `tools/host_gate_lock.py`, `tests/test_host_gate_lock.py`, `references/inline-repair.md` — complexity: M — reasoning: standard

### Guide execution wave 2 (after wave 1)

- Relation forced by: file ownership — Agent 4 rewrites `references/guardian-mode.md`, `tools/guardian_host.py` and `references/inline-repair.md`, which wave 1 changes
- Relation forced by: records a measurement over another card's bytes — IMPL-12's reading counts the bytes of three files, so one agent owns all three and works that card last
- **Agent 4 — Workstream D: roles, release and repair rules** — IMPL-10, IMPL-11, IMPL-12 — files: `references/guardian-mode.md`, `toolkit-repair/SKILL.md`, `references/inline-repair.md`, `tests/test_toolkit_repair_contract.py`, `tools/guardian_host.py`, `tests/test_guardian_host.py`, `tests/test_guardian_register.py` — complexity: M — reasoning: standard

### Guide execution wave 3 (after wave 2 and after the merge of 16.13.8)

- Relation forced by: dependency — IMPL-13 uses IMPL-7's reader and IMPL-8's limit
- Relation forced by: dependency — `tools/wave_driver.py` and `references/runtime-execution.md` belong to 16.13.8 until `## Merge of 16.13.8` is done
- **Agent 5 — Workstream E: close-round** — IMPL-13 — files: `tools/wave_driver.py`, `references/runtime-execution.md`, `references/full-measurements.md`, `CLAUDE.md`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/refusal_routes_wave_driver.py`, `tests/test_runtime_execution_contract.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 9 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 2 | 1 | 3 | M | standard | default | wave 1 | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |
| 3 | 1 | 1 | S | standard | default | wave 2; `v16.13.8` merged | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/p1-unblock-and-repair-rules` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

`references/gate-depth.md` supplies the lane admission, and project commands need the ordinary per-invocation opt-in. The final integration re-runs all twelve readings on the joined tree and requires their targets. It runs `tools/skill_payload_budget.py` and the full published local block in `CLAUDE.md` once and requires every stage green and no weakened assertion. The test count may not fall below the recorded 7,631 plus what 16.13.8 adds; a test that goes with a deleted behaviour is named in the report. Then come the `## Coordinator steps after integration`. After the implementation evidence is committed, bind fresh same-HEAD host gate evidence before protected independent verification, following `references/full-measurements.md`. The independent verifier reads the three rule files for leftovers, looks for each repaired defect outside the card's own files, breaks each invariant test once in a managed probe worktree, reads the two coordinator records, and owns the verdict. The closing outcome re-measures all twelve effects.

## Handoff

- Source: `docs/audits/operator-findings-20261222-2140-source-repair-p1.md`
- Scope: `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-01`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-02`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-03`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-04`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-05`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-06`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-07`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-08`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-09`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-10`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-11`, `docs/audits/operator-findings-20261222-2140-source-repair-p1.md#OP-12`
- State: `planned`
- Evidence: `uncommitted` at planning base `015a7327cf2bbfa5f686ce85844a3f7b75180c3e`. All twelve source readings reproduced their recorded values.
- Next: `/start-impl docs/impl-guides/source-repair-p1-impl-guide-20261222-2230.md`
