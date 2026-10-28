# Goal — 16.9.0 part 3: wave relation 1 and the delegated close's second admission layer (pragmatic reviews v31 and v32)

**Toolkit version:** 16.8.3
**Generated:** 2026-10-28 21:20:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261028-2120.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v31.md`, `docs/audits/pragmatic-review-report-v32.md`

## Goal

16.9.0 ships with these properties, beside parts 1 and 2:
- A guide packs agents by shared files and orders waves only by the four relations Step 4 names; test-module imports neither pack an agent nor order a wave.
- A delegated workstream is admitted whole or refused whole, on commit attribution, its delivery, a complete return and a passing corpus-sweep row at its final commit. The card binding of that row, the executor-FAILED refusal and its `--remeasured-failure` bypass, the per-card shape refusals and the per-card admission prefix are gone.
- `close-round --final` runs its gates and readings at the integrated head when one workstream of a wave is refused.
- A wave close takes one integration capture anchored at the wave base, so orchestrator commits made before integration and a close rerun after HEAD moved both collect without a hand-made capture.

Each property is reached by a subtraction the two roots priced: `docs/audits/pragmatic-review-report-v31.md` (`CR-01`, `CR-02`) and `docs/audits/pragmatic-review-report-v32.md` (`CR-01`..`CR-06`), admitted by `docs/audits/operator-decisions-20261028-2110-part-three-admission.md#Q-05`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is verified by impl-verify; these verify the emergent outcome. Each "How to verify" for BC-1 to BC-4 runs the named source findings' own `Read how` cells, as the first guide's `#### Reading at guide time` copies and expands them, at the closing verification-chain head. It compares each with its after-value. The integrated whole-tree gate and the published quality block pass at that head.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | Wave composition derives no agent and no wave from test-module imports, and `impl-guide/SKILL.md` Step 4 names four wave relations (v31 `CR-01`, `CR-02`). | v31 `CR-01`'s and `CR-02`'s readings exit 0. |
| BC-2 | A delegated workstream is admitted or refused whole: the corpus-sweep row is judged once at the workstream's final commit, an executor-`FAILED` card needs no `Fixed-by` commit, the integrator table's shape refuses nothing, and no card follows a refused card (v32 `CR-01`..`CR-04`). | v32 `CR-01`'s, `CR-02`'s, `CR-03`'s and `CR-04`'s readings each print `0` and their negative controls print `0`; the first guide's IMPL-6 production reading over part 2's `p2-attempt1-wave1` Agent 1 prints exactly `admitted: 15 refused: []`; the first guide's IMPL-4 replay of v23 `CR-03` prints exactly `refusals: []`. |
| BC-3 | `close-round --final` with a `partial` admission runs `clone`, its gates and `readings`, and still reports `partial` with its handover refusals (v32 `CR-05`). | v32 `CR-05`'s reading prints `0` and its negative control prints `0`. |
| BC-4 | A wave close writes one integration capture with expected base at the newest wave base and no pre-integration capture, and orchestrator commits before integration still collect (v32 `CR-06`). | v32 `CR-06`'s reading prints `0` and its negative control prints `0`; `python3 -m unittest tests.test_wave_driver.CloseRoundTests.test_close_round_captures_orchestrator_commits_made_before_integration` exits 0. |
| BC-5 | The batch lands without regressions: no test is weakened, a deleted test is deleted only with its subject, the context figures are re-recorded, and the release gate stays green (integrity). | The only deleted test methods are the ones the implementation report names with their deleted subject or surviving cover. The whole-tree count at the closing head is not below the package baseline's count (`Ran 5818 tests` at `c45f3d089157d8010d25970312e36663506f1ca4`) minus that named set. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, `tests.test_skill_behaviour` among them, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |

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
Prowadź docs/impl-guides/pragmatic-review-report-v31-impl-guide-20261028-2120-goal.md według references/prototype-delivery-phase-machine.md i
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
