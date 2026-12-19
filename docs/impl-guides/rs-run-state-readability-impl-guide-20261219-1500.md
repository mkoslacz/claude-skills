# Implementation guide — run-state readability: signer brief wave form, entering-EFF route, effective round bound, closed terminator vocabulary and stage-table close

**Toolkit version:** 16.12.96
**Source:** `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md`
**Generated:** 2026-12-19 15:00:00 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/rs-run-state-readability-impl-guide-20261219-1500-goal.md`
**First guide:** `docs/impl-guides/rs-run-state-readability-impl-guide-20261219-1500.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261219-1443.md`
**Acceptance sweep:** none

## Triage notes

All five source rows clear the `low` floor and are unplanned at `1e4f6b0465e789d7b55f06cf0482cc83109f6c16`, which adds only the source report to `5647887c`. The whole source was read as data. Each `Read how` command was replayed from the repository root at `1e4f6b04` and printed its recorded `Value at emission`. No row is proposed for rejection or `landed`, and no card needs an operator decision. Brief item B-06 (F3, the current wave) has no finding and gets no card: the source shows the wave already sits in the `Wave` column of every reservation row (its C-03).

| Finding | Disposition | Tier rationale |
|---|---|---|
| OP-01, low | IMPL-1 rewords one signer-brief format rule to the template's wave gate exit form. | Economy. One bullet in one function plus one behaviour test. The source fixes the wording target and forbids changing the template and readers, so no design choice is left. |
| OP-02, low | IMPL-2 names the caller's `--outcome`/`--outcome-accounting` route on the entering-EFF refusal. | Standard. The route is threaded through `resume_machine`'s existing caller-form derivation and is tested by `untail`. |
| OP-03, low | IMPL-3 records the effective round bound in a thirteenth ledger column. | Standard. Column name, position, width compatibility and both derivations of the bound are fixed below. |
| OP-05, low | IMPL-4 adds the closed terminator vocabulary to the phase contract and refuses other `observe` values. | Standard. The members are fixed by the source (its C-05) and the refusal shape is fixed below. |
| OP-04, low | IMPL-5 adds a `Terminator` column to the stage table and appends the closing row from `observe`. | Standard. Trigger, row content, table location and the order rule are fixed below. |

Area paths left out of a Scope: OP-01's `start-impl/SKILL.md` and `tools/report_preflight.py`, because the source keeps the template and both readers unchanged and IMPL-1's test only reads them; OP-02's `tools/refusal_route.py`, because `next_step` and `untail` are reused unchanged. OP-04's `review-cycle/SKILL.md` stays in IMPL-5's Scope as its floor although the skill defers the stage-table contract to `references/continuous-mode.md`, so no edit is expected there.

Version note (source A-01, A-02). IMPL-3 and IMPL-5 keep committed twelve-column ledgers and four-column stage tables observing and replaying, so committed run state stays compatible. IMPL-4 narrows what `observe --terminator` accepts while committed rows still replay, because `resume` never reads that cell. That narrowing may need more than a patch version; the terminator report names it for the operator's release decision. This run edits neither `version.txt` nor `CHANGELOG.md`.

### Lineage and attempts

- Every subject is a new operator root with zero attempted cycles and no paperwork cycle; no ratification is pending.
- OP-01: the brief line came from the direct commit `c87f51d3` (2026-12-07), never from a card. Not attempted.
- OP-02: the closing-EFF branch came from `42443220` (pragmatic v21 CR-01), which converged on admitting an EFF a replayed closing outcome emitted. The route for an entering EFF outside that set was never carded. Not attempted.
- OP-03, OP-04, OP-05: the ledger table (`a25e9fc6`, `bf440e91`), the stage table and its forward-only order delivered and converged in earlier rounds. No card attempted a bound column, a stage-table closing state or a closed terminator vocabulary.
- Whole-tree baseline, measured for this guide: `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `1e4f6b04` ran 7,474 tests across 196 modules, exit 0, with an empty `Failing records:` set.

### Boundaries for every card

Work only in `/Users/botmateusz/workspaces/claude/claude-skills-rs` on `claude/rs-run-state-readability-20261219`. Writers and the verifier launch only through `tools/wave_driver.py` and the Workflow tool. No `version.txt` or `CHANGELOG.md` edit, push, tag, release, merge to `main` or `./install.sh`. Extend the existing ledger, stage table and phase contract only: no new record, registry, sidecar or state store. Prefer the subtractive remedy where one exists.

The unmerged package B-17 also edits `tools/round_close.py`'s `progress` rendering, `references/guardian-mode.md` and `tests/test_consumer_chain_e2e.py`. No card edits `render_progress`, `_progress_chain`, `_render_progress_body`, `references/guardian-mode.md` or `tests/test_consumer_chain_e2e.py`; the merge at release is expected.

Every new or changed `raise` in `tools/round_close.py` ends with a `next_step(...)` tail (`tests.test_refusal_route_census`). Refusal tests assert exit status, written bytes and the route `refusal_route.untail` reads, never English prose. A command added to skill or reference text carries the `<resolved-toolkit>/` prefix.

`review-cycle/SKILL.md` is 47,461 B at the base and `impl-verify/SKILL.md` is the largest skill at 47,484 B. Against the 48,000 B target and the 500 B headroom floor in `tools/skill_payload_budget.py`, `review-cycle/SKILL.md` must end at or below 47,500 B, so no headroom warning prints. `review-cycle/SKILL.md` and `references/continuous-mode.md` sit on the delivery family's mandatory path (the `CLAUDE.md` one-liner reads 53,963 B and 176,953 B of headroom). Their recorded context figures in `tests/fixtures/skill-behaviour/context-budget.json`, `tests/test_skill_behaviour.py` and `CLAUDE.md` are re-recorded once by the integration writer; no card edits those three files. Orchestration code is 4,378,924 B under the unchanged 4,420,000 B cap.

## Cards

### IMPL-1: State the wave gate exit status in the signer brief in the template's form

**Source:** `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-01`
**Severity/Priority:** low
**Workstream:** B — signer brief wording
**Wave:** 1
**Reasoning tier:** economy
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,474 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `1e4f6b0465e789d7b55f06cf0482cc83109f6c16`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

`_brief` in `tools/report_kit.py` renders the signer's format rules. One bullet tells the signer to record bare integer gate exit codes and never append parenthetical prose to them. The implementation-report template publishes the `**Wave gate exit status:**` field as `wave {N}: {exit code} (marker present, log {N}B)` or `wave {N}: blocked — {exact reason}`, and `report_preflight.wave_gate_record_defects` refuses a bare `0`. Two consumer signers followed the brief and `round_close.py draft` refused their reports (source E-02, E-05..E-07).

#### Reading at guide time

`docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-01` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tools import report_kit as K;b=K._brief('signer',guide='g',card_ids=['IMPL-1'],run_dirs=[],collections=[],summary_labels=[],sections=[],card_walk_table=('',''),probe_table=('',''),probe_owed=False);print({'forbids_parenthetical':'never append parenthetical' in b,'names_template_form':'(marker present, log' in b})"` — from the repository root; proxy: two substrings of the brief `_brief` renders stand in for its gate-exit instruction (`never append parenthetical` for the prohibition and `(marker present, log` for the template's form); negative control: the same command with `b=K.NO_REMEASUREMENT_RULE;` in place of the `_brief` call, a sibling paragraph of the same brief that carries neither → {'forbids_parenthetical': False, 'names_template_form': False}; unreached: {names_template_form}; positive control: `b=open('start-impl/SKILL.md').read();`, the template's own text → {'forbids_parenthetical': False, 'names_template_form': True}

Value at emission: `{'forbids_parenthetical': True, 'names_template_form': False}` at `5647887c`; target: `{'forbids_parenthetical': False, 'names_template_form': True}`

Planning replay at `1e4f6b04` of the `tools/report_kit.py` `_brief` render printed `{'forbids_parenthetical': True, 'names_template_form': False}` and exited 0.

#### What to do

1. In `tools/report_kit.py` `_brief`, swap the format-rule bullet about bare integer gate exit codes for one stating the wave gate exit status in the template's two forms, `wave {N}: {exit code} (marker present, log {N}B)` and `wave {N}: blocked — {exact reason}`, with one concrete example the reader admits, such as `wave 1: 0 (marker present, log 119B)`. The prohibition of the parenthetical goes. Every other format rule, the JSON skeleton and `STAGED_GATE_DRY_RUN` keep their bytes.
2. Keep the template and both preflight readers exactly as they are; the source limits this finding to wording.
3. Cover it with a behaviour test in `tests/test_report_kit.py`. Render the signer brief, collect every backticked `wave N: …` example it carries and feed each, under the field label `report_preflight.published_wave_gate_field` reads from the template, to `report_preflight.wave_gate_record_defects`. Each must return `[]`, while the bare `wave 1: 0` still returns its bare-exit-code defect. Assert the reader's result, never the brief's English (`ProseAssertionSubjectTests`).

Reuse: `report_preflight.published_wave_gate_field`, `report_preflight.wave_gate_record_defects` and `GATE_EXIT_WITH_MARKER_LOG` exist; the fixture behind `test_signer_brief_embeds_renderable_mechanical_facts_template` already renders `signer-brief.md` through `report_kit.generate`. Search for a second copy of the gate-exit rule in `tools/report_kit.py`: none.

#### Scope

- Files: `tools/report_kit.py`, `tests/test_report_kit.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import sys;sys.path.insert(0,'.');from tools import report_kit as K;b=K._brief('signer',guide='g',card_ids=['IMPL-1'],run_dirs=[],collections=[],summary_labels=[],sections=[],card_walk_table=('',''),probe_table=('',''),probe_owed=False);print({'forbids_parenthetical':'never append parenthetical' in b,'names_template_form':'(marker present, log' in b})"` prints `{'forbids_parenthetical': False, 'names_template_form': True}`.
- [ ] judgment: Every `wave N: …` example in the rendered signer brief returns `[]` from `report_preflight.wave_gate_record_defects` under the published field label, and `wave 1: 0` still returns one bare-exit-code defect.
- [ ] judgment: At integration, the card's diff touches only its two Scope files; `start-impl/SKILL.md` and `tools/report_preflight.py` are byte-unchanged.
- [ ] judgment: `tests.test_report_kit` passes, the live corpus check in `tests.test_lightweight_contract` passes, and the complete local block passes at integration.

#### Edge cases

- A blocked wave written in the brief's second form, `wave 2: blocked — the gate could not start`, is admitted by the same reader; `wave 2: blocked` with no reason is still refused.
- The brief's JSON skeleton renders the same bytes as at the base, so `test_signer_brief_embeds_renderable_mechanical_facts_template` and `test_signer_owned_values_are_not_prefilled_in_the_skeleton` pass unchanged.

#### Test scenarios

- **Unit:** The brief's example under the published label yields `[]`; `wave 1: 0` yields exactly one defect naming the bare exit code; `wave 1: blocked` yields the empty-reason defect.
- **Integration:** `report_kit.generate` on the existing fixture writes a `signer-brief.md` whose every wave example passes the reader `round_close.py draft` runs, and the OP-01 reading prints its target.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-2: Name the caller's outcome-accounting route on the entering-EFF refusal

**Source:** `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-02`
**Severity/Priority:** low
**Workstream:** A — run-state registers
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,474 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `1e4f6b0465e789d7b55f06cf0482cc83109f6c16`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

`_entering_accounting` admits an entering `EFF-nn` only when a replayed closing outcome emitted it. Any other entering `EFF-` ref falls through to the IV-only refusal "needs explicit IV finding evidence", whose tail is `next_step()`, the "none" form. That refusal is raised under `resume` and, through `_validate_observation_targets` and `resume_machine`, under `observe`. Both commands accept `--outcome` and `--outcome-accounting`, and the consumer replay admitted the EFF with exactly those two arguments (source E-03, E-08..E-10). `resume_machine` already derives `caller_command` in the caller's form for BLOCKED handovers, and the closing-EFF branch already names `NEXT_RESUME_OUTCOME` for its own accounting refusals.

#### Reading at guide time

`docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-02` — Read how: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;sys.path.insert(0,'.');from tools import round_close as R,refusal_route as F;B=chr(124);d=P.Path(tempfile.mkdtemp());f=d/'docs/audits/o.md';f.parent.mkdir(parents=True);f.write_text('# O\n\n**Mode:** closing\n\n## Findings\n\n'+B.join(['','ID','Severity','Finding',''])+'\n'+B.join(['','---','---','---',''])+'\n'+B.join(['','EFF-01','low','x',''])+'\n');[S.run(['git','-C',str(d),'-c','user.email=a@b','-c','user.name=a',*a],capture_output=True) for a in (['init','-q'],['add','-A'],['commit','-qm','f'])];g=lambda:R._entering_accounting(None,d,frozenset({'docs/audits/o.md#EFF-01'}),1);exec('try:\n g();o=0\nexcept R.RoundCloseError as x:\n o=F.untail(str(x))[1]');print(o)"` — from the repository root

Value at emission: `None` at `5647887c`; target: a route command that carries `--outcome <closing report> --outcome-accounting <accounting.json>`

Planning replay at `1e4f6b04` over `tools/round_close.py` `_entering_accounting` printed `None` and exited 0.

#### What to do

1. In `tools/round_close.py`, let `_entering_accounting` take the route its entering-`EFF-` refusal names as a keyword argument defaulting to `NEXT_RESUME_OUTCOME`, so the source reading's direct four-argument call names the resume form. Only a ref whose identifier starts `EFF-` and reaches the final raise uses it. An `OP-`, `IV-` or other ref keeps `next_step()`, and the message before `; Next:` stays byte-identical. Add no raise site.
2. In `resume_machine`, pass that route in the caller's form. Under `observe` (`_prospective_observation` set) it is the `observe` route for that iteration plus ` --outcome <closing report> --outcome-accounting <accounting.json>`; under `resume` it is `NEXT_RESUME_OUTCOME`. Both carry the `--budget-amendment` flags `caller_command` appends. Build them from `NEXT_OBSERVE`, `NEXT_RESUME_OUTCOME` and that existing derivation, not a third spelling.
3. Extend `test_a_cycle_own_entering_non_iv_ref_still_needs_its_accounting` in `tests/test_round_close_outcome_resume.py` to read the route with `refusal_route.untail(err)[1]` and assert the resume route carrying `--outcome-accounting`. Drive the same fixture through `observe` and assert the `observe` route. Keep one entering non-EFF ref asserting `None`.

Reuse: `caller_command`, `NEXT_OBSERVE`, `NEXT_RESUME_OUTCOME`, `_budget_flags`, `refusal_route.next_step` and `refusal_route.untail` exist. Search for another caller of `_entering_accounting`: only `resume_machine`.

#### Scope

- Files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`
- Pinned text: `entering subject needs explicit IV finding evidence`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;sys.path.insert(0,'.');from tools import round_close as R,refusal_route as F;B=chr(124);d=P.Path(tempfile.mkdtemp());f=d/'docs/audits/o.md';f.parent.mkdir(parents=True);f.write_text('# O\n\n**Mode:** closing\n\n## Findings\n\n'+B.join(['','ID','Severity','Finding',''])+'\n'+B.join(['','---','---','---',''])+'\n'+B.join(['','EFF-01','low','x',''])+'\n');[S.run(['git','-C',str(d),'-c','user.email=a@b','-c','user.name=a',*a],capture_output=True) for a in (['init','-q'],['add','-A'],['commit','-qm','f'])];g=lambda:R._entering_accounting(None,d,frozenset({'docs/audits/o.md#EFF-01'}),1);exec('try:\n g();o=0\nexcept R.RoundCloseError as x:\n o=F.untail(str(x))[1]');print(o)"` prints a route that carries `--outcome <closing report> --outcome-accounting <accounting.json>` instead of `None`; for this direct call it is `NEXT_RESUME_OUTCOME`.
- [ ] judgment: Raised under `observe`, the route begins `python3 <resolved-toolkit>/tools/round_close.py observe` with that call's `--iter`; raised under `resume`, it begins `python3 <resolved-toolkit>/tools/round_close.py resume`. Both carry the two outcome arguments. An entering ref of any other prefix still reads `None` from `untail`, and the text before the tail is unchanged.
- [ ] judgment: The existing public `observe`/`resume --outcome --outcome-accounting` tests in `tests.test_round_close_outcome_resume` still admit the EFF the route names.
- [ ] judgment: `tests.test_round_close_outcome_resume`, `tests.test_refusal_route_census`, `tests.test_round_close` and `tests.test_round_close_2` pass, the live corpus check in `tests.test_lightweight_contract` passes, and the complete local block passes at integration.

#### Edge cases

- An `EFF-` ref a replayed closing outcome emitted, but whose report is not `**Mode:** closing`, keeps its own "needs closing EFF evidence" refusal and tail.
- The closing-EFF branch's two accounting refusals keep `NEXT_RESUME_OUTCOME` byte for byte; only the fall-through raise changes its route.

#### Test scenarios

- **Unit:** A direct `_entering_accounting` call on a committed one-row closing report with `EFF-01` outside `closing_emitted` raises with route `NEXT_RESUME_OUTCOME`; with `OP-01` it raises with route `None`.
- **Integration:** The mid-cycle entry fixture driven through the `observe` and `resume` CLIs yields a route in each caller's own form, read by `untail` from stderr.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-3: Record the effective round bound in one fixed ledger column

**Source:** `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-03`
**Severity/Priority:** low
**Workstream:** A — run-state registers
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,474 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `1e4f6b0465e789d7b55f06cf0482cc83109f6c16`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

By contract an immutable Goal and plan keep their original `**Round bound:**`, and an approval takes effect only through the ordered `--budget-amendment` paths a caller passes (source E-11, E-12). `_resume_budget` already computes the Goal's bound raised by those paths. The live ledger's header carries only `**Cycle plan:**`, and none of the twelve `LEDGER_TABLE` columns holds a bound (E-13), so the operator's status line guesses it with six regular expressions (E-14). `append_row` sizes a row by the ledger's own header. Readers address columns by name (`_table_columns`, `wave_driver` `launch-outcome`, `inner_redispatch`) or by index 0–11. `ledger_init` already holds the facts' `round_bound`, which its package check binds to the Goal and the plan; at that moment the package is staged, not committed, so `_resume_budget` cannot read it.

#### Reading at guide time

`docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-03` — Read how: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;sys.path.insert(0,'.');from tools import round_close as R;Q=chr(96);B=chr(124);d=P.Path(tempfile.mkdtemp());w=lambda p,s:(d/p).parent.mkdir(parents=True,exist_ok=True) or (d/p).write_text(s);t=lambda *c:B+B.join(c)+B+'\n';q=lambda s:Q+s+Q;k='**Goal doc:** '+q('docs/impl-guides/g-goal.md')+'\n**First guide:** '+q('docs/impl-guides/g.md')+'\n**Parent cycle:** '+q('none — standalone goal')+'\n**Severity floor:** low\n**Start profile:** default\n';w('docs/audits/src.md','# S\n\n## Findings\n\n'+t('ID','Severity','Area','Finding')+t('---','---','---','---')+t('OP-01','low','a','b')+'\n## Expected effects\n\n'+t('Finding','Observable','Read how','Value at emission')+t('---','---','---','---')+t(q('docs/audits/src.md#OP-01'),'x',q('python3 -V'),'1')+'\n## Handoff\n- Source: '+q('operator')+'\n- Scope: '+q('OP-01')+'\n- State: '+q('reviewed')+'\n- Evidence: '+q('uncommitted')+'\n- Next: '+q('none')+'\n');w('docs/impl-guides/g-goal.md','# Goal\n\n'+k+'**Source reports:** '+q('docs/audits/src.md')+'\n**Round bound:** 5\n');w('docs/impl-guides/g.md','# Guide\n\n'+k+'\n## Cards\n\n### IMPL-1: x\n\n**Source:** '+q('docs/audits/src.md#OP-01')+'\n\n#### Scope\n- Files: '+q('a.py')+'\n');w('docs/audits/operator-decisions-20261219-0000-x.md','**Status:** approved\n**Goal doc:** '+q('docs/impl-guides/g-goal.md')+'\n**First guide:** '+q('docs/impl-guides/g.md')+'\n**Cycle plan:** '+q('none — standalone goal')+'\n**New round bound:** 7\n');w('docs/cycle-state/x-ledger-20261219-0000.md','# L\n\n**Cycle plan:** '+q('none — standalone goal')+'\n\n'+R.LEDGER_TABLE+'\n');[S.run(['git','-C',str(d),'-c','user.email=a@b','-c','user.name=a',*a],capture_output=True) for a in (['init','-q'],['add','-A'],['commit','-qm','f'])];o=lambda l,m,*x:S.run([sys.executable,'tools/round_close.py','observe','--root',str(d),'--ledger',str(d/l),'--iter','0','--delivery-round','0','--phase','package','--guide','docs/impl-guides/g.md','--target-subset','docs/audits/src.md#OP-01','--round-cost','0','--progress','p','--gate','none','--terminator',m,*x],capture_output=True).returncode;e=o('docs/cycle-state/x-ledger-20261219-0000.md','none','--budget-amendment','docs/audits/operator-decisions-20261219-0000-x.md');L=d/'docs/cycle-state/x-ledger-20261219-0000.md';c=R._table_columns(L,R.LEDGER_HEADER,step='x');s=R._register_rows(L.read_text().splitlines(),R.LEDGER_HEADER,step='x')[2];r=s[-1][1] if s else [];print({'observe_exit':e,'columns_holding_the_amended_bound':[n for n,v in zip(c,r) if v==str(7)]})"` — from the repository root

Value at emission: `{'observe_exit': 0, 'columns_holding_the_amended_bound': []}` at `5647887c`; target: `observe_exit` 0 and exactly one column name in the list

Planning replay at `1e4f6b04` printed `{'observe_exit': 0, 'columns_holding_the_amended_bound': []}` and exited 0.

#### What to do

1. In `tools/round_close.py`, append one column named `Round bound` after `Terminator` to `LEDGER_TABLE` (thirteen columns and separators). Append the same cell to the `## Iteration ledger` template header and separator row in `review-cycle/SKILL.md`, so `LEDGER_TABLE` stays that header byte for byte.
2. Let `observe` take the bound as an internal keyword, with no new CLI flag. When the ledger's own header carries `Round bound`, the row's thirteenth cell is the effective bound as a bare decimal. `ledger_init` passes the facts' `round_bound`; every other call derives it with `_resume_budget` over the guide's committed package and the same ordered `--budget-amendment` paths the call replays. Compute it before the row reaches `_validate_observation_targets`, so the prospective row `resume_machine` replays is the row written.
3. A ledger whose header has the twelve legacy columns keeps observing and replaying as today: twelve cells and no bound derived. Positional readers stay on indices 0–11, and every whole-row comparison (`_validate_observation_targets`' existing-row check, `_prospective_ledger_text`, `resume_machine`'s candidate row) works in the ledger's own width.
4. In `references/package-intake.md`'s budget-amendment paragraph, add that `observe` records the effective bound in the ledger's `Round bound` column, so a reader takes it from the newest row. The iteration-ledger row of `references/continuous-mode.md` already defers to the skill's template; touch it only if a sentence there enumerates the columns.
5. Cover it in `tests/test_round_close.py` and, where the observe and resume fixtures live, `tests/test_round_close_2.py`.

Reuse: `_resume_budget`, `_resume_package_tuple`, `_committed_text`, `_table_columns` and `append_row` exist. Search for a second ledger-table spelling in `tools/`: none besides `LEDGER_TABLE`.

#### Scope

- Files: `tools/round_close.py`, `review-cycle/SKILL.md`, `references/package-intake.md`, `references/continuous-mode.md`, `tests/test_round_close.py`, `tests/test_round_close_2.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;sys.path.insert(0,'.');from tools import round_close as R;Q=chr(96);B=chr(124);d=P.Path(tempfile.mkdtemp());w=lambda p,s:(d/p).parent.mkdir(parents=True,exist_ok=True) or (d/p).write_text(s);t=lambda *c:B+B.join(c)+B+'\n';q=lambda s:Q+s+Q;k='**Goal doc:** '+q('docs/impl-guides/g-goal.md')+'\n**First guide:** '+q('docs/impl-guides/g.md')+'\n**Parent cycle:** '+q('none — standalone goal')+'\n**Severity floor:** low\n**Start profile:** default\n';w('docs/audits/src.md','# S\n\n## Findings\n\n'+t('ID','Severity','Area','Finding')+t('---','---','---','---')+t('OP-01','low','a','b')+'\n## Expected effects\n\n'+t('Finding','Observable','Read how','Value at emission')+t('---','---','---','---')+t(q('docs/audits/src.md#OP-01'),'x',q('python3 -V'),'1')+'\n## Handoff\n- Source: '+q('operator')+'\n- Scope: '+q('OP-01')+'\n- State: '+q('reviewed')+'\n- Evidence: '+q('uncommitted')+'\n- Next: '+q('none')+'\n');w('docs/impl-guides/g-goal.md','# Goal\n\n'+k+'**Source reports:** '+q('docs/audits/src.md')+'\n**Round bound:** 5\n');w('docs/impl-guides/g.md','# Guide\n\n'+k+'\n## Cards\n\n### IMPL-1: x\n\n**Source:** '+q('docs/audits/src.md#OP-01')+'\n\n#### Scope\n- Files: '+q('a.py')+'\n');w('docs/audits/operator-decisions-20261219-0000-x.md','**Status:** approved\n**Goal doc:** '+q('docs/impl-guides/g-goal.md')+'\n**First guide:** '+q('docs/impl-guides/g.md')+'\n**Cycle plan:** '+q('none — standalone goal')+'\n**New round bound:** 7\n');w('docs/cycle-state/x-ledger-20261219-0000.md','# L\n\n**Cycle plan:** '+q('none — standalone goal')+'\n\n'+R.LEDGER_TABLE+'\n');[S.run(['git','-C',str(d),'-c','user.email=a@b','-c','user.name=a',*a],capture_output=True) for a in (['init','-q'],['add','-A'],['commit','-qm','f'])];o=lambda l,m,*x:S.run([sys.executable,'tools/round_close.py','observe','--root',str(d),'--ledger',str(d/l),'--iter','0','--delivery-round','0','--phase','package','--guide','docs/impl-guides/g.md','--target-subset','docs/audits/src.md#OP-01','--round-cost','0','--progress','p','--gate','none','--terminator',m,*x],capture_output=True).returncode;e=o('docs/cycle-state/x-ledger-20261219-0000.md','none','--budget-amendment','docs/audits/operator-decisions-20261219-0000-x.md');L=d/'docs/cycle-state/x-ledger-20261219-0000.md';c=R._table_columns(L,R.LEDGER_HEADER,step='x');s=R._register_rows(L.read_text().splitlines(),R.LEDGER_HEADER,step='x')[2];r=s[-1][1] if s else [];print({'observe_exit':e,'columns_holding_the_amended_bound':[n for n,v in zip(c,r) if v==str(7)]})"` prints `{'observe_exit': 0, 'columns_holding_the_amended_bound': ['Round bound']}`.
- [ ] judgment: `ledger-init` on a fixture package writes an `O(0)` row whose `Round bound` equals the Goal's `**Round bound:**`. An observation replaying two ordered amendments (5 to 7 to 9) writes `9`. A lower or out-of-order amendment still refuses as today and writes nothing.
- [ ] judgment: A ledger with the twelve-column header observes after a verification and `resume` replays it; the new row has twelve cells. The ledger-init chains in `tests.test_delivery_flow_e2e`, `tests.test_admission_parity_e2e_5` and `tests.test_consumer_chain_e2e` pass on thirteen-column ledgers.
- [ ] judgment: `review-cycle/SKILL.md` ends at or below 47,500 B (`wc -c`) and its ledger template header equals the first line of `LEDGER_TABLE`. No new record, sidecar or register exists, and `render_progress` is untouched.
- [ ] judgment: `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_observation_targets`, `tests.test_observation_zero`, `tests.test_resume_closures`, `tests.test_round_close_outcome_resume` and `tests.test_continuous_mode_contract` pass, and `tests.test_skill_behaviour` passes after the integration writer's re-record.
- [ ] judgment: The live corpus checks in `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract` and `tests.test_lightweight_contract` pass, and the complete local block passes at integration.

#### Edge cases

- A standalone-goal ledger (`**Cycle plan:**` none) derives its bound through `_resume_budget` exactly as a cycle ledger does; that is the OP-03 reading's own fixture.
- Re-running the same observation reports the existing thirteen-cell row as done and writes nothing.

#### Test scenarios

- **Unit:** `observe` over a committed package with an amendment from 5 to 7 writes `7` in `Round bound` and in no other cell; without an amendment it writes `5`.
- **Integration:** `ledger-init` writes `5` at `O(0)`, a later observation with an amendment writes the raised bound, and `resume` replays the thirteen-column ledger; a twelve-column ledger observes and replays unchanged.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-4: Close the terminator vocabulary in the phase contract

**Source:** `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-05`
**Severity/Priority:** low
**Workstream:** A — run-state registers
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,474 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `1e4f6b0465e789d7b55f06cf0482cc83109f6c16`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

`observe` writes `--terminator` verbatim, and no reader reads the Terminator cell back (source E-19). The skill names four terminators (`floor met`, `stall`, `bound`, `gate`), while the phase contract spells `Phase.SUCCESS` and seven `StopReason` values. The census found more than forty spellings in consumer ledgers (E-20). The source resolves the vocabulary's spelling: one closed set owned by the phase contract, with the skill's four names reconciled to it once (its C-05). Tests pass `continue` as a terminator in three places.

#### Reading at guide time

`docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-05` — Read how: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;sys.path.insert(0,'.');from tools import round_close as R;Q=chr(96);B=chr(124);d=P.Path(tempfile.mkdtemp());w=lambda p,s:(d/p).parent.mkdir(parents=True,exist_ok=True) or (d/p).write_text(s);t=lambda *c:B+B.join(c)+B+'\n';q=lambda s:Q+s+Q;k='**Goal doc:** '+q('docs/impl-guides/g-goal.md')+'\n**First guide:** '+q('docs/impl-guides/g.md')+'\n**Parent cycle:** '+q('none — standalone goal')+'\n**Severity floor:** low\n**Start profile:** default\n';w('docs/audits/src.md','# S\n\n## Findings\n\n'+t('ID','Severity','Area','Finding')+t('---','---','---','---')+t('OP-01','low','a','b')+'\n## Expected effects\n\n'+t('Finding','Observable','Read how','Value at emission')+t('---','---','---','---')+t(q('docs/audits/src.md#OP-01'),'x',q('python3 -V'),'1')+'\n## Handoff\n- Source: '+q('operator')+'\n- Scope: '+q('OP-01')+'\n- State: '+q('reviewed')+'\n- Evidence: '+q('uncommitted')+'\n- Next: '+q('none')+'\n');w('docs/impl-guides/g-goal.md','# Goal\n\n'+k+'**Source reports:** '+q('docs/audits/src.md')+'\n**Round bound:** 5\n');w('docs/impl-guides/g.md','# Guide\n\n'+k+'\n## Cards\n\n### IMPL-1: x\n\n**Source:** '+q('docs/audits/src.md#OP-01')+'\n\n#### Scope\n- Files: '+q('a.py')+'\n');w('docs/cycle-state/x-ledger-20261219-0000.md','# L\n\n**Cycle plan:** '+q('none — standalone goal')+'\n\n'+R.LEDGER_TABLE+'\n');w('docs/cycle-state/y-ledger-20261219-0000.md','# L\n\n**Cycle plan:** '+q('none — standalone goal')+'\n\n'+R.LEDGER_TABLE+'\n');[S.run(['git','-C',str(d),'-c','user.email=a@b','-c','user.name=a',*a],capture_output=True) for a in (['init','-q'],['add','-A'],['commit','-qm','f'])];o=lambda l,m,*x:S.run([sys.executable,'tools/round_close.py','observe','--root',str(d),'--ledger',str(d/l),'--iter','0','--delivery-round','0','--phase','package','--guide','docs/impl-guides/g.md','--target-subset','docs/audits/src.md#OP-01','--round-cost','0','--progress','p','--gate','none','--terminator',m,*x],capture_output=True).returncode;print({'none':o('docs/cycle-state/x-ledger-20261219-0000.md','none'),'stall. BLOCKED at K=2':o('docs/cycle-state/y-ledger-20261219-0000.md','stall. BLOCKED at K=2')})"` — from the repository root

Value at emission: `{'none': 0, 'stall. BLOCKED at K=2': 0}` at `5647887c`; target: `{'none': 0, 'stall. BLOCKED at K=2': 1}`

Planning replay at `1e4f6b04` printed `{'none': 0, 'stall. BLOCKED at K=2': 0}` and exited 0.

#### What to do

1. In `references/review-cycle-phase-contract.py`, add one closed vocabulary, `LEDGER_TERMINATORS`: `none` for a non-terminal row, then `Phase.SUCCESS` and every `StopReason` value, derived from those enums so they cannot drift. Add no phase, stop reason or fifth terminator (continuous-mode R4).
2. In `tools/round_close.py`, refuse at the top of `observe`, before reading the open set or writing any file, a terminator outside that vocabulary. Raise it as `RoundCloseError` (exit 1, not argparse's exit 2) whose `next_step` route is `NEXT_OBSERVE` with the admitted values listed in place of `<terminator>`. Match exactly, with no case folding or trimming. The `--terminator` help text names the vocabulary.
3. In `review-cycle/SKILL.md`, reconcile the four terminator names with `LEDGER_TERMINATORS` in one sentence beside the `### The four terminators` table: floor met records `success`, bound `round bound`, stall `stall`, gate the stop reason that fired, a running row `none`, and detail goes in Progress. The table's first and last columns and its single "terminal state" clause stay as they are, because `tests.test_skill_behaviour` reads them. Keep the file at or below 47,500 B by tightening wording elsewhere in it without dropping a rule.
4. Replace `continue` with `none` where tests pass it as a terminator (`tests/test_round_close.py` twice, `tests/test_observation_targets.py` once). Add refusal tests to `tests/test_round_close.py` and a vocabulary test to `tests/test_review_cycle_phase_contract.py`.

Reuse: `Phase`, `StopReason`, `_phase_contract()`, `NEXT_OBSERVE` and `next_step` exist. Search for a reader of the Terminator cell in `tools/`: none, so committed rows need no migration.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `tools/round_close.py`, `review-cycle/SKILL.md`, `tests/test_round_close.py`, `tests/test_observation_targets.py`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import subprocess as S,sys,tempfile,pathlib as P;sys.path.insert(0,'.');from tools import round_close as R;Q=chr(96);B=chr(124);d=P.Path(tempfile.mkdtemp());w=lambda p,s:(d/p).parent.mkdir(parents=True,exist_ok=True) or (d/p).write_text(s);t=lambda *c:B+B.join(c)+B+'\n';q=lambda s:Q+s+Q;k='**Goal doc:** '+q('docs/impl-guides/g-goal.md')+'\n**First guide:** '+q('docs/impl-guides/g.md')+'\n**Parent cycle:** '+q('none — standalone goal')+'\n**Severity floor:** low\n**Start profile:** default\n';w('docs/audits/src.md','# S\n\n## Findings\n\n'+t('ID','Severity','Area','Finding')+t('---','---','---','---')+t('OP-01','low','a','b')+'\n## Expected effects\n\n'+t('Finding','Observable','Read how','Value at emission')+t('---','---','---','---')+t(q('docs/audits/src.md#OP-01'),'x',q('python3 -V'),'1')+'\n## Handoff\n- Source: '+q('operator')+'\n- Scope: '+q('OP-01')+'\n- State: '+q('reviewed')+'\n- Evidence: '+q('uncommitted')+'\n- Next: '+q('none')+'\n');w('docs/impl-guides/g-goal.md','# Goal\n\n'+k+'**Source reports:** '+q('docs/audits/src.md')+'\n**Round bound:** 5\n');w('docs/impl-guides/g.md','# Guide\n\n'+k+'\n## Cards\n\n### IMPL-1: x\n\n**Source:** '+q('docs/audits/src.md#OP-01')+'\n\n#### Scope\n- Files: '+q('a.py')+'\n');w('docs/cycle-state/x-ledger-20261219-0000.md','# L\n\n**Cycle plan:** '+q('none — standalone goal')+'\n\n'+R.LEDGER_TABLE+'\n');w('docs/cycle-state/y-ledger-20261219-0000.md','# L\n\n**Cycle plan:** '+q('none — standalone goal')+'\n\n'+R.LEDGER_TABLE+'\n');[S.run(['git','-C',str(d),'-c','user.email=a@b','-c','user.name=a',*a],capture_output=True) for a in (['init','-q'],['add','-A'],['commit','-qm','f'])];o=lambda l,m,*x:S.run([sys.executable,'tools/round_close.py','observe','--root',str(d),'--ledger',str(d/l),'--iter','0','--delivery-round','0','--phase','package','--guide','docs/impl-guides/g.md','--target-subset','docs/audits/src.md#OP-01','--round-cost','0','--progress','p','--gate','none','--terminator',m,*x],capture_output=True).returncode;print({'none':o('docs/cycle-state/x-ledger-20261219-0000.md','none'),'stall. BLOCKED at K=2':o('docs/cycle-state/y-ledger-20261219-0000.md','stall. BLOCKED at K=2')})"` prints `{'none': 0, 'stall. BLOCKED at K=2': 1}`.
- [ ] judgment: `LEDGER_TERMINATORS` equals `none`, then `success`, then every `StopReason` value in enum order, and the test derives that expectation from the enums rather than a typed list.
- [ ] judgment: `observe` exits 0 for each admitted value and 1 for `continue`, `floor met`, `bound`, `gate (BLOCKED)`, `Stall` and ` stall`. A refused call leaves the ledger, the retained snapshot and any stage table byte-identical, and its `untail` route lists every admitted value.
- [ ] judgment: A fixture ledger whose committed rows carry free-text terminators still replays through `resume` unchanged.
- [ ] judgment: `review-cycle/SKILL.md` ends at or below 47,500 B, its terminator table keeps its first-column names and last column, and one sentence names `LEDGER_TERMINATORS` with the mapping. `python3 tools/skill_payload_budget.py` exits 0 and prints no headroom warning.
- [ ] judgment: `tests.test_review_cycle_phase_contract`, `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_observation_targets`, `tests.test_terminal_owner_3`, `tests.test_refusal_route_census` and `tests.test_continuous_mode_contract` pass, and `tests.test_skill_behaviour` passes after the integration writer's re-record.
- [ ] judgment: The live corpus checks in `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract` and `tests.test_lightweight_contract` pass, and the complete local block passes at integration.

#### Edge cases

- `ledger_init`'s `O(0)` call with `none`, and every chain fixture passing `none` or `stall`, keep passing unchanged.
- The refusal precedes `open_refs` and `_validate_observation_targets`, so a refused call costs no guard run and writes nothing.

#### Test scenarios

- **Unit:** Membership is exactly the derived tuple; a value one character off an admitted one is refused.
- **Integration:** The CLI `observe` with `continue` exits 1 with an unchanged ledger and a route naming the vocabulary; with `round bound` it writes the row.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-5

### IMPL-5: Close the stage table when a terminator is recorded

**Source:** `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-04`
**Severity/Priority:** low
**Workstream:** A — run-state registers
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,474 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `1e4f6b0465e789d7b55f06cf0482cc83109f6c16`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

The stage table has no closing state. `stage-row` admits only `**owed**`, `**in flight**` or `done — path` in four columns, and no toolkit step writes a stage row when a terminator is recorded (source E-15). Of 61 consumer ledgers whose newest row is terminal, 51 have a stage table still ending in `**owed**` (E-16). `stage_row` already writes cells by the table's own header and refuses a header column it has no value for; `_stage_rank` is one-way. `ledger_init` names `{plan}-ledger-{stamp}.md` and `{plan}-stages-{stamp}.md` together. A terminal status was rejected because stops are liftable (E-16, G-DECISION). IMPL-4 supplies the vocabulary that says which values are terminal.

#### Reading at guide time

`docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-04` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tools import round_close as R;print(R.STAGE_COLUMNS)"` — from the repository root

Value at emission: `('Lifecycle (guide)', 'impl', 'impl-verify', 'outcome-review')` at `5647887c`; target: these four plus one terminator column

Planning replay at `1e4f6b04` of `tools/round_close.py` `STAGE_COLUMNS` printed `('Lifecycle (guide)', 'impl', 'impl-verify', 'outcome-review')` and exited 0.

#### What to do

1. In `tools/round_close.py`, append `Terminator` to `STAGE_COLUMNS`, so `STAGE_TABLE` and every new `ledger_init` table have five columns. `stage_row` takes a `terminator` keyword defaulting to `none`; the `stage-row` CLI keeps its flags and writes `none` there. The `Terminator` column is excluded from the forward-only rank check and from the delivery-round report checks, so a row after a closing row moves forward by its status columns alone. A four-column table keeps writing four cells, because its header decides.
2. In `observe`, when the recorded terminator is not `none`, append the current guide's closing row through `stage_row`: the guide's latest status cells (three `**owed**` when the table has no row for it) and the terminator in `Terminator`. The table is the one `ledger_init` created beside this ledger: same directory, the ledger's file name with `-ledger-` replaced by `-stages-`, and a `**Cycle plan:**` line equal to the ledger's. Check it before the ledger row is written; refuse with a `next_step` tail when that file names another Cycle plan, and write no stage row when it does not exist. Append the closing row after the ledger row. A re-run of the same observation reports it done, and `observe`'s output includes the stage-row result.
3. In `references/continuous-mode.md`, state in R3's `stage-row` paragraph and in the stage-table record row that `observe` appends the closing row with its terminator and that the next row carries `none`, so a lifted stop continues the one-way order. Add no completion refusal and no terminal status.
4. Cover it in `tests/test_round_close.py`, adjusting only fixtures whose subject is the written stage-row width.

Reuse: `stage_row`, `_table_columns`, `_register_rows`, `_stage_rank`, `_package_field` and IMPL-4's `LEDGER_TERMINATORS` exist. Search for another stage-table writer in `tools/`: none besides `stage_row`.

#### Scope

- Files: `tools/round_close.py`, `references/continuous-mode.md`, `review-cycle/SKILL.md`, `tests/test_round_close.py`, `tests/test_continuous_mode_contract.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import sys;sys.path.insert(0,'.');from tools import round_close as R;print(R.STAGE_COLUMNS)"` prints `('Lifecycle (guide)', 'impl', 'impl-verify', 'outcome-review', 'Terminator')`.
- [ ] judgment: On a `ledger-init` fixture, an observation recording `stall` appends exactly one stage row carrying the guide's latest three status cells and `stall`. A re-run appends nothing, a following `stage-row` moves forward with `none`, and a status moved backwards is still refused.
- [ ] judgment: With a four-column stage table, or with no paired stage table, an observation recording a terminator exits 0 and leaves the stage file byte-identical or absent. A paired table naming another Cycle plan refuses before the ledger row is written.
- [ ] judgment: `replay` and `package-preflight` read both a five-column and a four-column table. `review-cycle/SKILL.md` stays at or below 47,500 B.
- [ ] judgment: `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_continuous_mode_contract`, `tests.test_delivery_flow_e2e`, `tests.test_admission_parity_e2e_5`, `tests.test_admission_parity_census` and `tests.test_consumer_chain_e2e` pass.
- [ ] judgment: The live corpus checks in `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract` and `tests.test_lightweight_contract` pass, and the complete local block passes at integration.

#### Edge cases

- `none` never appends a stage row, so every non-terminal observation leaves the stage table unchanged.
- A stop lifted by a budget amendment continues from the closing row: the next observation records `none` and appends nothing, and the next `stage-row` writes `none` in `Terminator` with statuses moving only forward.

#### Test scenarios

- **Unit:** `stage_row` on a five-column table with a terminator after a row of identical statuses appends one row; the same call repeated reports done; a later call with `none` and a forward status appends.
- **Integration:** `ledger-init`, an observation recording `stall`, a budget amendment and the next `stage-row` leave a table whose last two rows are the closing row and the resumed row, and `replay` reads it.

#### Dependencies

- Blocked by: IMPL-4
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One closed ledger terminator vocabulary derived from `Phase.SUCCESS` and `StopReason` | IMPL-4 | `references/review-cycle-phase-contract.py` | IMPL-4, IMPL-5 |

IMPL-4 runs before IMPL-5 inside Agent 1.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`; writers and the verifier launch only through `tools/wave_driver.py` and the Workflow tool, with explicit per-agent model and effort. Compose by ownership and dependencies first; tier is a per-agent property and splits no wave. Each writer edits only its listed paths, runs its targeted checks and reports without committing; the coordinator owns integration and commits. All waves stay inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`; that attempt's fresh verification completes one round, and a dirty exact repair starts the next.

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — IMPL-2, IMPL-3, IMPL-4 and IMPL-5 all edit `tools/round_close.py`; IMPL-3, IMPL-4 and IMPL-5 also share `observe`, `review-cycle/SKILL.md` and `tests/test_round_close.py`, so Agent 1 runs them in the order IMPL-2, IMPL-3, IMPL-4, IMPL-5. Dependency — IMPL-4 blocks IMPL-5, whose closing row fires on IMPL-4's terminal values. The `review-cycle/SKILL.md` byte bound is measured inside Agent 1's own sequence, so no card records a measurement over a concurrently changing sibling. No card extends a sibling-created artifact or depends on a removal, and the five acceptance claims hold together. Agent 2's two paths are disjoint from Agent 1's and bind no recorded value. The context figures that `review-cycle/SKILL.md` and `references/continuous-mode.md` move are the integration writer's single re-record.
- **Agent 1 — Workstream A: run-state registers** — IMPL-2, IMPL-3, IMPL-4, IMPL-5 — files: `tools/round_close.py`, `tests/test_round_close_outcome_resume.py`, `review-cycle/SKILL.md`, `references/package-intake.md`, `references/continuous-mode.md`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `references/review-cycle-phase-contract.py`, `tests/test_observation_targets.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_continuous_mode_contract.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: signer brief wording** — IMPL-1 — files: `tools/report_kit.py`, `tests/test_report_kit.py` — complexity: S — reasoning: economy

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 5 | M | standard, economy | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-rs` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lanes follow `references/gate-depth.md` and the published local block; project commands need the ordinary invocation opt-in. The integration writer checks each writer's path ownership, then re-records the context figures with `python3 <resolved-toolkit>/tools/context_budget_rerecord.py apply --advance-provenance` as its own commit, because a gated commit cannot both move mandatory-path bytes and pass `tests.test_skill_behaviour` (the `CLAUDE.md` gotcha). It reruns the five readings on the joined tree and requires their targets, then runs the full published local block in `CLAUDE.md`: coverage floors, lossless check, payload budget with no headroom warning, formatting, lint, typing and shell checks. Require every stage green, no test-count drop from 7,474 and no weakened assertion.

After implementation evidence is committed, bind fresh same-HEAD host gate evidence before protected independent verification, following `references/full-measurements.md`. The independent owner exercises the real `observe`, `resume`, `ledger-init`, `stage-row` and `report_kit.generate` routes with negative controls and checks every business acceptance criterion. No fixture result proves a consumer repository, a release or the operator's status line.

## Handoff

- Source: `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md`
- Scope: `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-01`, `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-02`, `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-03`, `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-04`, `docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-05`
- State: `planned`
- Evidence: `uncommitted` at planning base `1e4f6b0465e789d7b55f06cf0482cc83109f6c16`. All five source readings reproduced their recorded values.
- Next: `/start-impl docs/impl-guides/rs-run-state-readability-impl-guide-20261219-1500.md`
