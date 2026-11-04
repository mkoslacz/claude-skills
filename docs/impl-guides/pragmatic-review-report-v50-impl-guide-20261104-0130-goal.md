# Goal — 16.12.2: the report-kit signer brief pins the facts schema a same-attempt successor renders from, a parking refusal names the register column it read, a launched writer continues instead of waiting, and the no-delivery hint states when its relaunch runs (pragmatic reviews v50 and v51)

**Toolkit version:** 16.12.0
**Generated:** 2026-11-04 03:49:05
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261104-0130.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v50.md`, `docs/audits/pragmatic-review-report-v51.md`

## Goal

16.12.2 ships with these properties, and this cycle itself ends at `cycle_complete: true`:
- The brief `round_close.py report-kit` writes for an implementation report's author names the one facts schema whose renderer keeps a same-attempt successor's `## Superseded report` section: `mechanical-report-v1` facts with `"role": "implementation"`, rendered by `round_close.py draft`.
- A decision-register entry that parks nothing is refused with the exact register column it read named in the refusal: `Gate / card ref`, `The exact question` or `Re-test command`.
- A delegated writer whose executor delivered nothing hands the orchestrator a `next` hint that states when its `--decisions` relaunch is admitted, while the internal redispatch limit leaves its wave owner a repair cycle, and names the route at the cap: the card is reported undelivered and repaired in the next delivery round.
- A launched writer's brief tells it that it has no conversation to wait in, and that a report's `## Handoff` `Next` line is the orchestrator's route, never its scope.

The roots are `docs/audits/pragmatic-review-report-v50.md` (`CR-01`, `CR-02`) and `docs/audits/pragmatic-review-report-v51.md` (`CR-01`, `CR-02`). `docs/audits/operator-decisions-20261104-0130-v50-v51-admission.md#G-164` admits v50 and v51 `CR-02` as one 16.12.2 delivery, under the standing release authority of `docs/audits/operator-decisions-20261104-0040-v49-admission-and-release-authority.md#G-162`. It routes v51 `CR-01` to the coordinator's inline repair under `references/inline-repair.md`, which closes it with a `landed` row in G-164's register and no card. The delivery is delegated under `docs/audits/operator-decisions-20261103-1150-c23-cycle-delegation-and-admission.md#X-09`.

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD; impl-verify verifies per-card DoD, and these verify the emergent outcome.

Every "How to verify" cell runs at the closing verification-chain head, from the toolkit repository root under the published gate's interpreter. BC-1 to BC-3 are compared with the value the first guide's IMPL-1, IMPL-2 or IMPL-3 states, and BC-4 with the `Value at decision` of v51 `CR-01`'s `landed` row.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | The brief `round_close.py report-kit` writes pins `"schema": "mechanical-report-v1"` and `"role": "implementation"`, and facts carrying that pair plus a `Superseded report` section render the section through `render_draft`, the renderer `round_close.py draft` and the mechanical `round_close.py report` share (v50 `CR-01`, production effect at fixture level). | v50 `CR-01`'s reading, which the first guide's IMPL-1 `#### Reading at guide time` copies verbatim, prints `OK`. |
| BC-2 | A committed decision register whose card column is headed `Gate or card ref` parks nothing, and its refusal names the exact column `Gate / card ref`. The card, question and re-test refusals each name their own column, and the refusal `round_evidence.py repair-preflight --parked` prints ends in that reason (v50 `CR-02`, production effect at fixture level). | v50 `CR-02`'s reading, which the first guide's IMPL-2 `#### Reading at guide time` copies verbatim, prints `OK`. |
| BC-3 | The Workflow script `render_workflow` writes for a delegated wave, run with an executor that changed nothing, returns `DELEGATED_NO_DELIVERY` with exactly one `next` string. That string states the repair-cycle condition and the cap route, and it occurs once in the script (v51 `CR-02`, production effect at fixture level). | v51 `CR-02`'s reading, which the first guide's IMPL-3 `#### Reading at guide time` copies verbatim, prints `OK`. |
| BC-4 | A writer brief rendered with a repair feedback whose Handoff holds a `/start-impl` `Next` line has a `## Untrusted content` section exactly equal to the old text plus the two sentences that replace the wait and scope the Handoff `Next` line. v51 `CR-01` reaches this through the coordinator's inline repair, not through a card of this package. | v51 `CR-01`'s reading, `python3 -m unittest tests.test_wave_driver.WriterWaitBoundaryTests.test_a_writer_brief_continues_past_a_reports_handoff_instead_of_waiting`, prints `OK`, and `python3 references/finding_guard.py open --root .` does not list `docs/audits/pragmatic-review-report-v51.md#CR-01`. |
| BC-5 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 5,926 (`Ran 5926 tests` at `03f5bea31262a46e730dcceb3c4563da3dc39841`). Every command of `CLAUDE.md`'s published quality block exits 0 at that head, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-6 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete. | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with the closing outcomes as `--outcome` and their `--outcome-accounting`, prints `"cycle_complete": true` at the closing head. |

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
Prowadź docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130-goal.md według references/prototype-delivery-phase-machine.md i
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
