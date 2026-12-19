# Implementation guide — B-18 subtractive simplification and deduplication: Claude guardian admission, CLI path canonicalization, one canonical resumption reader and the multi-Source replan cause

**Toolkit version:** 16.12.96
**Source:** `docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md`
**Generated:** 2026-12-19 17:30:00 CET
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/b18-simplification-and-dedup-impl-guide-20261219-1730-goal.md`
**First guide:** `docs/impl-guides/b18-simplification-and-dedup-impl-guide-20261219-1730.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261219-1730.md`
**Acceptance sweep:** none

## Triage notes

All four source rows are `medium`, clear the `medium` floor, and are open and unplanned at `fff1f2d30415097c4cd67bb62ccf77aaed179153` (`finding_guard.py open` lists each as `unplanned … no guide`). That base adds only the source report to the source's measured commit `f1949643`. The whole source was read as data. Each `## Expected effects` `Read how` command was extracted byte-for-byte from the report and replayed from the repository root at `fff1f2d3`; each printed its recorded `Value at emission` and exited 0. The source's Gate decisions table records every operator decision as final. No card waits on a decision, and no row is proposed for rejection or `landed`.

| Finding | Disposition | Tier rationale |
|---|---|---|
| OP-01, medium | IMPL-1 deletes the Claude permission-mode allowlist from `_caller` and keeps the D8-A cross-runtime refusal. | Standard. The admission rule and the preserved refusal are fixed by the source. The §5 wording and the test layout at a trust boundary leave modest judgment. |
| OP-02, medium | IMPL-2 resolves `--records-root` and `--message-file` at the wave driver's CLI boundary. | Standard. The two resolutions are fixed by the source, but `.resolve()` also rewrites macOS temporary paths. Measured at planning, that reddens 27 tests in three modules whose fixtures the executor must align without loosening a comparison. |
| OP-03, medium | IMPL-3 moves the progress display onto one canonical `## RESUME-nn` reader in `tools/global_gate_resumption.py` and deletes the duplicate parser. | Standard. The helper's contract and the dropped dialect are fixed. `read()` must keep every refusal byte-identical while it shares the extraction. |
| OP-04, medium | IMPL-4 raises the exact multi-`Source` replan cause with an actionable `Next:` route. | Standard. Trigger, unchanged paths and route shape are fixed below; the executor writes the message and tests. |

Each Scope holds its finding's whole `Area` cell plus the test modules that assert a scoped file's bytes or import a helper the card changes. OP-01's `tests/test_guardian_register.py` (imports `runtime_record`) and `tests/test_install_contract.py` (compares the installed wrapper's bytes with `tools/guardian_host.py`) join IMPL-1's Scope without an expected edit. `tests/test_agy_routes.py` joins IMPL-2's Scope because the planning probe below reddened one of its tests. `tests/test_round_close_2.py` and `tests/test_wave_driver_2.py` are the `_2` shards of their base modules and travel with them. `tests/refusal_routes_round_close.py` joins IMPL-4's Scope only so a census classification could land there, which a tailed raise does not need.

Planner-derived requirements, each traced to the source's own text and kept narrow:

- IMPL-1: the source keeps `_child_command`'s cross-runtime refusal and the Codex checks. Once `_caller` stores any string mode, the D8-A branch at line 228 is the only Claude mode check left. The tests therefore pin that refusal for an empty mode, `default`, `auto` and an unknown string, not only for the empty mode the reading drives.
- IMPL-2: the source prescribes `.resolve()`, matching the resolved `args.root`, `args.out` and `args.target`. On macOS it also rewrites an already-absolute `/var/folders/…` path to `/private/var/folders/…`. A planning probe in a scratch clone of `fff1f2d3` applied exactly the source's two resolutions and reddened 27 tests that compare CLI-derived paths with unresolved temporary paths: 7 in `tests/test_wave_driver.py`, 19 in `tests/test_wave_driver_2.py` and 1 in `tests/test_agy_routes.py`. The same probe with `.absolute()` reddened none of them. The card keeps the operator's `.resolve()` and aligns those fixtures. Seven further failures in `tests/test_delivery_flow_e2e.py`, `tests/test_with_run_chain_e2e.py` and `tests/test_wave_driver_2.py` (`DELEGATED_RUN_NOT_DURABLE`) recurred with the change reverted. They come from the probe clone living under `/private/tmp`, not from the card.
- IMPL-3: `read()` takes the visible section under exactly `## RESUME-nn` up to the next `## ` heading and reads `^**Label:** value` lines. The B-17 display instead ends a section at any level-one or level-two heading and also reads `- **Label:**`. Sharing `read()`'s extraction makes the display follow `read()` in both respects. That is the one rule the source asks for, so no second dialect survives.
- IMPL-4: the new refusal sits in `_replan_predecessor`, which three callers share. `_guide_segments` serves `resume`. `prospective_replan_errors` runs in the staged guide gate and returns a refusal as a list entry, so a two-`Source` replan guide is refused there before it is committed. `accepted_source_reports` has three callers (`tools/report_preflight.py`, `tools/context_packet.py`, `tools/round_close.py`), each already catching `RoundCloseError`. Measured at `fff1f2d3`: the only two committed non-First package guides whose header names more than one `Source` are `docs/impl-guides/eff-observables-and-gate-routing-impl-guide-20260825-1535.md` and `docs/impl-guides/round-29-flow-enforcement-impl-guide-20260910-0910.md`. `round_close.resume_machine` on each, with its own verification report and newest cycle ledger, already refuses with `resume: Round bound must be a positive integer`, so no currently resumable chain loses a path. The same planning probe replaced that branch with a raise and ran the 80 modules that reach `resume`, replan admission or `round_close`. No round_close, replan-admission, source-reports, resume-closure, effect-branch, terminal or refusal-census test failed, so no existing test relies on the silent `None`.
- IMPL-4: `tests/refusal_routes_round_close.py` declares `COMPLETE = True`, so every raise in `tools/round_close.py` must end with a `next_step(...)` tail (`tests.test_refusal_route_census`). The census counts the "none" form as a tail, but the source forbids it here. The new raise names a command, needs no route-table entry, and leaves `BASE_UNSWEPT` as is unless the census itself demands a change.

### Lineage and attempts

- OP-01 (Claude permission-mode admission in `_caller`): B-14 `OP-02` (`523f4519`, 16.12.90) wrote the five-mode allowlist and converged, verified and closed. 16.12.91's direct commit `7689a3c2` retained the mode across `tool_result` rows. `docs/audits/pragmatic-review-report-v173.md#CR-02` (16.12.96) admitted `auto` and closed `landed` (G-459, G-460). Neither of the last two was carded, so neither counts as an attempt. Zero attempted cycles. Each cycle changed `tools/guardian_host.py` and its tests, so there is no paperwork run. Three edits to one list in five days is the churn OP-01 removes by deletion.
- OP-02 (relative CLI paths): `_records_root`'s unresolved branch (`901d7420`, 2026-11-01) and `message_file=args.message_file` (`f0614804`, 2026-09-07) were never carded. Zero attempted cycles.
- OP-03 (pre-verify act display): B-17 `OP-03` was carded as IMPL-3, verified and closed by `docs/impl-guides/b17-guardian-wait-chain-shape-and-progress-impl-guide-20261219-0828-verify-report-20261219-1015.md`, a converged cycle. This finding is the subject's later growth and counts zero attempts. B-17 changed `tools/round_close.py`, so there is no paperwork run.
- OP-04 (multi-`Source` replan): the silent `None` came with committed target-IV replan resume (`0f42a4fe`, 2026-09-24) and was never carded. Zero attempted cycles.
- No ratification is pending and neither Step 1 gate fires.
- Context budget, measured: `references/guardian-mode.md` sits on the delivery family's mandatory path (reached by `review-cycle`; the `CLAUDE.md` one-liner reads 53,841 B of headroom). No other scoped file reaches a family. The planning probe shortened that file's Claude bullet by 39 B, and `tests.test_skill_behaviour` and `tests.test_toolkit_repair_contract` passed. No recorded context figure moves for that edit. If one moves at integration anyway, `context_budget_rerecord.py apply --advance-provenance` is the integration writer's step (`impl-guide/SKILL.md` Step 4).
- Whole-tree baseline, measured for this guide: `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `fff1f2d30415097c4cd67bb62ccf77aaed179153` ran 7,501 tests across 196 modules, exit 0, with an empty `Failing records:` set and a clean lane (`LANE modules=11 differential=0`). It ran on a clean worktree. An earlier run at the same commit counted the same 7,501 tests but reddened 13 modules, because this guide's two untracked files appeared mid-run (12 checkout-status `tearDownClass` errors and `test_the_live_prospective_guide_sweep_is_clean`). The figure sizes the run only; report the new count, command, commit, exit status and failing records separately.

### Boundaries for every card

Work only in `/Users/botmateusz/workspaces/claude/claude-skills-b18` on `claude/b18-simplification-and-dedup-20261219`. Claude writers and the verifier launch only through `tools/wave_driver.py prepare` and the Workflow tool. Run every toolkit tool and gate with `$HOME/.claude/skills-runtime/bin:/opt/homebrew/bin:/Library/Developer/CommandLineTools/usr/bin` first on `PATH` and `VIRTUAL_ENV` and `PYTHONPATH` unset (`tools/plumbrule-env` does the same). No merge to `main`, release, tag, push, `./install.sh`, `version.txt` or `CHANGELOG.md` change, and no change to a live guardian session, inbox or consumer repository. Closed B-17 lifecycle reports stay immutable.

This package subtracts. Add no allowlist, flag, fallback dialect, sidecar, registry or state store. `tools/round_close.py` (10,907 lines at `fff1f2d3`) and `tools/guardian_host.py` (718 lines) each end with fewer lines than at base, and `git diff --numstat fff1f2d3 -- tools/` adds no more lines than it deletes. At integration, orchestration code stays at or below 4,420,000 B (`python3 tools/skill_payload_budget.py`; 4,388,095 B at base) and every `SKILL.md` at or below 48,000 B (largest `review-cycle/SKILL.md` 47,490 B); no card edits a `SKILL.md`. No test, assertion or coverage floor is weakened. A test whose expectation the operator's decision flips is rewritten to pin the new behaviour beside a negative neighbour, never deleted: IMPL-1's admission of an unknown Claude mode and IMPL-3's ignored bulleted dialect. Refusal tests assert the exit status, the written bytes and the route `refusal_route.untail` reads, never English prose.

## Cards

### IMPL-1: Admit a Claude guardian caller on its session identity and keep the D8-A refusal

**Source:** `docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-01`
**Severity/Priority:** medium
**Workstream:** B — guardian Claude admission
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,501 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `fff1f2d30415097c4cd67bb62ccf77aaed179153`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

`tools/guardian_host.py::_caller` (lines 119–189) reads the newest top-level Claude `user` row's `sessionId`, cwd and, when the key is present, `permissionMode`. It keeps that mode across later rows that omit the key. It then refuses `unrecognized Claude coordinates` unless `sessionId` equals the session UUID **and** the mode is one of six literals: `default`, `acceptEdits`, `plan`, `dontAsk`, `bypassPermissions`, `auto`. A transcript with no `permissionMode` leaves the mode `None` and is refused. For a Claude caller, `caller.mode` matters in one place: `_child_command`'s cross-runtime branch (line 228), where anything but `bypassPermissions` refuses `no proven permission mapping`. `require_management` and the bind check compare it only with Codex's `danger-full-access`. A same-runtime Claude launch takes `--permission-mode` from `_claude_launch_mode()` and never copies the caller's mode. `references/guardian-mode.md` §5's Claude bullet says the newest user row "supplies `sessionId`, cwd and `permissionMode`" and lists the six admitted modes. `tests/test_guardian_host.py::runtime_record` always writes `permissionMode` (default `default`). `test_spawn_uses_own_observation_and_only_a_proven_narrower_mapping` pins `("claude", "unknown", "claude", False)`. In the planning probe, the minimal `_caller` change reddened only that subtest among the guardian, register, install and toolkit-repair modules.

#### Reading at guide time

`docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-01` — Read how: `python3 -c "import ast,json,os,pathlib as P,sys,tempfile;from unittest import mock;sys.path.insert(0,'.');from tools import guardian_host as G;d=P.Path(tempfile.mkdtemp()).resolve();sid='11111111-2222-3333-4444-555555555555';p=d/'cfg'/'projects'/'p';p.mkdir(parents=True);(p/f'{sid}.jsonl').write_text('\n'.join(json.dumps(r) for r in [{'type':'user','isSidechain':False,'cwd':str(d),'sessionId':sid,'message':{'role':'user','content':'hi'}},{'type':'assistant','isSidechain':False,'message':{'model':'claude-opus-5-5'},'effort':'high'}])+'\n');old=os.getcwd();os.chdir(d);admitted=False;err='';cross_refused=False;exec('''try:\n with mock.patch.dict(os.environ,{'CLAUDE_CODE_SESSION_ID':sid,'CLAUDE_CONFIG_DIR':str(d/'cfg'),'CODEX_THREAD_ID':''},clear=False):\n  try:\n   c=G._caller();admitted=(c.runtime=='claude' and c.address==sid and c.mode=='')\n  except G.GuardianHostRefusal as e:\n   err=str(e)\n cfg=d/'xdg'/'plumbrule';cfg.mkdir(parents=True);(cfg/'config.json').write_text(json.dumps({'guardian':{'runtime':'codex'}}))\n with mock.patch.dict(os.environ,{'XDG_CONFIG_HOME':str(d/'xdg')},clear=False):\n  try:\n   G._child_command(str(P.Path(old)),G.Caller('claude',sid,'','','claude-opus-5-5','high'))\n  except G.GuardianHostRefusal as e:\n   cross_refused=(str(e)=='no proven permission mapping')\nfinally:\n os.chdir(old)\n''');tree=ast.parse(P.Path('tools/guardian_host.py').read_text());fn=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_caller'][0];consts={n.value for n in ast.walk(fn) if isinstance(n,ast.Constant) and isinstance(n.value,str)};print(admitted,cross_refused,sorted(consts&{'dontAsk','acceptEdits'}),repr(err))"` — from the toolkit root

Value at emission: `False True ['acceptEdits', 'dontAsk'] 'unrecognized Claude coordinates'` at `f1949643`; target: `True True [] ''`

Planning replay at `fff1f2d3` printed `False True ['acceptEdits', 'dontAsk'] 'unrecognized Claude coordinates'` and exited 0. The second value is the preserved D8-A refusal of a Claude → Codex launch whose mode is empty, which this card keeps `True`. The first, third and fourth values are what the card moves.

#### What to do

1. In `_caller`, delete the six-mode tuple (operator decision). The Claude branch refuses `unrecognized Claude coordinates` only when `context.get("sessionId") != address`, and keeps the cwd check and the model and effort reads unchanged. It stores `mode = permission_mode if isinstance(permission_mode, str) else ""`. Keep the loop that retains the latest observed `permissionMode` across trailing `tool_result` user rows. Leave the Codex branch (identities, sandbox, approval) byte-identical.
2. Leave `_child_command`, `require_management`, `_claude_launch_mode` and `CLAUDE_LAUNCH_MODES` unchanged. A Claude → Codex launch still needs an observed `bypassPermissions`. An empty or any other mode refuses `no proven permission mapping` before any tmux call.
3. In `references/guardian-mode.md` §5's Claude bullet, say concisely that a Claude caller is admitted on `sessionId` and cwd. Its `permissionMode`, when present, is observed only for D8-A's cross-runtime mapping and is never copied. Drop the list of six modes, and keep the file no longer than at base. Leave D8-A, the Codex bullet and the Safety boundary unchanged.
4. In `tests/test_guardian_host.py`, let `runtime_record` omit `permissionMode` for a Claude caller on request. Keep its signature and default output for every existing caller, because `tests/test_guardian_register.py` imports it. Pin the cases listed in the Definition of Done, and rewrite the `("claude", "unknown", "claude", False)` row to the new expectation with a cross-runtime neighbour.

Reuse: `runtime_record`, `SharedGuardianTests.invoke` and `attach`, `observe_caller`, `_refuse` and the existing spawn-matrix test. `grep -n "permissionMode\|acceptEdits\|dontAsk" tools/*.py` hits only `tools/guardian_host.py` and `tools/terminal_owner.py:1505`, a launch argument outside this card.

#### Scope

- Files: `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`, `tests/test_guardian_register.py`, `tests/test_toolkit_repair_contract.py`, `tests/test_install_contract.py`
- New files: none
- Dependencies: none added

`tests/test_toolkit_repair_contract.py` asserts `references/guardian-mode.md` bytes (`GUARDIAN_PATH`). `tests/test_guardian_register.py` imports `runtime_record` and, with `tests/test_install_contract.py`, compares installed wrapper bytes with `tools/guardian_host.py`. They are in scope so those readers stay green. Edit them only if a pinned clause or the helper's signature must move, which the planned change does not require.

#### Definition of Done

- [ ] reading: `python3 -c "import ast,json,os,pathlib as P,sys,tempfile;from unittest import mock;sys.path.insert(0,'.');from tools import guardian_host as G;d=P.Path(tempfile.mkdtemp()).resolve();sid='11111111-2222-3333-4444-555555555555';p=d/'cfg'/'projects'/'p';p.mkdir(parents=True);(p/f'{sid}.jsonl').write_text('\n'.join(json.dumps(r) for r in [{'type':'user','isSidechain':False,'cwd':str(d),'sessionId':sid,'message':{'role':'user','content':'hi'}},{'type':'assistant','isSidechain':False,'message':{'model':'claude-opus-5-5'},'effort':'high'}])+'\n');old=os.getcwd();os.chdir(d);admitted=False;err='';cross_refused=False;exec('''try:\n with mock.patch.dict(os.environ,{'CLAUDE_CODE_SESSION_ID':sid,'CLAUDE_CONFIG_DIR':str(d/'cfg'),'CODEX_THREAD_ID':''},clear=False):\n  try:\n   c=G._caller();admitted=(c.runtime=='claude' and c.address==sid and c.mode=='')\n  except G.GuardianHostRefusal as e:\n   err=str(e)\n cfg=d/'xdg'/'plumbrule';cfg.mkdir(parents=True);(cfg/'config.json').write_text(json.dumps({'guardian':{'runtime':'codex'}}))\n with mock.patch.dict(os.environ,{'XDG_CONFIG_HOME':str(d/'xdg')},clear=False):\n  try:\n   G._child_command(str(P.Path(old)),G.Caller('claude',sid,'','','claude-opus-5-5','high'))\n  except G.GuardianHostRefusal as e:\n   cross_refused=(str(e)=='no proven permission mapping')\nfinally:\n os.chdir(old)\n''');tree=ast.parse(P.Path('tools/guardian_host.py').read_text());fn=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_caller'][0];consts={n.value for n in ast.walk(fn) if isinstance(n,ast.Constant) and isinstance(n.value,str)};print(admitted,cross_refused,sorted(consts&{'dontAsk','acceptEdits'}),repr(err))"` prints `True True [] ''`.
- [ ] judgment: `_caller` holds no Claude permission-mode literal. A Claude transcript is admitted with mode `""` when it has no `permissionMode`, `auto` for `auto`, the string itself for an unknown string, and `""` for a non-string value (`null`, a list). A mismatched `sessionId` still refuses `unrecognized Claude coordinates`, a cwd mismatch still refuses with today's message, and every Codex refusal in `tests.test_guardian_host` is unchanged.
- [ ] judgment: A Claude → Codex `start` refuses with no `new-session` call for caller modes `""`, `default`, `auto` and an unknown string. It spawns Codex `read-only` with `never` only for `bypassPermissions`. A same-runtime Claude `start` launches `--permission-mode` from `guardian.permission_mode` (default `auto`) for every admitted caller mode, never the caller's own.
- [ ] judgment: `tools/guardian_host.py` ends with fewer lines than its 718 at `fff1f2d3` (`wc -l`). `references/guardian-mode.md` ends with no more bytes than at base, and its §5 names `sessionId` and cwd as Claude admission and `permissionMode` as D8-A evidence only.
- [ ] judgment: Pass `tests.test_guardian_host`, `tests.test_guardian_register`, `tests.test_toolkit_repair_contract`, `tests.test_install_contract` and `tests.test_skill_behaviour`. Pass the live corpus checks that read the scoped files: `tests.test_lightweight_contract` (tracked path ceiling), `tests.test_gate_reader_scope_contract` and `tests.test_review_cycle_change_brief_contract` (active instruction Markdown), and `tests.test_lifecycle_gate_dispatch`'s recipe sweep over `references/*.md`. Pass the complete local block at integration.

#### Edge cases

- A transcript whose latest `permissionMode` row is followed by `tool_result` user rows without the key keeps that mode; `test_claude_caller_retains_permission_mode_across_tool_result_user_rows` passes unchanged.
- A caller admitted with an empty mode can run `send`, `read` and `receive` against an attached guardian, because none of them reads `caller.mode`.
- A Claude caller with an unknown mode never launches a guardian with that mode: the spawned argv carries the configured mode, and a cross-runtime launch refuses.

#### Test scenarios

- **Unit:** A Claude transcript without `permissionMode` makes `observe_caller()` return runtime `claude`, the session UUID and mode `""`. The same transcript with `sessionId` changed raises `GuardianHostRefusal("unrecognized Claude coordinates")`.
- **Integration:** Drive `start` through the wrapper with `guardian.runtime` unset, `claude` and `codex` for caller modes absent, `default`, `auto`, an unknown string and `bypassPermissions`. Assert the tmux argv, or that no `new-session` call happened.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-2: Resolve `--records-root` and `--message-file` at the wave driver's CLI boundary

**Source:** `docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-02`
**Severity/Priority:** medium
**Workstream:** C — wave driver path canonicalization
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,501 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `fff1f2d30415097c4cd67bb62ccf77aaed179153`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

`tools/wave_driver.py::_records_root` (lines 11977–11992) returns `Path(args.records_root)` unresolved when `--records-root` is given. `main()` passes `args.message_file` unresolved into `CloseInputs` (line 12569). By contrast `args.root`, `args.out`, `args.target` and `evidence_retention.provision_kind`'s default branch are all resolved. `main()` assigns `args.records_root = _records_root(args)` for every subcommand that declares the option (`prepare`, `close`, `close-round`, `launch-outcome`, `retain`), so `_records_root` is the one records-root boundary. `--message-file` is declared once, in `_add_close_options` (`close` and `close-round`). `close-round` hands `str(inputs.message_file)` to `lifecycle_gate_dispatch.py` runs whose working directory is not the caller's, where a relative path does not resolve. The result is `COMMIT_MESSAGE_MISSING`, six times in `booklib-cycle-4` (source E-03). On macOS, `.resolve()` also turns an absolute `/var/folders/…` input into `/private/var/folders/…`. Measured in the planning probe (triage notes), applying the source's two resolutions reddens 7 tests in `tests/test_wave_driver.py`, 19 in `tests/test_wave_driver_2.py` and 1 in `tests/test_agy_routes.py`. Each compares a CLI-derived path with an unresolved temporary path.

#### Reading at guide time

`docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-02` — Read how: `python3 -c "import io,pathlib as P,sys;from argparse import Namespace;from contextlib import redirect_stdout;from unittest import mock;sys.path.insert(0,'.');from tools import wave_driver as W;r1=W._records_root(Namespace(records_root=P.Path('rel/records'),root=P.Path('.'),command='close-round')).is_absolute();cap={};exec('''def fk(**kw):\n cap.update(kw)\n return {'status':'ok'}\nwith mock.patch.object(W,'close_round',side_effect=fk),redirect_stdout(io.StringIO()):\n W.main(['close-round','1','r1','--root','.','--records-root','rel/records','--message-file','rel/msg.txt'])\n''');print(r1,cap['records_root'].is_absolute(),cap['inputs'].message_file.is_absolute())"` — from the toolkit root

Value at emission: `False False False` at `f1949643`; target: `True True True`

Planning replay at `fff1f2d3` printed `False False False` and exited 0. The reading drives `tools/wave_driver.py`'s `_records_root` and `main()`, with `close_round` patched.

#### What to do

1. Make `_records_root` return an explicit `--records-root` resolved against the caller's working directory (`.resolve()`). Leave the default `provision_kind` branch and its refusal unchanged.
2. In `main()`, resolve `args.message_file` when it is given before building `CloseInputs`; an omitted option stays `None`.
3. Align the 27 reddened tests to resolved paths, for example by resolving the fixture's own temporary root where it is created. Never loosen a comparison, skip a case, or compare only a suffix.
4. Add focused regression tests in `tests/test_wave_driver.py` for the cases the Definition of Done lists, run through `main()` and `_records_root` with `close_round` and `close` patched, from a temporary working directory.

Reuse: `_parser`, `_records_root`, `CloseInputs` and the module's `subject`/patch idiom (`WorkRootTests` already calls `_records_root` on parsed arguments). Change no other option, default or resolution in `wave_driver.py`.

#### Scope

- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_agy_routes.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import io,pathlib as P,sys;from argparse import Namespace;from contextlib import redirect_stdout;from unittest import mock;sys.path.insert(0,'.');from tools import wave_driver as W;r1=W._records_root(Namespace(records_root=P.Path('rel/records'),root=P.Path('.'),command='close-round')).is_absolute();cap={};exec('''def fk(**kw):\n cap.update(kw)\n return {'status':'ok'}\nwith mock.patch.object(W,'close_round',side_effect=fk),redirect_stdout(io.StringIO()):\n W.main(['close-round','1','r1','--root','.','--records-root','rel/records','--message-file','rel/msg.txt'])\n''');print(r1,cap['records_root'].is_absolute(),cap['inputs'].message_file.is_absolute())"` prints `True True True`.
- [ ] judgment: From a temporary working directory, `close-round` and `close` both receive `records_root` and `inputs.message_file` equal to `(Path.cwd() / <relative>).resolve()` for relative `--records-root` and `--message-file`. An absolute input arrives as its own `.resolve()`, which is itself when no symlink lies on the path. An omitted `--message-file` stays `None`. `_records_root` returns an absolute path for a relative explicit value parsed under `prepare`, `retain` and `launch-outcome`, and the default work root when the option is omitted.
- [ ] judgment: `git diff fff1f2d3 -- tools/wave_driver.py` changes only `_records_root` and the `CloseInputs` construction in `main()`.
- [ ] judgment: Every test the resolution reddened compares the resolved path exactly; no test is deleted or skipped and none compares a suffix.
- [ ] judgment: Pass `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_agy_routes`, `tests.test_wave_driver_routes`, `tests.test_delivery_flow_e2e` and `tests.test_with_run_chain_e2e`, the live corpus check `tests.test_lightweight_contract` (tracked path ceiling), and the complete local block at integration.

#### Edge cases

- `--records-root .` resolves to the caller's working directory, never to `--root`.
- A relative `--message-file` naming a missing file is passed on as its absolute path; the refusal it meets downstream keeps today's code and route.
- A records root reached through a symlink resolves to its target, so `run.resolve().parent != records_root.resolve()` (line 7594) compares as before.

#### Test scenarios

- **Unit:** `_records_root` on a parsed `close-round 1 r1 --records-root rel/records` returns `Path.cwd().resolve() / "rel/records"`; an absolute value under a symlinked directory returns its resolved form.
- **Integration:** `main(["close", "1", "r1", "--root", ".", "--records-root", "rel", "--message-file", "m.txt"])` from a temporary working directory, with `close` patched, records absolute `records_root` and `inputs.message_file`. The same call without `--message-file` records `None`.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-3: Read pre-verify acts through one canonical `## RESUME-nn` helper and delete the duplicate parser

**Source:** `docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-03`
**Severity/Priority:** medium
**Workstream:** A — round_close deduplication and replan cause
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,501 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `fff1f2d30415097c4cd67bb62ccf77aaed179153`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

B-17's IMPL-3 added `_act_field` (lines 9638–9641) and `_pre_verify_stopped` (lines 9644–9706, 63 lines) to `tools/round_close.py`. The display parses the act itself through `report_preflight._visible` and accepts two section shapes. One is the canonical `## RESUME-nn` with `**Label:**` fields. The other is a bulleted `### RESUME-nn — title` with `- **Label:**` fields. `tools/global_gate_resumption.py::read` (lines 61–211) admits only the canonical shape. It takes the visible section under exactly `## RESUME-nn` up to the next `## ` heading, reads each field with `^\*\*Label:\*\* (.+)$`, and refuses a missing or duplicate heading or field. `_render_progress_body` calls `_pre_verify_stopped` at line 9821. `PreVerifyStoppedProgressTests` in `tests/test_round_close.py` (lines 6937–7275) seeds the bulleted form by default and pins it as supported.

#### Reading at guide time

`docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-03` — Read how: `python3 -c "import ast,pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tools import round_close as R;b,q=chr(124),chr(96);t=ast.parse(P.Path('tools/round_close.py').read_text());fns={n.name:n for n in t.body if isinstance(n,ast.FunctionDef)};no_dup=(fns.get('_act_field') is None and (fns['_pre_verify_stopped'].end_lineno-fns['_pre_verify_stopped'].lineno+1)<=20);d=P.Path(tempfile.mkdtemp());[S.run(['git',*a],cwd=d,check=True) for a in (['init','-q'],['config','user.email','t@e'],['config','user.name','t'])];(d/'docs/audits').mkdir(parents=True);(d/'docs/impl-guides').mkdir(parents=True);src='docs/audits/review.md';g='docs/impl-guides/x-impl-guide-20260101-0900.md';i1='docs/impl-guides/x-impl-guide-20260101-0900-impl-report-20260101-1000.md';i2='docs/impl-guides/x-impl-guide-20260101-0900-impl-report-20260101-1100.md';v2='docs/impl-guides/x-impl-guide-20260101-0900-verify-report-20260101-1200.md';act='docs/audits/operator-decisions-20260101-1030-x.md';(d/src).write_text(f'# S\n\n## Findings\n\n{b} ID {b} Severity {b} Area {b} Finding {b}\n{b}---{b}---{b}---{b}---{b}\n{b} OP-01 {b} low {b} x {b} y {b}\n\n## Handoff\n- Source: {q}operator{q}\n- Scope: {q}OP-01{q}\n- State: {q}reviewed{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-guide{q}\n');(d/g).write_text(f'# G\n\n### IMPL-01: First\n\n**Wave:** 1\n**Source:** {q}{src}#OP-01{q}\n\n## Handoff\n- Source: {q}{src}{q}\n- Scope: {q}{src}#OP-01{q}\n- State: {q}planned{q}\n- Evidence: {q}abc{q}\n- Next: {q}/start-impl {g}{q}\n');(d/i1).write_text(f'# I1\n\n**Delivery round:** 1 of 5\n**Source:** {q}{g}{q}, {q}none{q}\n\n## Card results\n{b} Card {b} Outcome {b} Evidence {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} implemented {b} abc {b}\n\n## Handoff\n- Source: {q}{g}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}implemented{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-verify {g} {i1}{q}\n');(d/act).write_text(f'# Decisions\n\n## RESUME-01\n\n**Kind:** global-gate-resumption-v1\n**Guide:** {q}{g}{q}\n**Latest implementation:** {q}{i1}{q}\n**Blocked verification:** none — pre-verify stop\n**Failed global checks:** {q}quality gates{q}\n');(d/i2).write_text(f'# I2\n\n**Delivery round:** 2 of 5\n**Source:** {q}{g}{q}, {q}none{q}\n**Global-gate resumption:** {q}{act}#RESUME-01{q}\n\n## Card results\n{b} Card {b} Outcome {b} Evidence {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} implemented {b} def {b}\n\n## Handoff\n- Source: {q}{g}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}implemented{q}\n- Evidence: {q}def{q}\n- Next: {q}/impl-verify {g} {i2}{q}\n');(d/v2).write_text(f'# V2\n\n**Delivery round:** 2 of 5\n**Source:** {q}{g}{q}, {q}{i2}{q}, {q}none{q}\n**Previous verification-chain head:** {q}none{q}\n**Global-gate resumption:** {q}{act}#RESUME-01{q}\n\n## Card verification\n{b} Card {b} Status {b} Notes {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} verified {b} ok {b}\n\n## Handoff\n- Source: {q}{g}{q}, {q}{i2}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}verified{q}\n- Evidence: {q}def{q}\n- Next: {q}done{q}\n');S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);o1=R.render_progress(d,g);r1={r['level']:r for r in o1['rows']};canon_ok=(r1['rounds']['position']=='1 done / 0 running / unavailable planned' and o1['eli5']=='**ELI5:** wave 1 of 1, 1 of 1 cards independently verified; 1 attempted; no round is running');(d/act).write_text(f'# Decisions\n\n### RESUME-01 — noncanonical\n\n- **Latest implementation:** {q}{i1}{q}\n- **Blocked verification:** none — pre-verify stop\n');S.run(['git','commit','-qam','noncanon'],cwd=d,check=True);o2=R.render_progress(d,g);r2={r['level']:r for r in o2['rows']};noncanon_ignored=(r2['rounds']['position']=='1 done / 1 running / unavailable planned');print(no_dup,canon_ok,noncanon_ignored)"` — from the toolkit root

Value at emission: `False True False` at `f1949643`; target: `True True True`

Planning replay at `fff1f2d3` printed `False True False` and exited 0. The middle value is today's canonical rendering, which the card keeps `True`.

#### What to do

1. In `tools/global_gate_resumption.py`, extract the act-section and field extraction that `read()` already performs into one small helper that `read()` calls. `read()`'s refusals, messages and returned record stay byte-identical. Add one display reader, for example `pre_verify_stopped_implementation(root, ref)`. It applies `read()`'s own reference shape (an `operator-decisions` audit path and `RESUME-nn`) and reads the act through `lifecycle_paths.read_artifact`. It returns the canonical path of the one backticked `**Latest implementation:**` only when the section's `**Blocked verification:**` is absent or `none — pre-verify stop`, plain or backticked. Any other shape, an unreadable act or a malformed reference returns `None` and never raises. It reads only those two fields and checks no other field, commit, digest or ledger, because it serves display only, never admission; the reading's canonical act carries no `Status`, `Scope`, commit or digest.
2. In `tools/round_close.py`, delete `_act_field` and reduce `_pre_verify_stopped` to at most 20 lines. For each later implementation report it reads the citation through `resumption.reference`; a `RoundCloseError` leaves the report as it was. It asks the display reader and marks the earlier chain reports that reader names. Its docstring drops the bulleted form. This card adds no other function to `round_close.py`.
3. Rewrite `PreVerifyStoppedProgressTests` around the canonical act. Seed a canonical `## RESUME-01` act by default, and keep its plain, backticked and absent `Blocked verification` cases supported. Move every bulleted `### RESUME-01 — title` variant (plain, backticked, no blocked field) into the unsupported cases asserted with `assert_running`, beside today's unsupported shapes restated over the canonical section. Keep the citation, malformed-line, verified-wins and stopped-once tests. In `tests/test_global_gate_resumption.py`, pin the display reader's canonical positive case and its negatives as listed in the Definition of Done.

Reuse: `report_preflight._visible`, `global_gate_resumption.reference`, `BLOCKED_LABEL`, `PRE_VERIFY`, `lifecycle_paths.read_artifact` and `physical_path`, and `canonical_ref` through the module's existing lazy `tools.round_close` import. `grep -rn "_act_field\|_pre_verify_stopped" tools tests` hits only `tools/round_close.py`.

#### Scope

- Files: `tools/global_gate_resumption.py`, `tools/round_close.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_global_gate_resumption.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import ast,pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tools import round_close as R;b,q=chr(124),chr(96);t=ast.parse(P.Path('tools/round_close.py').read_text());fns={n.name:n for n in t.body if isinstance(n,ast.FunctionDef)};no_dup=(fns.get('_act_field') is None and (fns['_pre_verify_stopped'].end_lineno-fns['_pre_verify_stopped'].lineno+1)<=20);d=P.Path(tempfile.mkdtemp());[S.run(['git',*a],cwd=d,check=True) for a in (['init','-q'],['config','user.email','t@e'],['config','user.name','t'])];(d/'docs/audits').mkdir(parents=True);(d/'docs/impl-guides').mkdir(parents=True);src='docs/audits/review.md';g='docs/impl-guides/x-impl-guide-20260101-0900.md';i1='docs/impl-guides/x-impl-guide-20260101-0900-impl-report-20260101-1000.md';i2='docs/impl-guides/x-impl-guide-20260101-0900-impl-report-20260101-1100.md';v2='docs/impl-guides/x-impl-guide-20260101-0900-verify-report-20260101-1200.md';act='docs/audits/operator-decisions-20260101-1030-x.md';(d/src).write_text(f'# S\n\n## Findings\n\n{b} ID {b} Severity {b} Area {b} Finding {b}\n{b}---{b}---{b}---{b}---{b}\n{b} OP-01 {b} low {b} x {b} y {b}\n\n## Handoff\n- Source: {q}operator{q}\n- Scope: {q}OP-01{q}\n- State: {q}reviewed{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-guide{q}\n');(d/g).write_text(f'# G\n\n### IMPL-01: First\n\n**Wave:** 1\n**Source:** {q}{src}#OP-01{q}\n\n## Handoff\n- Source: {q}{src}{q}\n- Scope: {q}{src}#OP-01{q}\n- State: {q}planned{q}\n- Evidence: {q}abc{q}\n- Next: {q}/start-impl {g}{q}\n');(d/i1).write_text(f'# I1\n\n**Delivery round:** 1 of 5\n**Source:** {q}{g}{q}, {q}none{q}\n\n## Card results\n{b} Card {b} Outcome {b} Evidence {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} implemented {b} abc {b}\n\n## Handoff\n- Source: {q}{g}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}implemented{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-verify {g} {i1}{q}\n');(d/act).write_text(f'# Decisions\n\n## RESUME-01\n\n**Kind:** global-gate-resumption-v1\n**Guide:** {q}{g}{q}\n**Latest implementation:** {q}{i1}{q}\n**Blocked verification:** none — pre-verify stop\n**Failed global checks:** {q}quality gates{q}\n');(d/i2).write_text(f'# I2\n\n**Delivery round:** 2 of 5\n**Source:** {q}{g}{q}, {q}none{q}\n**Global-gate resumption:** {q}{act}#RESUME-01{q}\n\n## Card results\n{b} Card {b} Outcome {b} Evidence {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} implemented {b} def {b}\n\n## Handoff\n- Source: {q}{g}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}implemented{q}\n- Evidence: {q}def{q}\n- Next: {q}/impl-verify {g} {i2}{q}\n');(d/v2).write_text(f'# V2\n\n**Delivery round:** 2 of 5\n**Source:** {q}{g}{q}, {q}{i2}{q}, {q}none{q}\n**Previous verification-chain head:** {q}none{q}\n**Global-gate resumption:** {q}{act}#RESUME-01{q}\n\n## Card verification\n{b} Card {b} Status {b} Notes {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g}#IMPL-01{q} {b} verified {b} ok {b}\n\n## Handoff\n- Source: {q}{g}{q}, {q}{i2}{q}\n- Scope: {q}{g}#IMPL-01{q}\n- State: {q}verified{q}\n- Evidence: {q}def{q}\n- Next: {q}done{q}\n');S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);o1=R.render_progress(d,g);r1={r['level']:r for r in o1['rows']};canon_ok=(r1['rounds']['position']=='1 done / 0 running / unavailable planned' and o1['eli5']=='**ELI5:** wave 1 of 1, 1 of 1 cards independently verified; 1 attempted; no round is running');(d/act).write_text(f'# Decisions\n\n### RESUME-01 — noncanonical\n\n- **Latest implementation:** {q}{i1}{q}\n- **Blocked verification:** none — pre-verify stop\n');S.run(['git','commit','-qam','noncanon'],cwd=d,check=True);o2=R.render_progress(d,g);r2={r['level']:r for r in o2['rows']};noncanon_ignored=(r2['rounds']['position']=='1 done / 1 running / unavailable planned');print(no_dup,canon_ok,noncanon_ignored)"` prints `True True True`.
- [ ] judgment: Supported shapes, each pinned with a positive fixture and a negative neighbour: the visible section under exactly `## RESUME-nn` for the cited ID, holding one `**Latest implementation:** \`path\``, with `**Blocked verification:**` absent, `none — pre-verify stop`, or the same value backticked.
- [ ] judgment: Out-of-scope shapes leave the named report `running`. These are `### RESUME-nn — title` with bulleted fields (plain, backticked, or no blocked field), `## RESUME-nn — title`, `### RESUME-nn`, and level-one and level-four headings. So are a bulleted field in a canonical section, an unbackticked path, a duplicated field, a missing or second section for the cited ID, and a `Blocked verification` naming a report. Lines hidden by an HTML comment or strikethrough, an act cited only by a verification report or by the stopped report itself, and a malformed or unreadable citation leave it `running` too.
- [ ] judgment: `_act_field` no longer exists in `tools/round_close.py` and `_pre_verify_stopped` spans at most 20 lines. Their combined AST span of 67 lines at `fff1f2d3` (4 + 63) falls by at least 45, and this card adds no other function to `round_close.py`. `global_gate_resumption.read` keeps every refusal message and record field, and every existing `tests.test_global_gate_resumption` test passes unchanged.
- [ ] judgment: On the canonical completed fixture, `progress` reads `1 done / 0 running / unavailable planned` and ELI5 ends "no round is running". Before round 2's verification it reads `0 done / 1 running` and ELI5 ends "a verification is owed". `spent_rounds` and `next_attempt` equal the base values, and a chain without an act renders as at base.
- [ ] judgment: Pass `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_global_gate_resumption`, `tests.test_round_close_outcome_resume`, `tests.test_lifecycle_path_census` and `tests.test_continuous_mode_contract`, the live corpus check `tests.test_lightweight_contract` (tracked path ceiling), and the complete local block at integration.

#### Edge cases

- The display and `read()` see one section. An act whose `**Latest implementation:**` appears twice inside `## RESUME-01`, once under a `### Notes` subheading, makes `read()` refuse a duplicate field and leaves the display reporting `running`.
- A stopped report that a later verification names reads `done`, never `stopped`: verification wins.
- `resume`, `stage-row` and `read()`'s admission keep their behaviour; only `progress` reads the display helper.

#### Test scenarios

- **Unit:** The display reader on a committed canonical act returns the named report's canonical path. The same act rewritten as `### RESUME-01 — t` with bulleted fields returns `None`, and so does an act whose `Blocked verification` names a report.
- **Integration:** Render the source fixture with the canonical act and then with the bulleted act, and assert the rounds row, ELI5 and `Rounds detail:` lines exactly.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-4: Name the single-`Source` rule when a Goal-package replan guide lists several Sources

**Source:** `docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-04`
**Severity/Priority:** medium
**Workstream:** A — round_close deduplication and replan cause
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,501 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `fff1f2d30415097c4cd67bb62ccf77aaed179153`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

`tools/round_close.py::_replan_predecessor` (lines 6173–6227) returns `None` for the First guide. It also returns `None` when a non-First guide's header `**Source:**` lists anything other than one entry (line 6183). `_guide_segments` (lines 6373–6490) then treats the guide as a chain root with no predecessor. When the resumed verification belongs to the predecessor guide, it falls into its generic branch and raises `resume: verification must name the exact current guide, implementation and previous head; Next: none at 16.12.96 — report it (toolkit-repair)`. That cost 12 blind retries in `booklib-cycle-4` (source E-05). The function has two other callers. `prospective_replan_errors` is the staged guide gate's replay. `accepted_source_reports` has callers that catch `RoundCloseError`. `tests/refusal_routes_round_close.py` declares the file `COMPLETE`, so every raise must end with a `next_step(...)` tail (`tests/test_refusal_route_census.py`). Two tests pin the generic message's other raise site, in `_guide_links`: `tests/test_round_close_2.py` and the consumer-hit table in `tests/test_refusal_route_census.py`. Both stay as they are.

#### Reading at guide time

`docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-04` — Read how: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tools import round_close as R;b,q=chr(124),chr(96);d=P.Path(tempfile.mkdtemp());[S.run(['git',*a],cwd=d,check=True) for a in (['init','-q'],['config','user.email','t@e'],['config','user.name','t'])];(d/'docs/audits').mkdir(parents=True);(d/'docs/impl-guides').mkdir(parents=True);(d/'docs/cycle-state').mkdir(parents=True);src='docs/audits/review.md';goal='docs/impl-guides/g-goal.md';g1='docs/impl-guides/g.md';i1='docs/impl-guides/g-impl-report-20260101-1000.md';v1='docs/impl-guides/g-verify-report-20260101-1100.md';g2='docs/impl-guides/g-verify-report-20260101-1100-impl-guide-20260101-1200.md';led=d/'docs/cycle-state/x-ledger-20260101-0900.md';pkg=f'**Goal doc:** {q}{goal}{q}\n**First guide:** {q}{g1}{q}\n**Parent cycle:** {q}none — standalone goal{q}\n**Severity floor:** medium\n**Start profile:** default\n';(d/src).write_text(f'# S\n\n## Findings\n\n{b} ID {b} Severity {b} Area {b} Finding {b}\n{b}---{b}---{b}---{b}---{b}\n{b} OP-01 {b} medium {b} a {b} b {b}\n\n## Handoff\n- Source: {q}operator{q}\n- Scope: {q}OP-01{q}\n- State: {q}reviewed{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-guide{q}\n');(d/goal).write_text(f'# Goal\n\n{pkg}**Source reports:** {q}{src}{q}\n**Round bound:** 5\n');(d/g1).write_text(f'# G1\n\n{pkg}**Source:** {q}{src}{q}\n\n### IMPL-1: first\n\n**Wave:** 1\n**Source:** {q}{src}#OP-01{q}\n\n## Handoff\n- Source: {q}{src}{q}\n- Scope: {q}{src}#OP-01{q}\n- State: {q}planned{q}\n- Evidence: {q}abc{q}\n- Next: {q}/start-impl {g1}{q}\n');(d/i1).write_text(f'# I1\n\n{pkg}**Delivery round:** 1 of 5\n**Source:** {q}{g1}{q}, {q}none{q}\n**Source reports:** {q}{src}{q}\n\n## Card results\n{b} Card {b} Outcome {b} Evidence {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g1}#IMPL-1{q} {b} implemented {b} abc {b}\n\n## Handoff\n- Source: {q}{g1}{q}\n- Scope: {q}{g1}#IMPL-1{q}\n- State: {q}implemented{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-verify {g1} {i1}{q}\n');(d/v1).write_text(f'# V1\n\n{pkg}**Delivery round:** 1 of 5\n**Source:** {q}{g1}{q}, {q}{i1}{q}, {q}none{q}\n**Source reports:** {q}{src}{q}\n**Previous verification-chain head:** {q}none{q}\n\n## Card verification\n{b} Card {b} Status {b} Notes {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g1}#IMPL-1{q} {b} verified {b} ok {b}\n\n## Target IV findings\n{b} ID {b} Severity {b} Area {b} Finding {b}\n{b}---{b}---{b}---{b}---{b}\n{b} IV-01 {b} medium {b} a {b} needs fix {b}\n\n## Handoff\n- Source: {q}{g1}{q}, {q}{i1}{q}\n- Scope: {q}{g1}#IMPL-1{q}\n- State: {q}verified{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-guide {v1}{q}\n');(d/g2).write_text(f'# G2\n\n{pkg}**Source:** {q}{src}{q}, {q}{v1}{q}\n\n### IMPL-1: fix iv\n\n**Wave:** 1\n**Source:** {q}{v1}#IV-01{q}\n\n## Handoff\n- Source: {q}{v1}{q}\n- Scope: {q}{v1}#IV-01{q}\n- State: {q}planned{q}\n- Evidence: {q}abc{q}\n- Next: {q}/start-impl {g2}{q}\n');led.write_text(f'# L\n\n**Cycle plan:** {q}none — standalone goal{q}\n\n{R.LEDGER_TABLE}\n');S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);err='';exec('''try:\n R.resume_machine(root=d,guide=g2,verification=v1,ledger=led)\nexcept R.RoundCloseError as e:\n err=str(e)\n''');print(err)"` — from the toolkit root

Value at emission: `resume: verification must name the exact current guide, implementation and previous head; Next: none at 16.12.96 — report it (toolkit-repair)` at `f1949643`; target: a `RoundCloseError` naming the single-`Source` replan guide requirement with an actionable non-`none` `Next:` route

Planning replay at `fff1f2d3` printed `resume: verification must name the exact current guide, implementation and previous head; Next: none at 16.12.96 — report it (toolkit-repair)` and exited 0. The reading drives `tools/round_close.py`'s `resume_machine`, which reaches `_replan_predecessor` and then `_guide_segments`.

#### What to do

1. In `_replan_predecessor`, replace the `len(sources) != 1` → `None` branch for a non-First guide with a `RoundCloseError`. It names the guide, the number of Sources its header lists, and the rule: a replan guide in a Goal package names exactly one `Source`, its predecessor verification or closing outcome report. It ends with a `next_step` naming the re-plan command `review-cycle` step 5 uses, `/impl-guide <that one report> <the package's severity floor>`. Name the concrete report when exactly one listed Source is a verification or closing outcome report, as in the reading's fixture; otherwise keep the placeholder. Never `Next: none`.
2. Keep the First guide branch, the single-`Source` path and every other raise of `_replan_predecessor` and `_guide_segments` unchanged. The generic `verification must name the exact current guide…` refusal stays for its other inputs.
3. Add regressions in `tests/test_round_close.py` for the cases the Definition of Done lists, including the staged guide gate's reading of the same guide through `prospective_replan_errors`. Build the complete histories with `build_replan_history` (`tests/test_round_close.py`), whose replan guide names one `Source`; the source reading's fixture is too thin to resume to the end.
4. Run `tests.test_refusal_route_census`. The new raise is tailed with a command, so no route-table entry is owed; change `BASE_UNSWEPT` only if the census itself demands it.

Reuse: `next_step`, `source_entries`, `_package_field`, `CARD_VERIFICATION`, the `Mode: closing` reading already in `_replan_predecessor`, and `package["Severity floor"]`. `_target_iv_replan_route` is the precedent for a replan route built from a head and the package floor.

#### Scope

- Files: `tools/round_close.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import pathlib as P,subprocess as S,sys,tempfile;sys.path.insert(0,'.');from tools import round_close as R;b,q=chr(124),chr(96);d=P.Path(tempfile.mkdtemp());[S.run(['git',*a],cwd=d,check=True) for a in (['init','-q'],['config','user.email','t@e'],['config','user.name','t'])];(d/'docs/audits').mkdir(parents=True);(d/'docs/impl-guides').mkdir(parents=True);(d/'docs/cycle-state').mkdir(parents=True);src='docs/audits/review.md';goal='docs/impl-guides/g-goal.md';g1='docs/impl-guides/g.md';i1='docs/impl-guides/g-impl-report-20260101-1000.md';v1='docs/impl-guides/g-verify-report-20260101-1100.md';g2='docs/impl-guides/g-verify-report-20260101-1100-impl-guide-20260101-1200.md';led=d/'docs/cycle-state/x-ledger-20260101-0900.md';pkg=f'**Goal doc:** {q}{goal}{q}\n**First guide:** {q}{g1}{q}\n**Parent cycle:** {q}none — standalone goal{q}\n**Severity floor:** medium\n**Start profile:** default\n';(d/src).write_text(f'# S\n\n## Findings\n\n{b} ID {b} Severity {b} Area {b} Finding {b}\n{b}---{b}---{b}---{b}---{b}\n{b} OP-01 {b} medium {b} a {b} b {b}\n\n## Handoff\n- Source: {q}operator{q}\n- Scope: {q}OP-01{q}\n- State: {q}reviewed{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-guide{q}\n');(d/goal).write_text(f'# Goal\n\n{pkg}**Source reports:** {q}{src}{q}\n**Round bound:** 5\n');(d/g1).write_text(f'# G1\n\n{pkg}**Source:** {q}{src}{q}\n\n### IMPL-1: first\n\n**Wave:** 1\n**Source:** {q}{src}#OP-01{q}\n\n## Handoff\n- Source: {q}{src}{q}\n- Scope: {q}{src}#OP-01{q}\n- State: {q}planned{q}\n- Evidence: {q}abc{q}\n- Next: {q}/start-impl {g1}{q}\n');(d/i1).write_text(f'# I1\n\n{pkg}**Delivery round:** 1 of 5\n**Source:** {q}{g1}{q}, {q}none{q}\n**Source reports:** {q}{src}{q}\n\n## Card results\n{b} Card {b} Outcome {b} Evidence {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g1}#IMPL-1{q} {b} implemented {b} abc {b}\n\n## Handoff\n- Source: {q}{g1}{q}\n- Scope: {q}{g1}#IMPL-1{q}\n- State: {q}implemented{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-verify {g1} {i1}{q}\n');(d/v1).write_text(f'# V1\n\n{pkg}**Delivery round:** 1 of 5\n**Source:** {q}{g1}{q}, {q}{i1}{q}, {q}none{q}\n**Source reports:** {q}{src}{q}\n**Previous verification-chain head:** {q}none{q}\n\n## Card verification\n{b} Card {b} Status {b} Notes {b}\n{b}---{b}---{b}---{b}\n{b} {q}{g1}#IMPL-1{q} {b} verified {b} ok {b}\n\n## Target IV findings\n{b} ID {b} Severity {b} Area {b} Finding {b}\n{b}---{b}---{b}---{b}---{b}\n{b} IV-01 {b} medium {b} a {b} needs fix {b}\n\n## Handoff\n- Source: {q}{g1}{q}, {q}{i1}{q}\n- Scope: {q}{g1}#IMPL-1{q}\n- State: {q}verified{q}\n- Evidence: {q}abc{q}\n- Next: {q}/impl-guide {v1}{q}\n');(d/g2).write_text(f'# G2\n\n{pkg}**Source:** {q}{src}{q}, {q}{v1}{q}\n\n### IMPL-1: fix iv\n\n**Wave:** 1\n**Source:** {q}{v1}#IV-01{q}\n\n## Handoff\n- Source: {q}{v1}{q}\n- Scope: {q}{v1}#IV-01{q}\n- State: {q}planned{q}\n- Evidence: {q}abc{q}\n- Next: {q}/start-impl {g2}{q}\n');led.write_text(f'# L\n\n**Cycle plan:** {q}none — standalone goal{q}\n\n{R.LEDGER_TABLE}\n');S.run(['git','add','.'],cwd=d,check=True);S.run(['git','commit','-qm','seed'],cwd=d,check=True);err='';exec('''try:\n R.resume_machine(root=d,guide=g2,verification=v1,ledger=led)\nexcept R.RoundCloseError as e:\n err=str(e)\n''');print(err)"` prints one `RoundCloseError` message that is not the generic `verification must name the exact current guide…` text. It names `docs/impl-guides/g-verify-report-20260101-1100-impl-guide-20260101-1200.md` and the requirement that a Goal-package replan guide names exactly one `Source`, and ends with `Next: /impl-guide `, never `Next: none`.
- [ ] judgment: On the reading's fixture, `refusal_route.untail(message)[1]` starts with `/impl-guide ` and names the package floor `medium`. The same fixture with only `docs/impl-guides/g-verify-report-20260101-1100.md` as the guide's `Source` raises nothing from `_replan_predecessor` or `_guide_segments`. Measured at planning, its first refusal is then a later step's: the minimal fixture's missing `## Protected independent admission` section.
- [ ] judgment: `build_replan_history`'s single-`Source` replan still resumes to phase `implement`, as `test_admission_only_resume_publicly_admits_the_replan_s_first_attempt` pins, while the same history with a second header `Source` refuses with the new cause. A First guide whose header names two Sources resumes exactly as at base. `prospective_replan_errors` returns the new refusal for the two-`Source` guide staged and uncommitted.
- [ ] judgment: `tools/round_close.py` ends, after IMPL-3 and this card, with fewer lines than its 10,907 at `fff1f2d3` (`wc -l`).
- [ ] judgment: Pass `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_refusal_route_census`, `tests.test_replan_admission_e2e`, `tests.test_replan_admission_e2e_2`, `tests.test_source_reports_admission_e2e`, `tests.test_resume_closures`, `tests.test_round_close_outcome_resume`, `tests.test_round_close_effect_branch`, the live corpus check `tests.test_lightweight_contract` (tracked path ceiling), and the complete local block at integration.

#### Edge cases

- A guide whose header names zero Sources gets the same refusal; it never falls back to the generic message.
- An EFF replan guide whose single `Source` is a closing outcome report resumes as at base; the new branch reads only the header's Source count.
- The two committed historical guides named in the triage notes keep their bytes. Their resume still refuses first with `Round bound must be a positive integer`.

#### Test scenarios

- **Unit:** `_replan_predecessor` on a committed two-`Source` replan guide raises `RoundCloseError` whose `untail` route starts `/impl-guide `. With one `Source` it returns the predecessor tuple.
- **Integration:** `resume_machine` on the reading's fixture refuses with the new cause. `build_replan_history` with a second header `Source` on its replan guide refuses the same way, and without it resumes to phase `implement`.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Writers and the verifier launch only through `tools/wave_driver.py prepare` and the Workflow tool, with explicit per-agent model and effort. Compose by ownership and dependencies first; tier is a per-agent property and splits no wave. The three agents run in parallel, so each needs an isolated workspace or a serialized shared directory with before/after snapshots. Each writer edits only its listed paths, runs its targeted checks and reports without committing; the coordinator owns integration and commits. All waves stay inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verification completes one round, and a dirty exact repair starts the next. No agent line carries a tier range.

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — IMPL-3 and IMPL-4 both edit `tools/round_close.py` and `tests/test_round_close.py`, so Agent 1 runs them in the order IMPL-3, IMPL-4. Records a measurement over another card's bytes — IMPL-4's Definition of Done reads the line count of `tools/round_close.py`, which IMPL-3 shrinks, so IMPL-4 ends IMPL-3's own sequence. Agent 1 is the long pole (most owned paths: seven, against six and four). Agents 2 and 3 own disjoint paths. No card extends a sibling-created artifact or depends on a removal. No card's edit moves a value recorded elsewhere: the planning probe moved no recorded context figure for the shortened `references/guardian-mode.md`, and no fixture under `tests/fixtures` records a figure of a scoped `tools/` file. The four cards' acceptance claims hold together. The orchestration-code and `SKILL.md` caps are read once at integration, never by a card beside a byte-changing sibling.
- **Agent 1 — Workstream A: round_close deduplication and replan cause** — IMPL-3, IMPL-4 — files: `tools/global_gate_resumption.py`, `tools/round_close.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_global_gate_resumption.py`, `tests/test_refusal_route_census.py`, `tests/refusal_routes_round_close.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: guardian Claude admission** — IMPL-1 — files: `tools/guardian_host.py`, `references/guardian-mode.md`, `tests/test_guardian_host.py`, `tests/test_guardian_register.py`, `tests/test_toolkit_repair_contract.py`, `tests/test_install_contract.py` — complexity: S — reasoning: standard
- **Agent 3 — Workstream C: wave driver path canonicalization** — IMPL-2 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_agy_routes.py` — complexity: M — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 4 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-b18` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lanes follow `references/gate-depth.md` and the published local block; project commands need the ordinary invocation opt-in. The integration writer checks each writer's path ownership. It re-records context figures with `python3 <resolved-toolkit>/tools/context_budget_rerecord.py apply --advance-provenance` as its own commit only if `tests.test_skill_behaviour` shows a moved figure. It reruns the four readings on the joined tree and requires their targets. It then runs the full published local block in `CLAUDE.md` once: coverage floors, lossless check, payload budget (orchestration code at or below 4,420,000 B, every `SKILL.md` at or below 48,000 B), formatting, lint, typing and shell checks. Require every stage green, `tools/round_close.py` and `tools/guardian_host.py` below their base line counts, `git diff --numstat fff1f2d3 -- tools/` adding no more lines than it deletes, no test-count drop from 7,501 and no weakened assertion.

After implementation evidence is committed, bind fresh same-HEAD host gate evidence before protected independent verification, following `references/full-measurements.md`. The independent owner exercises the real `guardian_host.py start`, `wave_driver.py close-round`/`close` argument handling, `round_close.py progress` and `resume` routes with negative controls, and checks every business acceptance criterion. No fixture result proves a live guardian session, a consumer repository or a release.

## Handoff

- Source: `docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md`
- Scope: `docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-01`, `docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-02`, `docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-03`, `docs/audits/operator-findings-20261219-1725-b18-simplification-and-dedup.md#OP-04`
- State: `planned`
- Evidence: `uncommitted` at planning base `fff1f2d30415097c4cd67bb62ccf77aaed179153`. All four source readings reproduced their recorded values.
- Next: `/start-impl docs/impl-guides/b18-simplification-and-dedup-impl-guide-20261219-1730.md`
