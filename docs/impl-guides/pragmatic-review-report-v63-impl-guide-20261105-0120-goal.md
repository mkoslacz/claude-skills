# Goal — 16.12.5: `resume` reads the declared Stall window from the Goal and its parent plan, the delivery-flow e2e module runs as two gate processes, an explicit `launch-verify --cards` drops a receiptless card as the derived selection does, and `observe`'s contradiction refusal names its refs (pragmatic reviews v63 and v64)

**Toolkit version:** 16.12.3
**Generated:** 2026-11-05 01:48:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261105-0120.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v63.md`, `docs/audits/pragmatic-review-report-v64.md`

## Goal

16.12.5 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- `round_close.py resume` reads an optional stall-window package field from the Goal, the line `references/package-intake.md` now names beside the round bound's amendment. It refuses a parent plan whose value differs, with `resume: parent cycle Stall window differs from Goal`, and a value that is not an integer of at least 2, with `resume: Stall window must be an integer of at least 2`. Otherwise it sets the phase machine's window, so a raised window lifts a stall stop as a raised bound lifts BOUND. With no such line the window stays 2.
- The delivery-flow e2e suite runs as two gate modules. `tests/test_delivery_flow_e2e.py` keeps the fixture and 17 tests, and `tests/test_delivery_flow_e2e_2.py`, listed in `SPLIT_SHARDS`, runs `test_full_flow` and `test_failed_card_no_bytes` unchanged. Neither process is killed at the unchanged 1,800 s module bound.
- `wave_driver.py launch-verify` drops a receiptless card from an explicit `--cards` as it does from the derived selection, and the verifier still reads every attempted card from the report.
- `observe`'s contradiction refusal names the refs outside the open set and the refs left but still held.
- No consumer repository is read or changed by this delivery.

The roots, in order, are:
- `docs/audits/pragmatic-review-report-v63.md` (`CR-01`);
- `docs/audits/pragmatic-review-report-v64.md` (`CR-01`, `CR-02`, `CR-03`).

`docs/audits/operator-decisions-20261105-0031-v63-routing-and-iv01-landed.md#G-191` ships v63 as 16.12.5, and `#G-192` of the same register sets the amended window's floor at 2. `docs/audits/operator-decisions-20261105-0110-v64-joins-16125.md#G-195` admits v64 as the second root, all three findings carded, with the reviewer's proposals for its two content questions. Both admissions rest on the standing release authority of `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`. The delivery is delegated under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). BC-1 to BC-6 are compared with the values the first guide's IMPL-1 to IMPL-4 state. BC-4 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A raised stall window lifts a stall stop (v63 `CR-01`, production effect over the real `resume_machine` and phase contract). Over a committed Goal whose `**Stall window:** 3` line follows `**Round bound:** 6`, with a ledger whose O(2) and O(3) both leave nothing, `round_close.py resume` replays round 5 with no stop: `machine.terminal_reason`, `stop_reason` and the machine's window read `(None, None, 3)`. | v63 `CR-01`'s reading, which the first guide's IMPL-1 `#### Reading at guide time` copies verbatim, prints `OK`. |
| BC-2 | The window can only lift a stop and cannot drift between the Goal and its plan (v63 `CR-01`, G-192). A value below 2, or one that is not an integer, refuses `resume: Stall window must be an integer of at least 2`. A parent plan whose value differs from the Goal's refuses `resume: parent cycle Stall window differs from Goal`. With no line the window stays 2, and both replayed-stall refusals still hold. `references/package-intake.md` states the amendment where the bound's is stated. | `python3 -m unittest tests.test_round_close_2.RoundCloseReplanResumeTests.test_a_stall_window_below_the_default_is_refused tests.test_round_close_2.RoundCloseReplanResumeTests.test_a_stall_window_that_is_not_an_integer_is_refused tests.test_round_close.RoundCloseResumeTests.test_resume_refuses_a_parent_stall_window_that_differs_from_the_goal tests.test_round_close_2.RoundCloseReplanResumeTests.test_a_delivery_round_after_a_replayed_stall_is_refused tests.test_round_close_2.RoundCloseReplanResumeTests.test_a_replan_after_a_replayed_stall_is_refused` prints `OK` (`Ran 5 tests`), and `grep -c '\*\*Stall window:\*\* K' references/package-intake.md` prints `1`. |
| BC-3 | The delivery-flow suite is two gate modules (v64 `CR-01`). The unittest loader collects 17 tests from `tests.test_delivery_flow_e2e` (`DeliveryFlowE2ETests`, `FixtureResidueTests`) and 2 from `tests.test_delivery_flow_e2e_2` (`DeliveryFlowSlowE2ETests`), and each listed shard collects only the tests it defines. | v64 `CR-01`'s reading prints `tests.test_delivery_flow_e2e 17 ['DeliveryFlowE2ETests', 'FixtureResidueTests']` and `tests.test_delivery_flow_e2e_2 2 ['DeliveryFlowSlowE2ETests']`, and `python3 -m unittest tests.test_concurrent_test_run.SplitShardCollectionTests` prints `OK`. |
| BC-4 | Neither delivery-flow process is killed at the unchanged 1,800 s module bound (v64 `CR-01`, production effect). In the whole-tree run of record at the closing head, the runner's module lines read `tests.test_delivery_flow_e2e  17 tests  ok` and `tests.test_delivery_flow_e2e_2  2 tests  ok`. Their seconds are recorded as data, never as a threshold. | The closing outcome owner of `docs/audits/pragmatic-review-report-v64.md` reads both module lines in the log of the whole-tree run of record at the closing head, and records them with their seconds beside `CR-01`'s verdict. `python3 -c "import tools.concurrent_test_run as r;print(r.MODULE_TIMEOUT_SECONDS)"` prints `1800.0`. |
| BC-5 | An explicit `launch-verify --cards` drops a receiptless card as the derived selection does (v64 `CR-02`, production effect at fixture level). With a report recording `#IMPL-01` skipped and `#IMPL-3` implemented, `--cards IMPL-01,IMPL-3` hands `collect --cards IMPL-3`, and the default selection hands the same. | v64 `CR-02`'s reading prints `OK`, and `python3 -m unittest tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_default_cards_drop_a_zero_padded_skipped_row` prints `OK`. |
| BC-6 | `observe`'s contradiction refusal names its refs (v64 `CR-03`, production effect at fixture level). A target subset still naming a closed ref refuses before any write with `round close blocked: resume: O(2) target or deltas contradict the recorded set; outside the set: ['docs/audits/source.md#OP-01']; left but still held: []`, and the contract's own subset refusal is unchanged. | v64 `CR-03`'s reading prints `OK`, and `python3 -m unittest tests.test_observation_targets.ObservationTargetAdmissionTests.test_initial_observation_cannot_bootstrap_already_closed_guide_sources` prints `OK`. |
| BC-7 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 5,952 (`Ran 5952 tests` at `69dcb97d92ba6d1931c927ae8a48d09dd550c06b`). Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-8 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with the closing outcomes as `--outcome` and their `--outcome-accounting`, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/pragmatic-review-report-v63-impl-guide-20261105-0120-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-8; nie osłabiaj testów.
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
