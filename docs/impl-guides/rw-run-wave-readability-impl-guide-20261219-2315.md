# Implementation guide — run-wave readability: per-wave stage rows and per-agent report files

**Toolkit version:** 16.12.97
**Source:** `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md`
**Generated:** 2026-12-19 23:15:00 CET
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315-goal.md`
**First guide:** `docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261219-2315.md`
**Acceptance sweep:** none

## Triage notes

All four source rows are `low`, clear the `low` floor, and are open and unplanned at `cabd91e7c737d937b35bcb74323043ef017e8281` (`finding_guard.py open` lists each as `unplanned … no guide`). That base adds only the source report and the agreed specification to the source's measured commit `6beaaa4a`. The whole source, the specification and `docs/audits/pragmatic-review-report-v174.md` were read as data. Each `## Expected effects` `Read how` command was extracted byte-for-byte from the report and replayed from the repository root at `cabd91e7`. Each printed its recorded `Value at emission` and exited 0, and OP-03's declared negative control (`b=o;`) printed `{'reports_dir': False, 'brief_lacks_own_report_path': False}`. The operator's answers settle every mechanism choice (P1–P4 accepted, Q1 = B; source G-CONFLICT and G-DECISION cleared). No card waits on a decision, and no row is proposed for rejection or `landed`.

| Finding | Disposition | Tier rationale |
|---|---|---|
| OP-01, low | IMPL-1 widens the `**in flight**` cell to carry the wave suffix and admits in-flight → in-flight moves. It also appends the guide's wave-start row inside the reservation commit `prepare` already makes. | Standard. The cell format, commit placement and skip behaviour are fixed by the source (P1–P3, Q1 = B) and v174 `## Priced and kept`. The writer threads one optional input through `admit` and composes a two-path reservation commit. |
| OP-02, low | IMPL-2 appends the wave-end row as `close-round`'s last act after exit 0 and commits the stage table alone through the `--commit-index` route. | Standard. Trigger, commit route and skip behaviour are fixed by the source (P3). The handover-base requirement below is fixed by measurement. |
| OP-03, low | IMPL-3 creates `<run_dir>/reports/` and adds the write-your-report line to every non-Codex writer brief. | Standard. One directory and one brief line, but the line must survive `validate_writer_call`'s byte-identical re-render, which leaves the writer one structural choice. |
| OP-04, low | IMPL-4 copies each published `.out` to `<run_dir>/reports/<record stem>.md` at all three `.out` publishers. | Standard. The copy rule is fixed, but three publication paths with distinct fixtures (wrapper, gone-wrapper branch, `rebind`) leave test-layout judgment. |

Each Scope holds its finding's whole `Area` cell, the test modules that pin a scoped file's bytes and the test modules the card changes. `tools/lifecycle_gate_dispatch.py` joins IMPL-2's Scope without an expected edit: its `admitted_commit`, the `--commit-index` route `_commit_reservation` already uses, takes any declared path set. `references/continuous-mode.md` is read by `tests/test_continuous_mode_contract.py`, `tests/test_toolkit_repair_contract.py` and `tests/test_foreign_repo_gate.py`. All three join IMPL-1's and IMPL-2's Scope, and only the first is expected to change. `tests/test_lifecycle_path_census.py` and `tests/test_attempt_identity_census.py` join the same two Scopes. If a new Git read of a cycle-state path cannot go through `tools/lifecycle_paths.py`, or a new helper's name carries one of the identity census's words, it is classified there with its true reason. `_2` shards travel with their base modules. `tests/test_agy_delivery_e2e.py` parses a brief's fenced owned-paths list, which IMPL-3 keeps unchanged, so that module stays outside the Scope and is named in IMPL-3's Definition of Done.

Planner-derived requirements, each traced to the source or the specification and measured at `cabd91e7` with stand-in rows in the delivery-flow e2e fixture (no tracked file was changed):

- IMPL-2, the handed base: a non-final `close-round` hands over `prepare <guide> <next wave> <integration head>` as its `## Next command`. After a stage-table-only `--commit-index` commit, `prepare` at that base exited 2 with `WAVE_DRIVER_BASE: a reserved wave starts at HEAD …`. The specification's "a missing table, or a row the table's rules refuse, changes no outcome of `prepare` … `close-round`" therefore requires the end row to be written before the handover is rendered, with the handed base naming HEAD after it. `integration_head` keeps its meaning.
- IMPL-2, A-01: a stage-table-only commit between wave 1's `ok` close and wave 2's `prepare` left wave 2's reservation and the final `close-round` at `ok`. `test_full_flow` of `tests/test_delivery_flow_e2e_2.py`, with such a commit after each `ok` close, passed its whole chain: implementation report, `launch-verify`, `observe`, `resume`, `launch-outcome` and closing outcome. Gap readers count `docs/cycle-state/` as lifecycle (`round_evidence.LIFECYCLE_ROOTS`), and the integration boundary admits it (`worker_terminal_record.INTEGRATION_BOUNDARY`). IMPL-2 still proves it with the real rows.
- IMPL-1 and IMPL-2, one cell renderer: the run directory renders repository-relative in POSIX form when it lies inside the repository root, as the default `.plumbrule/tmp.noindex/waves/<run>` does, and as an absolute resolved path otherwise, as the e2e fixture's records root does. `n` is the number of `### Guide execution wave N` headings in the guide's last `## Execution plan` (`wave_driver.plan_section`), and the e2e fixture's guide reads 2.
- IMPL-3: `validate_writer_call` re-renders every writer brief from its launch call and refuses any byte difference. It derives `native_declaration` from `Path(brief).parent.parent`, so the report path must come from the same brief path in both renderings.

### Lineage and attempts

- OP-01, OP-02 (per-wave stage rows): the stage table, its forward-only order (`OP-33`) and its `Terminator` closing row (`docs/audits/operator-findings-20261219-1435-rs-run-state-readability.md#OP-04`, verified and closed in the RS round) converged. No card attempted a per-wave row. The RS round's hand stage-row commit `1f7d20d1` (source E-09) was coordinator work, not a card. Zero attempted cycles.
- OP-03, OP-04 (per-agent report file): `docs/cycle-state/worker-reports/` held committed worker reports from a retired mechanism (last written `04bc42b2`, 2026-09-07; v174 priced and kept it). No card attempted a run-directory report file. Zero attempted cycles.
- No paperwork run: the intake, v174, the specification and the source are this cycle's own intake. Neither Step 1 gate fires, and no ratification is pending.
- Context budget, measured with the `CLAUDE.md` one-liner: `references/continuous-mode.md` reaches the delivery family (`(176677, 'delivery')`). `tools/wave_driver.py`, `tools/round_close.py`, `tools/inner_redispatch.py` and `tools/workflow_codex.py` reach no family. Any byte change to `references/continuous-mode.md` moves recorded context figures, so the integration writer re-records them once (`impl-guide/SKILL.md` Step 4).
- Whole-tree baseline, measured for this guide: `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `cabd91e7c737d937b35bcb74323043ef017e8281` ran 7,517 tests across 196 modules, exit 0, with an empty `Failing records:` set and a clean lane (`LANE modules=11 differential=0`), on a clean worktree. The figure sizes the run only; report the new count, command, commit, exit status and failing records separately.

### Boundaries for every card

Work only in `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpvejufv0b/rw` on `claude/rw-run-wave-readability-20261219`. Claude writers and the verifier launch only through `tools/wave_driver.py prepare` and the Workflow tool. Run every toolkit tool and gate through `tools/plumbrule-env`. No merge to `main`, release, tag, push, `./install.sh`, `version.txt` or `CHANGELOG.md` change; the operator's minor release class (source E-01) belongs to the separate release act. No consumer repository and no operator status line is touched.

Add no new store, status file, column, status word, CLI flag or spec field. `execution_budget.dispatch` and `--run-id` stay two names. Committed rows are never rewritten. `reports/` is never read by `collect`, `close-round`, readiness or verification. Keep every existing refusal message byte-identical; add no `raise`, or end any new one with a `next_step(...)` tail (`tests.test_refusal_route_census`). Read a dispatch from a request through `attempt_identity.record_value`. Name a new helper without the identity census's words (`attempt`, `dispatch`, `reservation`, `reserved`, `successor`, `superseded`), or classify it in `tests/test_attempt_identity_census.py`. New tests assert exit statuses, written bytes, commit path sets, extracted cells and routes `refusal_route.untail` reads, never English prose (`ProseAssertionSubjectTests`). No test, assertion or coverage floor is weakened; a pinned expectation the change moves, such as the run-directory listing, is rewritten to the new value. Orchestration code stays at or below 4,420,000 B (`python3 tools/skill_payload_budget.py`; 4,388,201 B at base), and no card edits a `SKILL.md`.

## Cards

### IMPL-1: Write the wave-start stage row inside the reservation commit

**Source:** `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-01`
**Severity/Priority:** low
**Workstream:** A — wave stage rows and writer report file
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,517 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `cabd91e7c737d937b35bcb74323043ef017e8281`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

`prepare` reserves a cycle guide's wave through `inner_redispatch.admit(reserve=True)`. Its `_commit_reservation` commits the ledger alone through `lifecycle_gate_dispatch.admitted_commit`, and `test_a_reservation_is_one_commit_of_the_record_alone` pins that. The guide's stage row does not move (source E-07, E-13). `STAGE_STATUS_SHAPE` admits exactly `**owed**`, `**in flight**` and one `` done — `path` ``. `_stage_rank` gives `**in flight**` rank 1, and `stage_row` refuses every move between two cells of equal rank (E-06). `observe` re-validates the latest cells through `_closing_stage_row`. That function already finds the table `ledger_init` paired with a ledger: the same name with `-ledger-` replaced by `-stages-`, carrying the same `**Cycle plan:**`. It also reads the guide's latest status cells. `prepare`'s retry of an unspent reservation (`_unspent_reservation`) calls no `admit`. Hunt dispatches and `inner_redispatch.py --reserve` reserve through `admit` without `prepare`.

#### Reading at guide time

`docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-01` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tests import test_delivery_flow_e2e as E;from tools import round_close as R;T=E.DeliveryFlowFixture;T.setUpClass();t=T('setUp');t.setUp();L=t.root/t.ledger;S=L.with_name(L.name.replace('-ledger-','-stages-'));z=lambda:[r for _,r in R._register_rows(S.read_text().splitlines(),R.STAGE_HEADER,step='x')[2] if r[0].strip(chr(96))==t.guide][-1][1];t.prepare('rw','rw-run-1',wave=1);c=S.relative_to(t.root).as_posix() in E.git(t.root,'show','--format=','--name-only','HEAD').splitlines();a=z();t.writer_commits('rw-run-1');t.close_round('rw','rw-run-1',1);b=z();t.doCleanups();T.doClassCleanups();T.tearDownClass();print({'stage_table_in_reservation_commit':c,'impl_after_prepare':a,'impl_after_close':b})"` — from the repository root; an exact structural reading (the stage table parsed by `round_close._register_rows`, the commit's paths by `git show --name-only`); the same command serves OP-02

Value at emission: `{'stage_table_in_reservation_commit': False, 'impl_after_prepare': '**owed**', 'impl_after_close': '**owed**'}` at `6beaaa4a`; target: `stage_table_in_reservation_commit` `True` and `impl_after_prepare` an `**in flight** — wave 1 of 2 launched …` cell naming dispatch `rw-run-1` and the run directory

Planning replay at `cabd91e7`, through `prepare` in `tools/wave_driver.py`, `admit` in `tools/inner_redispatch.py` and the stage-table reader in `tools/round_close.py`, printed `{'stage_table_in_reservation_commit': False, 'impl_after_prepare': '**owed**', 'impl_after_close': '**owed**'}` and exited 0.

#### What to do

1. In `tools/round_close.py`, widen `STAGE_STATUS_SHAPE` to admit, besides its three shapes, exactly ``**in flight** — wave <k> of <n> <launched|collected> · dispatch `<dispatch>` · run `<run directory>` ``, with `k` and `n` positive decimal integers. It is one shape for all three status columns, and it adds no status word and no column. Beside it, add one renderer that builds this cell from the wave, the wave count, `launched` or `collected`, the dispatch, the run directory and the repository root. The run directory renders repository-relative in POSIX form inside the root and as an absolute resolved path outside it. IMPL-2 reuses the renderer.
2. In the same file, let `_stage_rank` read every in-flight form as rank 1. Let `stage_row` admit a move from one in-flight cell to a different one. Owed → in flight → done stays one-way, a `done` cell never moves back to any in-flight cell, and the R3 report-reuse rule keeps its behaviour.
3. Extract from `_closing_stage_row` one helper that returns a ledger's paired stage table and the guide's latest status cells, or the reason there is none. `_closing_stage_row` keeps its behaviour, its foreign-plan refusal included. The new callers take a skip reason instead: no paired table, a table naming another Cycle plan, or a table whose working bytes differ from HEAD.
4. In `tools/inner_redispatch.py`, give `admit` one optional input carrying the rendered start cell. Only `prepare` passes it, while `--reserve`, hunt and `tools/codex_wave.py` never do. Inside the existing `reserve` block, after the staged-paths check, append the guide's row through `round_close.stage_row` when a clean paired table exists. The row's `impl` cell is that cell, its other status cells are the guide's latest, and its terminator is `none`. Commit ledger and table together in the one reservation commit: `_commit_reservation` declares both paths and reads both committed blobs back. Otherwise the table keeps its bytes and the commit holds the ledger alone, and `admit`'s result names the skipped row and its reason. That happens when there is no table, the table is foreign or dirty, or `stage_row` refuses the row, which includes an `impl` already `` done — `<report>` `` (operator answer B). A refused reservation commit restores both files to their committed bytes and unstages them, as the ledger is today. The commit message keeps its form.
5. In `tools/wave_driver.py` `prepare`, compute `n` from the guide's execution plan (`plan_section`). Render the launched cell from the wave, `n`, the request's dispatch and `records_root / run_id`, and pass it to `admit`. Add `admit`'s stage-row result, written or skipped with its reason, to `prepare`'s JSON as one member. The unspent-reservation retry writes nothing new, and a standalone guide (`required: False`) writes no row.
6. In `references/continuous-mode.md`, state in R3's `stage-row` paragraph and in the stage-table record row that `prepare`'s reservation commit appends the launched row. Name the suffix, the in-flight → in-flight move and the skip once `impl` is `done`. Keep it to the fewest words that state the rule.
7. Cover it in `tests/test_round_close.py` (shape, rank, moves, renderer), `tests/test_inner_redispatch.py` (commit composition, skips, CLI reservations) and `tests/test_wave_driver.py` or `tests/test_delivery_flow_e2e.py` (`prepare` JSON, retry, later round). Extend `test_a_reservation_is_one_commit_of_the_record_alone` so it names the stage table: with a paired table the commit holds exactly the ledger and the table, without one exactly the ledger.

Reuse: `stage_row`, `append_row`, `_register_rows`, `_table_columns`, `_package_field`, `canonical_ref`, `_closing_stage_row`, `_commit_reservation`, `lifecycle_gate_dispatch.admitted_commit`, `attempt_identity.record_value`, `plan_section` and `_unspent_reservation` exist. A search for another stage-table writer in `tools/` finds none besides `stage_row`.

#### Scope

- Files: `tools/round_close.py`, `tools/inner_redispatch.py`, `tools/wave_driver.py`, `references/continuous-mode.md`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_inner_redispatch.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_continuous_mode_contract.py`, `tests/test_toolkit_repair_contract.py`, `tests/test_foreign_repo_gate.py`, `tests/test_lifecycle_path_census.py`, `tests/test_attempt_identity_census.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import sys;sys.path.insert(0,'.');from tests import test_delivery_flow_e2e as E;from tools import round_close as R;T=E.DeliveryFlowFixture;T.setUpClass();t=T('setUp');t.setUp();L=t.root/t.ledger;S=L.with_name(L.name.replace('-ledger-','-stages-'));z=lambda:[r for _,r in R._register_rows(S.read_text().splitlines(),R.STAGE_HEADER,step='x')[2] if r[0].strip(chr(96))==t.guide][-1][1];t.prepare('rw','rw-run-1',wave=1);c=S.relative_to(t.root).as_posix() in E.git(t.root,'show','--format=','--name-only','HEAD').splitlines();a=z();t.writer_commits('rw-run-1');t.close_round('rw','rw-run-1',1);b=z();t.doCleanups();T.doClassCleanups();T.tearDownClass();print({'stage_table_in_reservation_commit':c,'impl_after_prepare':a,'impl_after_close':b})"` prints `stage_table_in_reservation_commit` `True` and an `impl_after_prepare` cell equal to ``**in flight** — wave 1 of 2 launched · dispatch `rw-run-1` · run `<fixture records root>/rw-run-1` ``, with the run directory absolute because the fixture's records root lies outside its repository.
- [ ] judgment: `STAGE_STATUS_SHAPE` declares its `Supported shapes`, each pinned by a positive test: `**owed**`, `**in flight**`, `` done — `<path>` ``, and ``**in flight** — wave <k> of <n> launched · dispatch `<dispatch>` · run `<run>` `` with its `collected` twin. Its `Out-of-scope shapes`, each pinned by a negative test, are `wave 0`, a missing `dispatch` or `run` part, a state other than `launched` or `collected`, text after the `run` part, a suffix on `**owed**` or on a `done` cell, and a narrative cell. `round_close.py stage-row` writes a suffixed cell, and `observe` with a terminator closes a guide whose latest `impl` is suffixed.
- [ ] judgment: `stage_row` appends a move from `**in flight**` to a suffixed cell, from `launched` to `collected` and from wave 1 to wave 2. It refuses `done` → any in-flight cell, and the existing R3 report-reuse refusals keep their bytes and routes.
- [ ] judgment: With a paired clean table, the reservation commit's `git show --name-only` lists exactly the ledger and the table. With no paired table, a table naming another Cycle plan, a table with uncommitted bytes, or a guide whose latest `impl` is `done` (operator answer B), it lists exactly the ledger, and `prepare`'s JSON names the skipped row and its reason. In every case `prepare`'s exit status, run directory and launch artifacts match the same run without a table.
- [ ] judgment: A retried `prepare` that reuses its unspent reservation leaves HEAD and the table byte-identical. An `inner_redispatch.py --reserve` or hunt reservation over a paired ledger commits the ledger alone. A refused reservation commit leaves both files equal to HEAD and the index empty.
- [ ] judgment: `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_inner_redispatch`, `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_delivery_flow_e2e` to `tests.test_delivery_flow_e2e_6`, `tests.test_continuous_mode_contract`, `tests.test_toolkit_repair_contract`, `tests.test_foreign_repo_gate`, `tests.test_lifecycle_path_census`, `tests.test_attempt_identity_census`, `tests.test_refusal_route_census`, `tests.test_budget_replay_census`, `tests.test_admission_parity_census` and `tests.test_codex_wave` pass. `tests.test_skill_behaviour` passes after the integration writer's re-record. The live corpus checks in `tests.test_gate_reader_scope_contract`, `tests.test_review_cycle_change_brief_contract` and `tests.test_lightweight_contract` pass, and the complete local block passes at integration.

#### Edge cases

- A guide with no row in a paired table gets a start row whose `impl-verify` and `outcome-review` are `**owed**`, so a target-IV replan guide's first wave is visible too.
- A run directory or dispatch whose characters `stage_row` refuses, such as a raw `|` or a backtick, skips the row with that reason, and the reservation still commits the ledger alone.
- A one-wave guide renders `wave 1 of 1`. A wave number greater than the plan's count is never written, because `prepare` refuses a wave the plan lacks before it reserves.
- A repair-kind `prepare` of the same guide after `impl` reads `done` skips the row with the operator answer B reason, and the R3 one-way order is unchanged.

#### Test scenarios

- **Unit:** the renderer gives the relative form for a run under the root and the absolute form outside it. The shape admits both states and refuses each malformed variant listed above. `stage_row` appends in flight → in flight and refuses done → in flight.
- **Integration:** a paired-ledger `admit` with the start cell commits two paths, `admit` without the cell commits one, and a patched `admitted_commit` refusal restores both files. The delivery-flow fixture's `prepare` of wave 1 prints the launched cell in its JSON and in the table.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2

### IMPL-2: Write the wave-end stage row as close-round's last act

**Source:** `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02`
**Severity/Priority:** low
**Workstream:** A — wave stage rows and writer report file
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,517 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `cabd91e7c737d937b35bcb74323043ef017e8281`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

After `close-round` for wave 1 of 2 exits `ok`, the guide's `impl` cell still reads `**owed**` (source E-13). An uncommitted row would not help. The staged-role plan refuses unstaged paths, and `integrate`, the only step that admits pending register rows, runs before `collect` (E-08). The RS round's hand stage-row commit cost verifier gate reuse (E-09). `close_round` derives its status from its steps, and the CLI exits 0 only for `ok` with no `refusal`. A non-final close's `## Next command` hands over `prepare <guide> <next wave> <integration head>`. The planning probe measured that this base is refused once any commit lands after the integration head (triage notes). The run's launch calls carry its execution budget, which `inner_redispatch.calls_budget` reads: the ledger in `record` and the dispatch.

#### Reading at guide time

`docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02` — Read how: `python3 -c "import sys;sys.path.insert(0,'.');from tests import test_delivery_flow_e2e as E;from tools import round_close as R;T=E.DeliveryFlowFixture;T.setUpClass();t=T('setUp');t.setUp();L=t.root/t.ledger;S=L.with_name(L.name.replace('-ledger-','-stages-'));z=lambda:[r for _,r in R._register_rows(S.read_text().splitlines(),R.STAGE_HEADER,step='x')[2] if r[0].strip(chr(96))==t.guide][-1][1];t.prepare('rw','rw-run-1',wave=1);c=S.relative_to(t.root).as_posix() in E.git(t.root,'show','--format=','--name-only','HEAD').splitlines();a=z();t.writer_commits('rw-run-1');t.close_round('rw','rw-run-1',1);b=z();t.doCleanups();T.doClassCleanups();T.tearDownClass();print({'stage_table_in_reservation_commit':c,'impl_after_prepare':a,'impl_after_close':b})"` — from the repository root; an exact structural reading, as for OP-01

Value at emission: `{'stage_table_in_reservation_commit': False, 'impl_after_prepare': '**owed**', 'impl_after_close': '**owed**'}` at `6beaaa4a`; target: `impl_after_close` an `**in flight** — wave 1 of 2 collected …` cell naming dispatch `rw-run-1` and the run directory

Planning replay at `cabd91e7` of `close-round` in `tools/wave_driver.py` printed `{'stage_table_in_reservation_commit': False, 'impl_after_prepare': '**owed**', 'impl_after_close': '**owed**'}` and exited 0.

#### What to do

1. In `tools/wave_driver.py` `close_round`, add the end row once the close's status is final, environment refusals included, and reads `ok`. It comes before the next command, the handover and the close-round record are written. Read the ledger and the dispatch from the run's launch calls (`inner_redispatch.calls_budget`, `attempt_identity.record_value`). Render the `collected` cell with IMPL-1's renderer from the wave, the same `n`, the dispatch and `records_root / run_id`. Append the guide's row with its latest `impl-verify` and `outcome-review` through IMPL-1's paired-table helper and `round_close.stage_row`. It is not a `CLOSE_STEPS` member and takes no `--skip`.
2. When the row was appended, commit the stage table alone through `lifecycle_gate_dispatch.admitted_commit` with the table as the one declared path, the `--commit-index` route `_commit_reservation` uses, under a docs-only message naming the guide and the wave. A row equal to the guide's latest, as on a resumed or repeated close, is reported done and commits nothing.
3. The table keeps or regains its committed bytes and the index stays empty in these cases: no paired table, a foreign or dirty table, a staged index, a refused row (an `impl` already `done` included) and a refused commit. The close's status and exit code are unchanged, and only one `stage_row` member of the JSON names the skip and its reason. A close that is not `ok` writes no row.
4. A non-final close's handed `prepare` names HEAD after this act as its base: the end-row commit when one was made, the integration head otherwise. `integration_head`, the collections, the step records, the gate records and the final close's `launch-verify --integration-base` keep the integration head.
5. Add `stage_row` to `close-round`'s JSON for every close: the committed row and its commit, or the skip and its reason.
6. In `references/continuous-mode.md`, state in R3's `stage-row` paragraph that `close-round`'s last act appends the collected row in one docs-only commit of the table. `tools/lifecycle_gate_dispatch.py` needs no edit.
7. Cover it in `tests/test_wave_driver.py` or `tests/test_wave_driver_2.py` for the end row, the resumed close, a patched `admitted_commit` refusal and a non-`ok` close. Cover it in `tests/test_delivery_flow_e2e.py` or `tests/test_delivery_flow_e2e_2.py` for a two-wave chain whose two end rows are committed while the final close exits `ok` (A-01), and for the handed base.

Reuse: IMPL-1's renderer and paired-table helper, `stage_row`, `inner_redispatch.calls_budget`, `attempt_identity.record_value`, `lifecycle_gate_dispatch.admitted_commit` and `plan_section` exist. A search for a second commit route in `close_round`'s tail finds none.

#### Scope

- Files: `tools/wave_driver.py`, `tools/round_close.py`, `tools/lifecycle_gate_dispatch.py`, `references/continuous-mode.md`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_continuous_mode_contract.py`, `tests/test_toolkit_repair_contract.py`, `tests/test_foreign_repo_gate.py`, `tests/test_lifecycle_path_census.py`, `tests/test_attempt_identity_census.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import sys;sys.path.insert(0,'.');from tests import test_delivery_flow_e2e as E;from tools import round_close as R;T=E.DeliveryFlowFixture;T.setUpClass();t=T('setUp');t.setUp();L=t.root/t.ledger;S=L.with_name(L.name.replace('-ledger-','-stages-'));z=lambda:[r for _,r in R._register_rows(S.read_text().splitlines(),R.STAGE_HEADER,step='x')[2] if r[0].strip(chr(96))==t.guide][-1][1];t.prepare('rw','rw-run-1',wave=1);c=S.relative_to(t.root).as_posix() in E.git(t.root,'show','--format=','--name-only','HEAD').splitlines();a=z();t.writer_commits('rw-run-1');t.close_round('rw','rw-run-1',1);b=z();t.doCleanups();T.doClassCleanups();T.tearDownClass();print({'stage_table_in_reservation_commit':c,'impl_after_prepare':a,'impl_after_close':b})"` prints an `impl_after_close` cell equal to ``**in flight** — wave 1 of 2 collected · dispatch `rw-run-1` · run `<fixture records root>/rw-run-1` ``.
- [ ] judgment: On the delivery-flow fixture's two-wave chain, each `ok` close adds exactly one commit whose `git show --name-only` lists only the stage table. Read alone, the table shows wave 1 launched, wave 1 collected, wave 2 launched and wave 2 collected in that order, and the final close exits `ok` (A-01).
- [ ] judgment: The `prepare` command a non-final close hands over names HEAD after the close as its base, and `prepare` at that base exits 0. `integration_head` equals the integration commit, and the final close's `launch-verify` command keeps it as `--integration-base`.
- [ ] judgment: A repeated close of the same wave adds no commit and reports the row done. A patched `admitted_commit` refusal leaves the table equal to HEAD, the index empty and the status `ok`, and the JSON names the skip. With no paired table, or with `impl` already `done`, the close is `ok`, the table is byte-identical and the skip is named. A `failed` or `blocked` close writes nothing.
- [ ] judgment: `tools/lifecycle_gate_dispatch.py` is byte-unchanged, and `close-round` gains no `--skip` step, CLI flag or `CLOSE_STEPS` member.
- [ ] judgment: `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_round_close`, `tests.test_round_close_2`, `tests.test_delivery_flow_e2e` to `tests.test_delivery_flow_e2e_6`, `tests.test_with_run_chain_e2e`, `tests.test_wave_close_reach_chain_e2e`, `tests.test_admission_parity_e2e` to `tests.test_admission_parity_e2e_6`, `tests.test_consumer_chain_e2e` and its shards, `tests.test_gap_census`, `tests.test_publication_census`, `tests.test_lifecycle_path_census`, `tests.test_attempt_identity_census`, `tests.test_continuous_mode_contract`, `tests.test_toolkit_repair_contract` and `tests.test_foreign_repo_gate` pass. `tests.test_skill_behaviour` passes after the integration writer's re-record, and the complete local block passes at integration.

#### Edge cases

- The final wave's end row lands after the integration head and before the implementation report. The verifier's gate reuse is no worse than today's hand row (source E-09), and the post-close sequence's `launch-verify --integration-base` keeps the integration head.
- A wave closed in several `close-round` passes, an integration repair re-run included, commits one end row on the first `ok` pass and none after it.
- A delegated Codex wave and an agy wave close through the same `close_round` and get the same row.

#### Test scenarios

- **Unit:** an `ok` close over a paired ledger appends one `collected` row and makes one single-path commit. The same close again commits nothing. A patched commit refusal restores the table bytes, and a `failed` close leaves the table untouched.
- **Integration:** the two-wave delivery-flow chain reads launched → collected → launched → collected from the table alone, its final close is `ok`, and `prepare` at the handed base succeeds.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: nothing

### IMPL-3: Give each Claude writer its own report file in the run directory

**Source:** `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-03`
**Severity/Priority:** low
**Workstream:** A — wave stage rows and writer report file
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,517 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `cabd91e7c737d937b35bcb74323043ef017e8281`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

A Claude Workflow writer's final report exists only as its Workflow return, and the orchestrator receives the returns only when the whole `parallel()` resolves (source E-10). `prepare` creates `briefs/`, `records/` and `worktrees/` but no `reports/` (E-10, E-14). `render_brief` writes `## Return this workstream report` and `## Files you own — create or modify NOTHING else`. A delegated Codex executor's brief goes through `workflow_codex.executor_text` when `executor_runtime` is `codex`. `validate_writer_call` re-renders each brief from its call and refuses any byte difference. It derives `native_declaration` from `Path(brief).parent.parent`. `test_the_run_directory_carries_the_calls_the_resolution_and_the_script` pins the run directory's listing, and `tests/test_agy_delivery_e2e.py` parses the fenced owned-paths list. The run root is excluded from Git (E-12), and no tool reads a run's `reports/`.

#### Reading at guide time

`docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-03` — Read how: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tests import test_wave_driver as F;g=F.GitFixture('setUp');g.setUp();d=P.Path(g.prepare()['launch_input']).parent;b=(d/'briefs'/'agent1-workstream-A.brief.txt').read_text();o=str(d/'reports'/'agent1-workstream-A.md');v={'reports_dir':(d/'reports').is_dir(),'brief_lacks_own_report_path':o not in b};g.doCleanups();print(v)"` — from the repository root; proxy: the absence of the substring `<run_dir>/reports/agent1-workstream-A.md` from Agent 1's brief stands in for the absence of the brief's write-your-report instruction (`brief_lacks_own_report_path`), while `reports_dir` is an exact reading; negative control: the same command with `b=o;` inserted before `v=`, a stand-in brief that names Agent 1's own report path and so must not read as lacking it → {'reports_dir': False, 'brief_lacks_own_report_path': False}; unreached: {reports_dir}

Value at emission: `{'reports_dir': False, 'brief_lacks_own_report_path': True}` at `6beaaa4a`; target: `{'reports_dir': True, 'brief_lacks_own_report_path': False}`

Planning replay at `cabd91e7` of `prepare` and `render_brief` in `tools/wave_driver.py` printed `{'reports_dir': False, 'brief_lacks_own_report_path': True}`. The declared negative control printed `{'reports_dir': False, 'brief_lacks_own_report_path': False}`, and both exited 0.

#### What to do

1. In `tools/wave_driver.py` `prepare`, create `<run_dir>/reports/` beside `briefs/` and `records/`.
2. In `render_brief`'s `## Return this workstream report`, add one line to every brief whose `executor_runtime` is not `codex`. It tells the writer to write that same report verbatim to the absolute `<run_dir>/reports/<slug>.md` before returning, and to skip the write and return anyway if it is refused. `<slug>` is the brief's own `agent{n}-workstream-{ws}`, as in `briefs/` and `records/`. Derive the path from the brief path both renderers receive, as `validate_writer_call` already derives `native_declaration`, so its re-render stays byte-identical to the written brief.
3. In `## Files you own — create or modify NOTHING else`, name that one file as the only exception. Put it after the fenced list, so the list and every parser of it read the same paths.
4. Leave both lines out of the delegated Codex executor's brief. Agy writers share `render_brief` and get the same line (source A-03), with no separate acceptance claimed.
5. Keep the file non-authoritative. `collect`, `close-round`, readiness and verification never read `reports/`, and its absence, partial content or differing content changes no record, gate or verdict.
6. Cover it in `tests/test_wave_driver.py`. In a two-agent wave, extract each brief's report path and compare it with that agent's own path by `assertEqual`. A delegated Codex brief names no `reports/` path. `validate_writer_call` admits every call `prepare` wrote. The run-directory listing gains `reports`. A close-round over a run whose `reports/` holds a planted unrelated file, or was deleted, returns the same status and collection as the untouched run.

Reuse: `_agent_slug`, `brief_instruction`, `validate_writer_call`'s `Path(brief).parent.parent` derivation and `executor_text` exist. A search for a reader of a run's `reports/` in `tools/` finds none.

#### Scope

- Files: `tools/wave_driver.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tests import test_wave_driver as F;g=F.GitFixture('setUp');g.setUp();d=P.Path(g.prepare()['launch_input']).parent;b=(d/'briefs'/'agent1-workstream-A.brief.txt').read_text();o=str(d/'reports'/'agent1-workstream-A.md');v={'reports_dir':(d/'reports').is_dir(),'brief_lacks_own_report_path':o not in b};g.doCleanups();print(v)"` prints `{'reports_dir': True, 'brief_lacks_own_report_path': False}`.
- [ ] judgment: In a two-agent wave, the report path extracted from each Claude brief equals `<run_dir>/reports/<its own slug>.md`, and no brief names another agent's path. A delegated Codex executor's brief names no path under `reports/`.
- [ ] judgment: `validate_writer_call` admits every writer call `prepare` wrote, Claude and delegated Codex alike. The fenced owned-paths list is byte-identical to the base's, and `tests.test_agy_delivery_e2e` and `tests.test_agy_delivery_e2e_2` pass.
- [ ] judgment: `close-round` over a run with a planted `reports/agent1-workstream-A.md` of unrelated bytes, and over a run without `reports/`, returns the same status, steps and `collect.json` as the untouched run. A search of `tools/` for a read of `reports/` finds only `prepare`'s creation.
- [ ] judgment: `tests.test_wave_driver`, `tests.test_wave_driver_2`, `tests.test_codex_wave`, `tests.test_codex_native_flow`, `tests.test_launch_preconditions`, `tests.test_integrator_brief_rows` and `tests.test_skill_behaviour` pass, and the complete local block passes at integration.

#### Edge cases

- A writer whose harness refuses a write outside its worktree follows the brief's skip clause and still returns its report. A missing file blocks nothing (source A-02).
- A brief re-rendered by `validate_writer_call` from the absolute brief path names the same report path `prepare` wrote, so a call is never refused for this line.
- Whether a live Claude writer actually lands its file is not testable in this round, because no fixture launches a real Workflow writer. The first live Claude wave after release validates it with `ls <run_dir>/reports` (source A-02).

#### Test scenarios

- **Unit:** `render_brief` for a Claude agent carries exactly one report path, its own. For `executor_runtime="codex"` it carries none.
- **Integration:** `prepare` on the two-agent fixture creates `reports/`, writes two briefs naming their own paths, and passes `validate_writer_call` for both calls.

#### Dependencies

- Blocked by: none
- Blocks: nothing

### IMPL-4: Copy each delegated Codex executor's published report into the run directory

**Source:** `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-04`
**Severity/Priority:** low
**Workstream:** B — delegated report copy
**Wave:** 1
**Reasoning tier:** standard
**Critical business path:** none — `docs/plumbrule/critical-paths.md` declares no running application
**Test baseline:** 7,517 tests across 196 modules, `tools/plumbrule-env python3 tools/concurrent_test_run.py` at `cabd91e7c737d937b35bcb74323043ef017e8281`, exit 0, empty `Failing records:`. Timings unmeasured.

#### Context

The detached wrapper `workflow_codex.run` publishes `<run_dir>/codex-<workstream>.out` and then its digest `.done` as soon as the executor ends. Two other paths publish an `.out`: `run_wave`'s branch for a wrapper that has gone, and `rebind`, which republishes a successful executor's `.out` after a binding failure (source E-11). The spec's `record` is `<run_dir>/records/<slug>.jsonl`, so its stem is the agent slug the run's `briefs/` and `records/` use. `brief_source` carries no slug (C-02). The sandboxed executor must not write outside its worktree (C-01, v174).

#### Reading at guide time

`docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-04` — Read how: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tests import test_workflow_codex as C;t=C.WorkflowCodexTests('setUp');t.setUp();(p,s),*_=t.started_specs();w=t.wrapper(p,s['interpreter']);o=P.Path(s['prefix']+'.out');f=p.parent/'reports'/(P.Path(s['record']).stem+'.md');v={'wrapper_exit':w.returncode,'out_published':o.is_file(),'report_copy':('equal' if f.read_bytes()==o.read_bytes() else 'differs') if f.is_file() else 'absent'};t.doCleanups();print(v)"` — from the repository root; an exact structural reading (file existence and byte equality)

Value at emission: `{'wrapper_exit': 0, 'out_published': True, 'report_copy': 'absent'}` at `6beaaa4a`; target: `report_copy` `equal`, with `wrapper_exit` `0` and `out_published` `True` unchanged

Planning replay at `cabd91e7` of the wrapper in `tools/workflow_codex.py` printed `{'wrapper_exit': 0, 'out_published': True, 'report_copy': 'absent'}` and exited 0.

#### What to do

1. In `tools/workflow_codex.py`, add one helper that copies a published `<prefix>.out` byte for byte to `<run_dir>/reports/<slug>.md`. `<run_dir>` is the directory of the spec and `.out`, and `<slug>` is the stem of the spec's `record` path. The helper creates `reports/` when it is absent and ignores every copy error, a spec without a usable `record` included. Nothing reads its result.
2. Call it right after `.done` is published in `run`, in `run_wave`'s gone-wrapper branch and in `rebind` after the rebound `.done`, so the copy always equals the latest published `.out`.
3. Leave the wrapper's exit status, its printed `_published` text and the `.out`/`.done` receipt unchanged by every copy outcome. The executor never writes there, no spec field is added, and `.out` is never parsed for the copy.
4. Cover it in `tests/test_workflow_codex.py`: the OP-04 reading, a copy failure, the gone-wrapper branch, `rebind`, and a second workstream's slug.

Reuse: `_publish`, `read_spec`, `completion_prefix` and the spec's `record` field exist. A search for an existing reports copy in `tools/` finds none.

#### Scope

- Files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py`
- New files: none
- Dependencies: none added

#### Definition of Done

- [ ] reading: `python3 -c "import sys,pathlib as P;sys.path.insert(0,'.');from tests import test_workflow_codex as C;t=C.WorkflowCodexTests('setUp');t.setUp();(p,s),*_=t.started_specs();w=t.wrapper(p,s['interpreter']);o=P.Path(s['prefix']+'.out');f=p.parent/'reports'/(P.Path(s['record']).stem+'.md');v={'wrapper_exit':w.returncode,'out_published':o.is_file(),'report_copy':('equal' if f.read_bytes()==o.read_bytes() else 'differs') if f.is_file() else 'absent'};t.doCleanups();print(v)"` prints `report_copy` `equal`, with `wrapper_exit` `0` and `out_published` `True`.
- [ ] judgment: With `reports` made a regular file, or unwritable, the wrapper's exit status, stdout, `.out` bytes and `.done` bytes equal those of the same run without the obstruction, and no exception escapes.
- [ ] judgment: `run-wave` publishing a not-completed `.out` for a gone wrapper leaves a `reports/<slug>.md` equal to it. After `rebind`, the copy equals the rebound `.out`, not the first attempt's. A spec whose `record` stem is `agent2-workstream-B` copies to `reports/agent2-workstream-B.md`.
- [ ] judgment: `tests.test_workflow_codex`, `tests.test_workflow_codex_reports`, `tests.test_direct_runner_e2e`, `tests.test_delegated_pipeline_integrity`, `tests.test_delegated_record_census` and `tests.test_lifecycle_path_census` pass, and the complete local block passes at integration.

#### Edge cases

- A wrapper that fails before reading its spec still publishes its receipt and makes no copy, because no `record` names the slug.
- The `status`, `threads` and `wait` commands never copy, so their read-only listings of the run directory stay equal before and after.

#### Test scenarios

- **Unit:** the copy helper on a spec with a valid `record` writes the `.out` bytes. On an obstructed `reports` it returns without raising and leaves no `.partial` file.
- **Integration:** the real wrapper through `tools/workflow_codex.sh` ends an executor, and the OP-04 reading prints `equal`.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|-----------|----------|---------|
| One wave cell renderer beside `STAGE_STATUS_SHAPE`, and one paired-stage-table helper extracted from `_closing_stage_row` | IMPL-1 | `tools/round_close.py` | IMPL-1, IMPL-2, `observe` |

IMPL-1 runs before IMPL-2 inside Agent 1.

## Execution plan

**Internal redispatch limit:** 1

Resolve runtime and workspace mode per `references/runtime-execution.md`. Writers and the verifier launch only through `tools/wave_driver.py prepare` and the Workflow tool, with explicit per-agent model and effort. Compose by ownership and dependencies first; tier is a per-agent property and splits no wave. The two agents run in parallel, so each needs an isolated workspace. Each writer edits only its listed paths, runs its targeted checks and reports without committing; the coordinator owns integration and commits. All waves stay inside this guide's initial `/start-impl` attempt and do not consume `delivery_round`. That attempt's fresh verification completes one round, and a dirty exact repair starts the next. No agent line carries a tier range.

### Guide execution wave 1 (parallel)

- Relation forced by: file ownership — IMPL-1, IMPL-2 and IMPL-3 all edit `tools/wave_driver.py`, and IMPL-1 and IMPL-2 also share `tools/round_close.py`, `references/continuous-mode.md` and their tests, so Agent 1 runs them in the order IMPL-1, IMPL-2, IMPL-3. Dependency: IMPL-1 blocks IMPL-2, whose end row uses IMPL-1's renderer, shape and in-flight move. No card records a measurement over another card's bytes. No card extends a sibling-created artifact or depends on a removal. The one recorded value a card moves is the context figures that `references/continuous-mode.md` changes, which the integration writer re-records once. Agent 1 is the long pole with seventeen owned paths. Agent 2's two paths are disjoint from Agent 1's. IMPL-3's Codex brief carries no report line, IMPL-4 copies the Codex report, and the four acceptance claims hold together.
- **Agent 1 — Workstream A: wave stage rows and writer report file** — IMPL-1, IMPL-2, IMPL-3 — files: `tools/round_close.py`, `tools/inner_redispatch.py`, `tools/wave_driver.py`, `tools/lifecycle_gate_dispatch.py`, `references/continuous-mode.md`, `tests/test_round_close.py`, `tests/test_round_close_2.py`, `tests/test_inner_redispatch.py`, `tests/test_wave_driver.py`, `tests/test_wave_driver_2.py`, `tests/test_delivery_flow_e2e.py`, `tests/test_delivery_flow_e2e_2.py`, `tests/test_continuous_mode_contract.py`, `tests/test_toolkit_repair_contract.py`, `tests/test_foreign_repo_gate.py`, `tests/test_lifecycle_path_census.py`, `tests/test_attempt_identity_census.py` — complexity: M — reasoning: standard
- **Agent 2 — Workstream B: delegated report copy** — IMPL-4 — files: `tools/workflow_codex.py`, `tests/test_workflow_codex.py` — complexity: S — reasoning: standard

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies | Target repository | Fast lane | Wave lane | Full lane |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 4 | M | standard | default | none | `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/tmpvejufv0b/rw` | `full — no shallower recall admission` | `full — no shallower recall admission` | `python3 tools/concurrent_test_run.py` |

The lanes follow `references/gate-depth.md` and the published local block; project commands need the ordinary invocation opt-in. The integration writer checks each writer's path ownership. It then re-records the context figures with `python3 <resolved-toolkit>/tools/context_budget_rerecord.py apply --advance-provenance` as its own commit, because a gated commit cannot both move mandatory-path bytes and pass `tests.test_skill_behaviour` (the `CLAUDE.md` gotcha). It reruns the four readings on the joined tree and requires their targets, then runs the full published local block in `CLAUDE.md` once: coverage floors, lossless check, payload budget with orchestration code at or below 4,420,000 B and no headroom warning, formatting, lint, typing and shell checks. Require every stage green, no test-count drop from 7,517 and no weakened assertion. This round's own `close-round` loads `tools/wave_driver.py` before it integrates the writers, so it runs the pre-change close and writes no end row. The new start and end rows first run on the next invocation, and this cycle's stage rows meanwhile continue by `round_close.py stage-row`.

After implementation evidence is committed, bind fresh same-HEAD host gate evidence before protected independent verification, following `references/full-measurements.md`. The independent owner exercises the real `prepare`, `close-round`, `stage-row`, `observe`, `inner_redispatch.py --reserve` and `workflow_codex.sh` routes with negative controls, and checks every business acceptance criterion. No fixture result proves a live Claude writer's report file (source A-02), a consumer repository or a release.

## Handoff

- Source: `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md`
- Scope: `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-01`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-02`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-03`, `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md#OP-04`
- State: `planned`
- Evidence: `uncommitted` at planning base `cabd91e7c737d937b35bcb74323043ef017e8281`. All four source readings reproduced their recorded values.
- Next: `/start-impl docs/impl-guides/rw-run-wave-readability-impl-guide-20261219-2315.md`
