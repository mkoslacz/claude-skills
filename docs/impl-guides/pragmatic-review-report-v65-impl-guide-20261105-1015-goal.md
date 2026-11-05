# Goal — 16.12.6: a reserved but never-launched native run is re-prepared at its own reservation commit, `claude_models.py refresh` names its wait before it sleeps, and `retain` reads a Workflow-tool resume into its own directory from the journal (pragmatic reviews v65 and v66)

**Toolkit version:** 16.12.4
**Generated:** 2026-11-05 10:48:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v65-impl-guide-20261105-1015-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v65-impl-guide-20261105-1015.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261105-1015.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v65.md`, `docs/audits/pragmatic-review-report-v66.md`

## Goal

16.12.6 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- `wave_driver.py prepare` re-prepares a reserved but never-launched native run under its own `--run-id`, at its own reservation commit. It renews the launch script's model evidence and spends nothing. A run holding launch evidence, a second run of the same dispatch, a renewal after a later commit and a delegated re-prepare still refuse.
- `tools/claude_models.py refresh` prints `CLAUDE_MODEL_REFRESH_WAIT: …` on stderr before it sleeps out the launch margin, and prints nothing when it does not wait.
- `wave_driver.py retain` reads a Workflow-tool resume into the same directory from its journal: a stage started again under the same `key` after its earlier start ended is that stage's next attempt, kept beside the starting record. This repository's own wave `c23-16125-w1` then retains under the shipped toolkit with no refusal.
- No consumer repository is read or changed by this delivery.

The roots, in order, are:
- `docs/audits/pragmatic-review-report-v65.md` (`CR-01`, `CR-02`);
- `docs/audits/pragmatic-review-report-v66.md` (`CR-01`).

`docs/audits/operator-decisions-20261105-1008-v65-v66-join-16126-and-iv01-landed.md#G-196` admits both reviews into this one 16.12.6 guide, all three findings carded, with the reviewer's proposals for v65's questions 1, 2 and 4. `#G-197` of the same register records the scratch-toolkit close of `c23-16125-w1`, whose run is this cycle's live input. Both rest on the standing release authority of `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`. The delivery is delegated under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). BC-1 to BC-5 are compared with the values the first guide's IMPL-1 to IMPL-3 state. BC-6 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A reserved but never-launched native run is re-prepared at its own reservation commit (v65 `CR-01`, production effect at fixture level: the consumer's `r4-w5a` shape). After a planned wave, a repair dispatch whose launch never started re-prepares under its own `--run-id` with newer model evidence. It exits 0 with an empty stderr, HEAD and the launch script path are unchanged, and `modelEvidenceExpiresAt` is exactly 600,000 ms later. A refused renewal leaves the run renewable, and a record in the run makes the same re-prepare refuse `INNER_REDISPATCH: dispatch already reserved; use its existing execution, do not relaunch`. | v65 `CR-01`'s reading, which the first guide's IMPL-1 `#### Reading at guide time` copies verbatim, prints `OK`. |
| BC-2 | The renewal spends nothing and opens no other route (v65 `CR-01`, G-196). A renewal after a later commit on top of the reservation, a second run of the same dispatch and a delegated re-prepare still refuse, and the `abandons` relaunch of an unlaunched planned reservation is unchanged. | `python3 -m unittest tests.test_wave_driver.NativeWriterWorktreeProvisioningTests.test_a_never_launched_run_is_not_renewed_after_a_later_commit tests.test_wave_driver.NativeWriterWorktreeProvisioningTests.test_a_refused_prepare_leaves_no_worktree_or_run_directory_behind tests.test_workflow_codex.WorkflowCodexTests.test_existing_durable_run_and_altered_wrapper_inputs_are_refused tests.test_inner_redispatch.InnerRedispatchTests.test_an_unlaunched_planned_reservation_relaunches_without_spending_a_repair_cycle tests.test_inner_redispatch.InnerRedispatchTests.test_a_launched_planned_reservation_cannot_be_relaunched_for_free` prints `OK` (`Ran 5 tests`). |
| BC-3 | `refresh` names its wait before it sleeps (v65 `CR-02`, production effect). With a cache 510 s from stale, `claude_models.refresh()` sleeps 510 s once, and its whole stderr is `CLAUDE_MODEL_REFRESH_WAIT: the cache goes stale at 2027-01-15T08:08:30Z, inside the 600 s launch margin; waiting 510 s for it, then one headless call` and a newline. A refresh that does not wait prints nothing on stderr, and the wait itself is unchanged. | v65 `CR-02`'s reading, which the first guide's IMPL-2 copies verbatim, prints `OK`, and `python3 -m unittest tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_a_refresh_that_does_not_wait_prints_nothing tests.test_claude_models.ClaudeModelEvidenceRefreshTests.test_refresh_waits_for_short_cache_before_one_headless_call` prints `OK` (`Ran 2 tests`). |
| BC-4 | A Workflow-tool resume into its own directory retains as the stage's next attempt (v66 `CR-01`, production effect at fixture level). A launcher started twice under one journal `key` in one Workflow directory, the second time after the first one's `result`, retains the starting transcript at `<stem>.launcher.jsonl` and the restarted one at `<stem>.launcher.attempt-2.jsonl`. A second start while the first still runs, and two complete copies without keyed rows, still refuse `found 2`, and a resume across two `--workflow-dir` arguments is unchanged. | v66 `CR-01`'s reading, which the first guide's IMPL-3 copies verbatim, prints `OK`, and `python3 -m unittest tests.test_wave_driver.NativeRecordRetentionTests.test_a_launcher_started_twice_while_running_still_refuses tests.test_wave_driver.NativeRecordRetentionTests.test_retain_refuses_an_absent_or_ambiguous_transcript_and_writes_nothing tests.test_wave_driver.NativeRecordRetentionTests.test_a_launcher_resume_reads_both_workflow_dirs_and_keeps_its_starting_record` prints `OK` (`Ran 3 tests`). |
| BC-5 | This repository's own resumed wave retains under the shipped toolkit with no refusal (v66 `CR-01`, live production effect). A copy of run `c23-16125-w1` and its Workflow directory `wf_780b25f9-673`, with the stage records its close retained removed, retains with exit 0. Seven owners are retained, `Agent 3/launcher attempt 2` among them, and the stage records written are byte-equal to the ones the run holds. | The closing outcome owner of `docs/audits/pragmatic-review-report-v66.md` runs the first guide's IMPL-3 live reading, its second reading lead, from the toolkit repository root at the closing head. Beside `CR-01`'s verdict it records the three printed lines: `exit 0`, `['Agent 1/integrator', 'Agent 1/launcher', 'Agent 2/integrator', 'Agent 2/launcher', 'Agent 3/integrator', 'Agent 3/launcher', 'Agent 3/launcher attempt 2']` and `stage records 14 equal to the run: True`. If either input is gone from this host, the owner records the reading as unavailable and names the missing input, and BC-5 is not met. |
| BC-6 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 5,959 (`Ran 5959 tests` at `2576591a69e92eb3a316dbc0716abe577069ec45`, the 16.12.5 release gate at the planning base). Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-7 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with the closing outcomes as `--outcome` and their `--outcome-accounting`, prints `"cycle_complete": true` at the closing head. |

## Loop playbook (what each turn does)
1. A `delivery_round` is exactly one `/start-impl` implementation attempt plus its fresh independent
   verify. The initial guide prepares round 1; every dirty exact repair → fresh verify is the next
   round. Scoped and closing outcomes, guide execution waves, workstreams, phases, and `O(n)` observations
   do not consume a round; an IV/EFF guide spends one only at its first `/start-impl`. Before agents,
   `begin_implementation_attempt` admits that exact attempt and its cards; report acceptance spends none.
2. Derive the current in-memory state with `references/review-cycle-phase-contract.py`; execute only
   its legal next phase and persist its complete snapshot in the authoritative report/ledger. After
   that artifact is staged-role checked, committed, and digested, return only the eight-field compact
   projection. Replay a verification resume with its exact
   linked implementation report and prior chain rather than resetting it to `implement`.
   Every `/impl-guide` IV, EFF, or full re-plan copies this Goal doc, First guide, Parent cycle,
   severity floor, and Start profile onto the new guide. It includes `--runtime-profile promoted`
   only when this goal-doc records `promoted`; never infer it from a failure or the current model.
3. `implement` emits an exact implementation report. `verify` is legal only against a newer exact
   report, named as `/impl-verify`'s second argument.
4. Cumulatively dirty cards repair their exact selection on the same guide, even with target IVs.
   Record every IV in `O(n)` and carry it through repair verification. Only after no target card is
   cumulatively dirty, admit the required IV guide before another implementation attempt.
   After verification, a fresh scoped outcome may measure findings whose every covering card the
   current report explicitly marks verified, concurrently with dirty repair. It binds that report
   as its second argument, reconciles the measured and achieved refs, opens no effect branch
   and consumes no closing root.
   Clean verification may enter closing outcome only with the current conformance branch's target
   OP/IV/EFF subset empty, complete global checks, and the supplied closing chain head. Join
   pending scoped runs before closing; the closing outcome's fresh reading owns every non-achieved
   scoped finding.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   Account for ordered original roots against that same head, then drain effect branches in order. An
   emitted EFF replaces only its branch head; achieved emits nothing. Re-measure scoped achieved
   refs iff declared card scope changed since their named commit, using
   the existing card rule. Otherwise carry exact scoped evidence; every original root is still accounted for.
6. Run **Business-verify** for every BC and persist the complete pass/fail table in the authoritative
   terminal ledger before success. The compact reply carries only its artifact/digest proof.
7. This cycle's pipeline is `delivery`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator.

## Durable turn evidence and compact transcript surface

- Persist the complete mandatory phase snapshot from
  `references/prototype-delivery-phase-machine.md`, all package identity, BC and test-count evidence,
  routing/admission facts, gate results, target deltas, and cost rows in the authoritative report or
  terminal ledger. Deleting any durable row is a defect even if the chat projection still contains
  its summary.
- A nonterminal reply contains exactly the eight fields owned by
  `references/review-lifecycle.md`: `artifact_path`, `artifact_commit`, `artifact_sha256`,
  `target_refs_and_counts`, `highest_severity_rows`, `gate_state`, `cost_vector`, and `next_action`.
  It cannot mint or replace lifecycle evidence.
- `target_refs_and_counts` reports cycle-wide total/open/closed counts from the immutable union of
  every admitted OP/IV/EFF/CR ref and the current open subset. It never shrinks to the active
  IV/EFF/re-review branch or drops the original roots.
- At SUCCESS or BLOCKED, write the accumulated full terminal ledger exactly once, stage-role check,
  commit, and digest it; the protected phase owner mints the frozen v1 terminal attestation only when
  the operator requests one, and a cycle that ends at `cycle_complete` owes none.
  The direct phase driver passes the sealed expected object and marker to `terminal_goal_handoff`;
  only its reserved matched line reaches the transcript. The cheap evaluator exact-matches that
  line and never judges prose, BC rows, snapshots, costs, projections, or raw markers.

## Guardrails
- Max delivery rounds: 5 executable implementation → fresh-verification attempts. The 5th may reach its
  cumulative-clean outcome; `begin_implementation_attempt` for attempt 6 is `BLOCKED` before agents or an
  implementation report.
- Stall: two consecutive open-set ledger observations with globally empty `left(n)` is `BLOCKED`.
- Regression: incomplete full regression, quality gates, or holistic audit is `BLOCKED`.
- No-progress: `/start-impl` implemented 0 cards → stop.
- Integrity: never delete or weaken tests; test count must not drop between iterations.
- Scope, recurrence, material-decision, and operator gates are `BLOCKED`, never success.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)
`Iter` is an `O(n)` observation, not a `delivery_round`.
| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź docs/impl-guides/pragmatic-review-report-v65-impl-guide-20261105-1015-goal.md według references/prototype-delivery-phase-machine.md i
references/review-cycle-phase-contract.py. Review Cycle `run` lub jawna aktywacja przez operatora
zezwala na bounded multi-agent; samo wygenerowanie condition nie zezwala.
Wyznacz fazę; zapisz pełny snapshot, BC, routing/admission, gates, target delta i cost
w report/ledger. Po staged-role check, commit i digest wypisz compact projection:
artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts,
highest_severity_rows, gate_state, cost_vector, next_action; bez authority.
Przed /start-impl: begin_implementation_attempt exact guide/cards; tylko admitted attempt uruchamia
agentów. Initial: /start-impl <guide>; repair: /start-impl <guide> <repair-IDs>
<exact-verify-report>. Verify wymaga nowszego reportu: /impl-verify <guide> <exact-impl-report>.
Najpierw napraw cumulatively dirty cards na tym samym guide; pełna regresja, gates i holistic audit.
Każdy otwarty IV zachowaj w repair verify. IV guide dopiero po domknięciu dirty cards.
Scoped outcome po verify mierzy tylko refs z kartami jawnie verified w tym raporcie (drugi
argument), równolegle z repair; bez effect branch. Closing outcome dopiero po clean cumulative verify,
pustym target OP/IV/EFF bieżącej gałęzi i zielonych global gates.
Re-plan przez /impl-guide kopiuje goal_doc, first_guide, parent_cycle, severity_floor, start_profile;
--runtime-profile promoted tylko gdy start_profile=promoted.
Każdy original root/effect source rozlicz w świeżej sesji:
/outcome-review <current-source> <verification_chain_head> przeciw temu samemu head;
opróżniaj effect_queue kolejno: EFF zastępuje tylko własny branch head, achieved nic nie emituje.
Dołącz scoped runs; achieved mierz ponownie iff scope kart zmienił się od commita scoped reportu,
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-7; nie osłabiaj testów.
Fresh /impl-verify, każdy /outcome-review i /redo-code-review: osobny no-history agent z jawnym model+effort i validated
exact stdout `python3 <resolved-toolkit>/tools/context_packet.py full-prefix --toolkit-root
<resolved-toolkit>` bez zmian, zgodnie z references/worker-execution-protocol.md → Stable launch prefix.
Potem complete mechanical
launch envelope z references/runtime-execution.md; semantic input tylko
exact invocation/paths, references/untrusted-content.md i zakaz implementation reasoning;
v2: owner wybiera read-source; v1 czyta pełne oryginały.
brak fresh execution kończy BLOCKED; brak protected capability kończy BLOCKED.
Gdy pipeline=full, pozostaw oracle w outcome: fresh /redo-code-review. Target CR:
/impl-guide <exact-redo-report> <severity_floor><PROFILE>; PROFILE="" dla start_profile=default;
PROFILE=" --runtime-profile promoted" dla start_profile=promoted; nie wpisuj nazwy modelu ani
dostawcy. accept_full_reaudit z nowym guide/report ledger zachowuje counters i wraca do implement.
Bez target CR zapisz checkpoint, dopiero wtedy state=success. SUKCES wymaga pustych
target_open_refs/effect_queue, zmierzonych roots, outcome bez EFF i zielonych gates/BC.
delivery_round = /start-impl→fresh verify próba; outcome/waves/workstreams/phases/O(n) nie liczą się.
begin_implementation_attempt dla próby 6 po 5-tym verify, dwa puste left(n),
proposed decision (rejected/discharged/landed)/version bump/scope change/decision-needed
card/non-converging subject/paperwork gate, niezielony gate lub zero kart: BLOCKED z immutable handoverem.
Przy SUCCESS/BLOCKED zapisz accumulated full terminal ledger dokładnie raz, staged-role check,
commit i digest; na żądanie operatora protected owner mintuje attestation; driver: terminal_goal_handoff(expected, marker, state).
Tylko jego exact matched line spełnia Goal; raw marker nie. BLOCKED nigdy nie pasuje do SUCCESS,
choć kończy Goal. Bez żądania wystarczy exact `"cycle_complete":true` z round_close.py resume.
```
