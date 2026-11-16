# Goal — 16.12.15: a committed `landed` row admits its delivery commit to a closing outcome's gap, the signer brief carries close-round's readings, and no test directory lands in the checkout status (pragmatic reviews v88 and v89)

**Toolkit version:** 16.12.14
**Generated:** 2026-11-16 03:00:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v88-impl-guide-20261116-0235-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v88-impl-guide-20261116-0235.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261116-0235.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v88.md`, `docs/audits/pragmatic-review-report-v89.md`

## Goal

16.12.15 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- `wave_driver.py launch-outcome` admits a lifecycle-gap commit that a committed `landed` row names as its `Delivery commit`. The row must sit in an active report and survive the guard's `analyze`, which is the rule the canonical decision reader `round_close._decisions_by_identity` applies, and the committed-corpus check runs first. So the 16.12.14 second package's closing outcome launches, pinned at `5b76a876b25137b9550e10afdd5cc7b2ed5145ef`. Integration commits, release commits and every other commit no admitted row names still refuse, and the inline-repair trailer route is unchanged.
- `round_close.py report-kit` hands the signer each final close's `close-round/required-readings.json` rows verbatim, command and result in their own `text` fences, under the brief's digest. The signer-side `required_readings_errors` check stays the gate.
- The 19 `TemporaryDirectory(dir=ROOT / "tests")` sites of `tests/test_workflow_codex_reports.py`, `tests/test_delegated_pipeline_integrity.py` and `tests/test_wave_driver_2.py` take their directories from the excluded work root, so none appears in the checkout status the delivery-flow teardown compares.
- No consumer repository is read or changed by this delivery.

The roots, in order, are:
- `docs/audits/pragmatic-review-report-v88.md` (`CR-02`; `CR-01` was closed `landed` by G-252, and this root's closing outcome re-reads that row);
- `docs/audits/pragmatic-review-report-v89.md` (`CR-01`, `CR-02`).

`docs/audits/operator-decisions-20261116-0230-16-12-15-scope.md#G-253` admits the three findings into one 16.12.15 package through the full route: guide, wave, close-round, verification and closing outcomes. Its floor is `low`, the roots run v88 then v89, and `CR-01` goes first, because the 16.12.14 second package's closing outcome waits for it. There is no inline variant of `CR-01`, and its committed-corpus check stays. G-253 rests on the standing instructions G-162 and G-175. The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset), and each is compared with the values the first guide states. BC-1's reading builds its two clones under a temporary directory it deletes, and it reads the records root without writing to it. BC-5 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The 16.12.14 second package's closing outcome launches (v89 `CR-01`, production effect). `launch-outcome` for `docs/audits/pragmatic-review-report-v86.md`, pinned at `5b76a876b25137b9550e10afdd5cc7b2ed5145ef` over its four collections, runs all ten steps and admits G-251's delivery commit `e43e3044` in its lifecycle gap. | The first guide's IMPL-1 third lead, its `tools/wave_driver.py` lead, run verbatim after `python3 tools/claude_models.py refresh` when the model cache is inside its launch margin, prints `0 ok None ['observation:ok', 'capture:ok', 'collect:ok', 'merge:ok', 'launch-preconditions:ok', 'admitted-state:ok', 'preflight:ok', 'launch-context:ok', 'payload:ok', 'dispatch-calls:ok'] ['collection-outcome-gap-5.json'] []`. The planning base `ff44f4e154340f3dbab65f3f7771a2cb1edbd4e7` prints `2 None None [] [] ['wave driver: WAVE_DRIVER_OUTCOME: lifecycle gap contains non-lifecycle paths: tests/test_report_preflight.py, tools/report_preflight.py']`. The closing outcome owner of `docs/audits/pragmatic-review-report-v89.md` records the line the final close recorded beside `CR-01`'s verdict. |
| BC-2 | Only a committed `landed` row the canonical decision reader admits takes its delivery commit out of the lifecycle-gap refusal (v89 `CR-01`). A stripped row, a row in a report without a Handoff, an uncommitted row, and an unnamed commit beside a named one all still refuse, and the inline-repair route keeps its verdicts. | `python3 -m unittest tests.test_wave_driver_2.LaunchOutcomeTests.test_launch_outcome_derives_a_gap_over_a_landed_delivery_commit tests.test_wave_driver_2.LaunchOutcomeTests.test_launch_outcome_refuses_a_gap_commit_no_admitted_landed_row_names tests.test_wave_driver_2.LaunchOutcomeTests.test_launch_outcome_derives_a_gap_over_inline_repair_commits` prints `OK` (`Ran 3 tests`). |
| BC-3 | The signer brief carries close-round's readings verbatim, so the signer's recordings pass the signer-side check with no hand copy (v89 `CR-02`, production effect). | `python3 -m unittest tests.test_report_kit` prints `OK` (`Ran 12 tests`). The first guide's IMPL-3 production reading, run over the round's retained kit and final readings file, prints `N True`, `N` being the file's row count. The 16.12.14 v85 kit prints `5 False`. The implementation report records that line and that no recording was copied in by hand. |
| BC-4 | No test temporary directory lands in the checkout status the delivery-flow teardown compares (v88 `CR-02`, production effect at fixture level), and v88 `CR-01`'s landed fix still holds. | v88 `CR-02`'s reading, which the first guide's IMPL-2 copies verbatim, prints `0`, where the planning base prints `19`. IMPL-2's teardown lead prints `0`, where the planning base prints `1`. G-252's `landed` row's `Read how`, run verbatim with nothing else running against the checkout, prints `0`. The closing outcome owner of `docs/audits/pragmatic-review-report-v88.md` records the three lines beside its verdicts. |
| BC-5 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,021, `Ran 6021 tests` at `5e86b09f94ed4e482c16d1823e7871c1b22b78e6`, the 16.12.14 release gate. In that run of record, `tests.test_wave_driver_2`, `tests.test_launch_outcome_routes`, `tests.test_report_kit`, `tests.test_workflow_codex_reports`, `tests.test_delegated_pipeline_integrity`, `tests.test_workflow_codex`, `tests.test_delivery_flow_e2e` and `tests.test_delivery_flow_e2e_2` pass. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-6 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with both closing outcomes in root order as `--outcome` and their `--outcome-accounting`, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/pragmatic-review-report-v88-impl-guide-20261116-0235-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-6; nie osłabiaj testów.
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
