# Implementation guide — retain reads every end a delegated pipeline makes at its launcher, and stage-row records a later delivery round

**Toolkit version:** 15.5.0
**Source:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401.md`
**Generated:** 2026-10-12T04:23:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261009-1137.md`
**Acceptance sweep:** none

## Subject history and triage

This is the direct target-IV replan the round-5 verification `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401.md` recommends. At that head all eighteen cards of the first guide are in the cycle's verified set and none is dirty, so no same-guide repair precedes this guide. Two target IVs are open: that report's own `IV-01` (medium), which carries its downgrade of the first guide's `IMPL-10` to `partial`, and the carried `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261010-0753.md#IV-01` (low, holistic), which the round-2 verification emitted and rounds 3 to 5 carried uncarded. Both clear the `low` filter and both become cards; none is proposed as `rejected`, `discharged` or `landed`, and no operator decision is proposed.

Recurrence (Step 1.7), one line per prior cycle that named each subject:

- **`retain` on a delegated pipeline that ended at its launcher (IMPL-1).** Round 1 (`docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md#IMPL-10`, report `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-impl-report-20261009-2229.md`) changed `tools/wave_driver.py` and its tests; `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261010-0143.md` recorded `partial` (`retain` refused a `DELEGATED_NO_DELIVERY` workstream). Round 2 (`docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-impl-report-20261010-0644.md`) changed the same two files and `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261010-0753.md` recorded `verified`: a converged cycle, which clears the count. Rounds 3 and 4 wrote no card for the subject (not attempted). Round 5 attempted no card for it either: its declared integration repair changed `_jsonl_rows` in `tools/wave_driver.py`, and the re-measurement in `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401.md` downgraded `IMPL-10` to `partial` and emitted `IV-01` about the wider class. Attempted cycles since the convergence: 0.
- **`stage-row` across delivery rounds (IMPL-2).** Round 1 (`docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md#IMPL-6`) changed `tools/round_close.py`'s `stage-row` and `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261010-0143.md` recorded `verified`, closing OP-33: converged. `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261010-0753.md` emitted `IV-01` about later delivery rounds; rounds 3, 4 and 5 carried it uncarded (not attempted). Attempted cycles: 0.

Paperwork spinning (Step 1.8): round 3 changed only a lifecycle artifact (its cost-reservation row), so it is a paperwork cycle; rounds 2, 4 and 5 each changed a tool file. Neither subject has two consecutive paperwork cycles.

Tiers: IMPL-1 is `high` because it repeats `IMPL-10`, which recorded `partial` in `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401.md`, and for no other reason. IMPL-2 is `standard` work that shares IMPL-1's agent, because `tests/test_wave_driver.py` imports `tools/round_close.py` at module scope; it records the agent's resolved `high` and pays the uplift. The agent runs natively on Claude, outside the parent plan's `economy+standard` executor act `X-01`.

`references/continuous-mode.md` sits on the delivery family's mandatory invocation path, so a byte change there moves recorded context figures that only a separate two-pass re-record can ratify. IMPL-2 therefore rewrites its stage-row sentences byte-neutrally (32,306 B before and after). No narrowing is recorded.

## Requirement trace

| Source | Production caller and owner | Observable | Integration owner |
|---|---|---|---|
| `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401.md#IV-01` | `tools/wave_driver.py retain` (`retain_workflow_records`) → declared records → `tools/tier_honouring.py`; agreement with `delegated_routing.stage_due` and `workflow_codex.close_receipts`; IMPL-1, Agent 1 | IV-01 reading of the round-5 verification | Orchestrator integrator |
| `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261010-0753.md#IV-01` | `tools/round_close.py stage-row` (`stage_row`) → the cycle's stage table → the R3 completion check; `references/continuous-mode.md` R3; IMPL-2, Agent 1 | IV-01 reading of the round-2 verification | Orchestrator integrator |

## Cards

### IMPL-1: `retain` reads every end the generated pipeline makes at its launcher

**Source:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401.md#IV-01`
**Severity/Priority:** medium
**Workstream:** A — Lifecycle records across launcher ends and delivery rounds
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5027 tests in 1634.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `06bcb992f93487e97982c149acd37401f14426ee` (log SHA-256 `92cc47cf243c6b0279b22259b309aef577b68e8eb40aeb57430f21f87106bc22`). Modules: `tests.test_wave_driver` 129.1 s.

#### Context

The first guide's `IMPL-10` added `wave_driver.py retain`: it binds each Workflow transcript to its declared agent by the generated prompt, copies it with its `.meta.json` to the declared record, and for a delegated workstream copies the launcher stage's transcript to `<record stem>.launcher.jsonl`; an absent or ambiguous match is refused and nothing is written (OP-13). Round 2 taught it that a pipeline whose launcher returned `DELEGATED_NO_DELIVERY` starts no later stage, but it recognises that end only through `_workflow_launcher_no_delivery` (`tools/wave_driver.py:1950`), which reads an exit-0 header split on line feeds alone with an empty `CODEX-DELIVERY`. The generated pipeline (`workflow_codex.render_workflow`, `tools/workflow_codex.py:780-797`) also ends at its launcher with `DELEGATED_EXECUTOR_FAILED` — a terminal `NOT-COMPLETED`, a `CODEX-EXIT` other than `0`, or no `WRAPPER-EXIT=0` line — and reads the header by JavaScript's line terminators, so a no-delivery return with CRLF line ends ends it too. For each of those ends `retain` reads the three never-started stages as absent matches and refuses the whole run (`Agent 1/integrator needs exactly one completed transcript … found 0`), writing no record — neither the launcher record `IMPL-10` promises nor a sibling native writer's — while `delegated_routing.stage_due` and `close_receipts` already read those stages as never run. `tools/delegated_routing.py` holds the pipeline's own launcher checks as `_launcher_header` and `_launcher_end` (lines 151-197).

#### Reading at guide time

`docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401.md#IV-01` — From the repository root: `python3 -c "import hashlib,json,subprocess,sys,tempfile;from pathlib import Path;R=('launcher','integrator','reviewer','fix');d=Path(tempfile.mkdtemp());run,wf=d/'run',d/'wf';(run/'records').mkdir(parents=True);wf.mkdir();spec=run/'codex-A.launch.json';spec.write_text('{}');(run/'launch-input.json').write_text('{}');p={r:'Read '+r+'.md. Verify SHA-256 '+hashlib.sha256(r.encode()).hexdigest()+'; stop on mismatch.' for r in R+('writer',)};(run/'calls.json').write_text(json.dumps([{'agent':'Agent 1','record':str(run/'records'/'executor.jsonl'),'workflow_executor':str(spec),'workflow_stages':[{'role':r,'prompt':p[r]} for r in R]},{'agent':'Agent 2','record':str(run/'records'/'writer.jsonl'),'arguments':{'prompt':p['writer']}}]));n=chr(10);w=lambda i,task,ret:[(wf/('agent-'+i+'.jsonl')).write_text(json.dumps({'type':'user','message':{'content':task}})+n+json.dumps({'type':'assistant','message':{'content':[{'type':'text','text':ret}],'stop_reason':'end_turn'}})+n),(wf/('agent-'+i+'.meta.json')).write_text('{}')];w('launcher',p['launcher'],'CODEX-EXIT=NOT-COMPLETED'+n+'WRAPPER-EXIT=NOT-COMPLETED'+n+'CODEX-FINAL-BEGIN'+n+'wrapper ended'+n+'CODEX-FINAL-END'+n);w('writer',p['writer'],'done');(wf/'journal.jsonl').write_text(''.join(json.dumps({'type':'result','agentId':i})+n for i in ('launcher','writer')));e=subprocess.run([sys.executable,'tools/wave_driver.py','retain','run','--records-root',str(d),'--workflow-dir',str(wf)],capture_output=True).returncode;print({'retain_exit':e,'records_written':sorted(x.name for x in (run/'records').iterdir())})"`

Value at emission: At `1bfb53ad`: `{'retain_exit': 2, 'records_written': []}`; the same command with the launcher's return replaced by an exit-0 empty-delivery return printed `{'retain_exit': 0, 'records_written': ['executor.launcher.jsonl', 'executor.launcher.meta.json', 'writer.jsonl', 'writer.meta.json']}`, the value the repaired `retain` must print for this run

Re-run at this guide's base `8638c309`: `{'retain_exit': 2, 'records_written': []}`.

#### What to do

1. In `retain_workflow_records`, decide a delegated pipeline's end from its launcher's last attempt with the pipeline's own checks — the header as `delegated_routing._launcher_header` reads it and the end as `_launcher_end` decides it, JavaScript line terminators included — in place of `_workflow_launcher_no_delivery`; `tools/delegated_routing.py` stays unchanged.
2. When that end is `DELEGATED_NO_DELIVERY` or `DELEGATED_EXECUTOR_FAILED`, keep the launcher record and list each later stage without a transcript in `not_run` with that end as its reason; refuse a later stage that has a transcript after such an end, naming the stage and the end.
3. Keep refusing, with nothing written, a missing or ambiguous match of a stage the pipeline did start (a delivering return) and a launcher return `_launcher_end` reads as incomplete.
4. Remove `_workflow_launcher_no_delivery` once nothing calls it.
5. Add the tests below to `tests/test_wave_driver.py`.

Follow `delegated_routing.stage_due` (`tools/delegated_routing.py:231`), which already decides the same ends from the same record.

#### Scope
- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-01's reading of `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401.md` prints `{'retain_exit': 0, 'records_written': ['executor.launcher.jsonl', 'executor.launcher.meta.json', 'writer.jsonl', 'writer.meta.json']}` at the round's result commit.
- [ ] For each of four launcher returns — `CODEX-EXIT=1` with `WRAPPER-EXIT=1`; `CODEX-EXIT=NOT-COMPLETED`; `CODEX-EXIT=0` with `WRAPPER-EXIT=1`; an exit-0 return with an empty `CODEX-DELIVERY` and CRLF line ends — beside a completed native writer, `retain` exits 0, writes the launcher record and the writer's record with their transcripts' bytes, and lists the integrator, reviewer and fix stages in `not_run` with reason `DELEGATED_EXECUTOR_FAILED` for the first three and `DELEGATED_NO_DELIVERY` for the fourth.
- [ ] After each of those four ends, a later stage that has a completed transcript is refused naming that stage and that end, and no record is written.
- [ ] A delivering launcher return (non-empty `CODEX-DELIVERY`) whose integrator transcript is absent, or present twice, is still refused with no record written, and so is a launcher return with no `CODEX-EXIT` line.
- [ ] For each of the four ends, with no resume of the pipeline's run rendered, `delegated_routing.stage_due` over the retained launcher record returns `None` for every stage `retain` lists in `not_run`.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A launcher reattached once is decided by its last attempt: a first attempt without `CODEX-EXIT` followed by a `NOT-COMPLETED` attempt lists the later stages in `not_run` with `DELEGATED_EXECUTOR_FAILED`.
- `retain` still refuses two transcripts carrying the same brief digest, and writes nothing.

#### Test scenarios
- **Unit:** each of the four launcher ends beside a completed native writer makes `retain` exit 0 with both records written and three `not_run` entries carrying that end; restoring `_workflow_launcher_no_delivery` as the end reader makes the `NOT-COMPLETED` case refuse with `found 0` again.
- **Integration:** for each end, the owners `retain` lists in `not_run` are exactly the later stages `delegated_routing.stage_due` reads as not due over the record `retain` wrote.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

### IMPL-2: `stage-row` records a later delivery round of the same guide

**Source:** `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261010-0753.md#IV-01`
**Severity/Priority:** low
**Workstream:** A — Lifecycle records across launcher ends and delivery rounds
**Wave:** 1
**Reasoning tier:** high
**Test baseline:** `Ran 5027 tests in 1634.6s across 103 modules (0 failed)`, `python3 tools/concurrent_test_run.py`, measured at `06bcb992f93487e97982c149acd37401f14426ee` (log SHA-256 `92cc47cf243c6b0279b22259b309aef577b68e8eb40aeb57430f21f87106bc22`). Modules: `tests.test_round_close` 268.0 s, `tests.test_continuous_mode_contract` 1.7 s.

#### Context

OP-33 (`docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137.md#IMPL-6`, verified in round 1) made the stage table append-only: `round_close.py stage-row` (`stage_row`, `tools/round_close.py:1626`) appends a row readers take as the guide's latest, repeats the latest row idempotently, and moves each status cell only forward — `**owed**`, `**in flight**`, then `done` with an exact report path — by `_stage_rank` (`tools/round_close.py:1616`). A guide's later delivery round (a same-guide repair after a dirty verification) has a new implementation report and a new verification, so its row moves `impl` from one `done` report to another and `impl-verify` from `done` back to `**owed**` or `**in flight**`; `stage_row` refuses both as moves that are not forward. This cycle's stage table (`docs/cycle-state/review-cycle-direct-change-20261009-1137-stages-20261009-1138.md`) therefore still names round 1's reports for the first guide after five rounds, the hand-edit-or-ignore-R3 impact OP-33 names. The IV's Location also names that table; it stays out of this card's Scope because it is the cycle's own register, which no writer commit may touch, and the orchestrator appends its rows with the repaired command. `references/continuous-mode.md` (lines 213-216) states the one-way rule with no rounds.

#### Reading at guide time

`docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261010-0753.md#IV-01` — From the repository root: `python3 -c "import subprocess,sys,tempfile;from pathlib import Path;b,q=chr(124),chr(96);row=lambda c:b+' '+(' '+b+' ').join(c)+' '+b;done=lambda p:'done — '+q+p+q;t=Path(tempfile.mkdtemp())/'stages.md';t.write_text('# Stage table\n\n'+row(['Lifecycle (guide)','impl','impl-verify','outcome-review'])+'\n'+row(['---']*4)+'\n'+row([q+'g.md'+q,done('i1.md'),done('v1.md'),'**owed**'])+'\n');step=lambda i,v:subprocess.run([sys.executable,'tools/round_close.py','stage-row','--stages',str(t),'--guide','g.md','--impl',i,'--impl-verify',v,'--outcome-review','**owed**'],capture_output=True).returncode;print({'round_2_implemented':step(done('i2.md'),'**in flight**'),'round_2_verified':step(done('i2.md'),done('v2.md'))})"`

Value at emission: At `1e00dcc0`: `{'round_2_implemented': 1, 'round_2_verified': 1}` (both refused); with the transition rule relaxed to admit a lateral `done` move the same command printed `{'round_2_implemented': 1, 'round_2_verified': 0}`

Re-run at this guide's base `8638c309`: `{'round_2_implemented': 1, 'round_2_verified': 1}`.

#### What to do

1. Let `stage_row` append a row that opens the guide's next delivery round: its `impl` cell is `done` with an implementation report no earlier row of that guide named, and its `impl-verify` cell is then `**owed**`, `**in flight**`, or `done` with a verification report no earlier row of that guide named.
2. Keep OP-33's rules inside one round unchanged: the latest row per guide is the one readers take, an identical row appends nothing, a move back within a round is refused naming the guide and the column, the status-shape check runs before anything is written, and the four columns and the command's arguments stay the interface.
3. Refuse, naming the guide, a row whose `impl` or `impl-verify` cell names a report an earlier round of that guide recorded, and an `outcome-review` cell that moves back.
4. Rewrite the stage-row sentences of `references/continuous-mode.md` (lines 213-216) to state the per-round rule and how a later delivery round starts, keeping the file's byte count unchanged.
5. Add the tests below to `RoundCloseStageRowTests` in `tests/test_round_close.py`.

Follow the existing `RoundCloseStageRowTests` fixtures in `tests/test_round_close.py`.

#### Scope
- Files: `tools/round_close.py`, `tests/test_round_close.py`, `references/continuous-mode.md`, `tests/test_continuous_mode_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done
- [ ] IV-01's reading of `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261010-0753.md` prints `{'round_2_implemented': 0, 'round_2_verified': 0}` at the round's result commit.
- [ ] Over a table whose guide's latest row is `done` with `i1.md`, `done` with `v1.md`, `**owed**`, the rows (`done` with `i2.md`, `**owed**`), (`done` with `i2.md`, `**in flight**`) and (`done` with `i2.md`, `done` with `v2.md`), each with `outcome-review` `**owed**`, are appended in that order, and repeating the last one appends nothing.
- [ ] After round 2's verified row, a row moving `impl-verify` back to `**in flight**` with `i2.md`, a row naming `i1.md` again, and a row pairing `i2.md` with `v1.md` each exit non-zero naming the guide, and the table's bytes are unchanged.
- [ ] `python3 -c "import pathlib;print(len(pathlib.Path('references/continuous-mode.md').read_bytes()))"` prints `32306` at the round's result commit, and the file's stage-row paragraph states that a `done` implementation report no earlier row of the guide named opens its next delivery round.
- [ ] Existing tests pass; the integrated whole-tree run and quality gates pass at the round's result commit.

#### Edge cases
- A guide's first row is appended as before, whatever its cells.
- One guide's later round never reads or constrains another guide's rows.
- A narrative status cell is still refused before the table is touched.

#### Test scenarios
- **Unit:** the three later-round rows append in order and the repeat appends nothing; restoring the one-way rank comparison for a new implementation report makes the first of them exit 1 again.
- **Unit:** each refused row — a move back within round 2, a return to round 1's report, a reuse of round 1's verification — exits non-zero naming the guide and leaves the table's bytes unchanged.

#### Dependencies
- Blocked by: none
- Blocks: nothing

---

## Execution plan

**Internal redispatch limit:** 1
Resolve runtime and workspace mode per `references/runtime-execution.md`. Compose by ownership and dependencies first; split by tier/profile only when the launch call requires it. All waves remain inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`; that attempt's fresh verify completes the cycle's next round. Each agent owns its listed files, and no agent line carries a tier range. The one agent is `high` and runs natively on Claude; the orchestrator integrates its commits and runs the whole-tree gate.

### Guide execution wave 1
- Relation forced by: a card's test reads a file it does not own — `tests/test_wave_driver.py` (IMPL-1) imports `tools/round_close.py` (IMPL-2) at module scope, so both cards share one agent
- **Agent 1 — Workstream A: Lifecycle records across launcher ends and delivery rounds** — IMPL-1, IMPL-2 — files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tools/round_close.py`, `tests/test_round_close.py`, `references/continuous-mode.md`, `tests/test_continuous_mode_contract.py` — complexity: M — reasoning: high
- Mixed bundle: Agent 1 resolves to `high`; IMPL-2 pays the uplift. Splitting it into an earlier standard agent would cost one more guide-execution-wave boundary, because IMPL-1's test module imports IMPL-2's `tools/round_close.py`.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1 | 2 | M | high | default | none | `/Users/botmateusz/workspaces/claude/claude-skills-routing-fix` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

## Handoff
- Source: `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401.md`
- Scope: `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401.md#IV-01`, `docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261010-0753.md#IV-01`
- State: `planned`
- Evidence: `8638c30922922bd186af29428faf962ed9dca9cc`; both IV readings re-run at that commit reproduce their values at emission
- Next: `/start-impl docs/impl-guides/operator-findings-20261009-1122-toolkit-defect-repair-impl-guide-20261009-1137-verify-report-20261012-0401-impl-guide-20261012-0423.md`
