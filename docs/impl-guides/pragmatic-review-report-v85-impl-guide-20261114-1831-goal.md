# Goal — 16.12.14: the changed-path git calls keep a moved path's source in every guard's set (pragmatic review v85)

**Toolkit version:** 16.12.13
**Generated:** 2026-11-14 19:05:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v85-impl-guide-20261114-1831-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v85-impl-guide-20261114-1831.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261114-1831.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v85.md`

## Goal

16.12.14 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- The fifteen toolkit git calls that answer "which paths changed", listed by `docs/audits/pragmatic-review-report-v85.md#CR-01`, pass `--no-renames`, so the source of a moved path stays in the set each guard judges. The launch-verify readiness check, the context-budget provenance check, `close-round`'s register integration, the terminal owner and its recovery, the observation correction, the not-read recovery, the reader supplements and the protected measurement inherit that set.
- `--overlay-from-diff` refuses a staged move as `no source leaf`, as it already refuses a deletion (G-236).
- Rename pairing stays where its answer needs it: `round_close._first_write` and `review_evidence._changed_paths`.
- No consumer repository is touched by this delivery. The consumer stops exporting `GIT_NO_LAZY_FETCH` on its own (G-237). The production reading is v85's own synthetic reproduction.

The one root is `docs/audits/pragmatic-review-report-v85.md` (`CR-01`).

Mateusz answered on 2026-11-14 "all-recommended", recorded as G-235 to G-237 in `docs/audits/operator-decisions-20261114-1828-v85-questions.md`: the full route, released in the next patch version, which may also carry the v86 package as its own cycle. The delivery is delegated under `docs/audits/operator-decisions-20261109-2150-x10-executor-act-16128.md#X-10`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter (`VIRTUAL_ENV` unset). BC-1's reading builds its repository under a temporary directory it deletes. BC-4 reads the whole-tree run of record at that head and starts no second one.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A measurement input moved out of the measured set with `git mv` is reported dirty by the real reader `dirty_measurement_inputs` (v85 `CR-01`, production effect). | The closing outcome owner of `docs/audits/pragmatic-review-report-v85.md` re-runs `CR-01`'s reading, which the first guide's IMPL-1 copies verbatim, and records beside the verdict the printed `['references/runtime-execution.md']`, where the planning base `a52d0c93c9a943950a938c63308ca5f75cbd72f0` prints `[]`. `python3 -m unittest tests.test_context_budget_rerecord.DirtyMeasurementInputMoveTests` prints `OK` (`Ran 1 test`). |
| BC-2 | A moved path keeps its source in every changed-path guard's set: the launch-verify readiness check names a receiptless card's product file moved into a lifecycle root, and none of the fifteen calls pairs renames. | `python3 -m unittest tests.test_report_preflight.VerifierReadinessTests.test_a_product_file_moved_into_a_lifecycle_root_is_not_hidden` prints `OK` (`Ran 1 test`). The first guide's IMPL-1 lead 1, the `tools/round_close.py` lead of its `#### Reading at guide time`, run verbatim, prints `15 []`, where the planning base lists all fifteen calls. |
| BC-3 | `--overlay-from-diff` refuses a staged move by name before any allocation, as it refuses a deletion (G-236). | `python3 -m unittest tests.test_managed_probe_entrypoint_contract.ManagedProbeEntrypointContractTests.test_overlay_from_diff_names_a_moved_path_instead_of_dropping_it tests.test_managed_probe_entrypoint_contract.ManagedProbeEntrypointContractTests.test_overlay_from_diff_names_a_deleted_path_instead_of_dropping_it` prints `OK` (`Ran 2 tests`). |
| BC-4 | The batch lands without regressions: no test is deleted or weakened, the changed-path guards' existing tests keep their verdicts, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 6,005, `Ran 6005 tests` at `8f4acd086cf54e1b88e040b39d9ed7b0b9b83d41`, the 16.12.13 release gate. In that run of record, `tests.test_report_preflight`, `tests.test_context_budget_rerecord`, `tests.test_managed_probe_entrypoint_contract`, `tests.test_round_close` and `tests.test_terminal_owner` pass. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-5 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>` runs with the closing outcome as `--outcome` and its `--outcome-accounting`. It prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/pragmatic-review-report-v85-impl-guide-20261114-1831-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-5; nie osłabiaj testów.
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
