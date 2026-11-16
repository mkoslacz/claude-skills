# Goal — 16.12.16: `launch-outcome` names the `O(n+1)` a decision-closed target ref needs, so a closing outcome never launches where `resume` refuses it (pragmatic review v90)

**Toolkit version:** 16.12.15
**Generated:** 2026-11-16 11:30:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261116-0925.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v90.md`

## Goal

16.12.16 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- `wave_driver.py launch-outcome --ledger` refuses a closing outcome whose latest `O(n)` still holds a target ref that a committed decision closed, and names `O(n+1)` and `round_close.py observe`. It admits that ref only with `--observation <commit>`: a full SHA that descends from `--head` and whose ledger history holds the `O(n+1)` row, read through `round_close._require_history_order` and `resume`'s own first-write reader `round_close._row_commit`. So a closing outcome no longer launches where `resume` would refuse it, and the pinned route v67 built still launches with the flag. `resume` is unchanged.
- `docs/pipeline-notes.md` names `--observation <commit>` beside the pinned closing-outcome gotcha.
- v90 `CR-02`'s `landed` fix, G-254 at `f5a5c343ea157707ef01ebd4acbf65fc7ca2978c`, still holds.
- No consumer repository is read or changed by this delivery.

The root is `docs/audits/pragmatic-review-report-v90.md` (`CR-01`; `CR-02` was closed `landed` by G-254, and this root's closing outcome re-reads that row).

`docs/audits/operator-decisions-20261116-0920-v90-routes.md#G-255` admits `CR-01` into 16.12.16 through the full route: guide, wave, close-round, verification and closing outcome. Its floor is `low`, and it is not an inline repair. G-255 rests on the standing instructions G-162 and G-175. The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset), and each is compared with the values the first guide states. BC-1's reading builds its two clones under a temporary directory it deletes. BC-5 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The 16.12.14 and 16.12.5 pinned closing outcomes are refused before their `O(2)` and launch with it (v90 `CR-01`, production effect on real history). Pinned at `5b76a876b25137b9550e10afdd5cc7b2ed5145ef` and at `2576591a69e92eb3a316dbc0716abe577069ec45`, `launch-outcome`'s observation step refuses without `--observation`, naming the package's `IV-01` and `O(2)`. It admits with the package's own `O(2)` commit, `a85d9ae4` and `bf82b95b`, and refuses the 16.12.14 pinned head itself, which holds no `O(2)`. | The first guide's IMPL-1 third lead, its `tools/wave_driver.py` lead, run verbatim, exits 0 and prints exactly the five lines the first guide states under `With the planned bytes`. The planning base `9cd28d1f88bfcf335fc47fb2de3703a59a440bf0` prints the five lines stated under `Re-run at the planning base`, the first being `v86 None O(1) 01f54537`. The closing outcome owner of `docs/audits/pragmatic-review-report-v90.md` records the lines the final close recorded beside `CR-01`'s verdict. |
| BC-2 | Only a full-SHA `--observation` that descends from `--head` and holds `O(n+1)` admits a decision-closed target ref (v90 `CR-01`). A missing flag, a commit without the `O(n+1)` row, an abbreviated SHA and a commit off `--head`'s line each refuse with their own text before any output is written, and v67's two decision tests launch with the flag. | `python3 -m unittest tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_a_decision_closed_target_ref_needs_its_later_observation tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_a_target_ref_a_committed_decision_closes_admits_the_launch tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_a_decision_closed_ref_leaves_the_effect_pending_subset_to_its_check tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_an_uncommitted_decision_does_not_close_a_target_ref` prints `OK` (`Ran 4 tests`), and `python3 -m unittest tests.test_launch_outcome_routes.LaunchOutcomeRouteTests` prints `OK` (`Ran 18 tests`), each in its own invocation. |
| BC-3 | A closing outcome whose latest observation holds no decision-closed ref launches exactly as before, with no flag, and an uncommitted decision still refuses first. | `python3 -m unittest tests.test_wave_driver_2.LaunchOutcomeTests.test_a_committed_empty_observation_is_admitted` prints `OK` (`Ran 1 test`), in its own invocation. BC-2's first selection holds `test_an_uncommitted_decision_does_not_close_a_target_ref`, which passes without the flag. |
| BC-4 | The pinned closing-outcome route is documented with the flag, and v90 `CR-02`'s `landed` fix still holds. | The first guide's IMPL-1 fourth lead, its `docs/pipeline-notes.md` lead, prints `1`, where the planning base prints `0`. G-254's `landed` row's `Read how`, `python3 -m unittest tests.test_skill_behaviour.DetachedLaunchBoundaryTests.test_the_protocol_blocks_in_the_foreground_and_keeps_the_turn`, prints `OK`. The closing outcome owner of `docs/audits/pragmatic-review-report-v90.md` records both lines beside its verdicts. |
| BC-5 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,024, `Ran 6024 tests` at `3ac54068242ea27d576ce6672ae9dc7b3d3c2520`, the 16.12.15 release gate. In that run of record, `tests.test_launch_outcome_routes`, `tests.test_wave_driver_2`, `tests.test_round_close_outcome_resume`, `tests.test_delivery_flow_e2e`, `tests.test_delivery_flow_e2e_2`, `tests.test_delivery_flow_e2e_3` and `tests.test_skill_behaviour` pass. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-6 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with the closing outcome as `--outcome` and its `--outcome-accounting` when it emits an EFF, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/pragmatic-review-report-v90-impl-guide-20261116-0925-goal.md według references/prototype-delivery-phase-machine.md i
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
