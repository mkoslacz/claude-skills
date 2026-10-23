# Goal — end-to-end delivery-flow gate, outcome blockers, evidence retention and consumer delivery blocks

**Toolkit version:** 16.6.0
**Generated:** 2026-10-23 21:35:00
**Goal doc:** `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261023-2110.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md`, `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md`, `docs/audits/pragmatic-review-report-v10.md`, `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md`

## Goal

16.7.0 ships with a release-gate test that drives one repository through the whole delivery flow, a closing outcome every 16.6.0-shaped cycle can reach, a safe evidence-root cleanup that keeps whatever a cycle still needs, and the two consumer delivery blocks DIX and asystent-2 hit removed (`docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md` B-01 and B-03, `docs/audits/operator-findings-20261023-1908-evidence-retention-cleanup.md` B-01, `docs/audits/pragmatic-review-report-v10.md` `CR-01` to `CR-04`, `docs/audits/operator-findings-20261023-2127-evidence-cleanup-marker-and-waves-root.md` B-01 and B-02).

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is verified by impl-verify; these verify the emergent outcome. Each "How to verify" runs the named source findings' own `Read how` cells (copied verbatim into the first guide's `#### Reading at guide time`) at the closing verification-chain head, from the toolkit repository root, and compares each with its after-value; the integrated whole-tree gate and the published quality block pass at that head.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | Every release from 16.7.0 on runs a test that drives a fixture repository through the whole delivery flow and its rare paths with real toolkit subprocesses, inside the published gate block (root 1 `OP-01`). | Root 1 OP-01's reading prints its after-value: every path `pass/ok`, `gate-full=True`, `non-toolkit-steps=0`, `seam-steps=0`, `steps-ok=10/10`; the closing head's whole-tree run executes `tests.test_delivery_flow_e2e`. |
| BC-2 | A cycle shaped like 16.6.0's can reach and launch its closing outcome: a card whose every Source is discharged leaves the dirty set, a `not checked` card verified earlier over an unchanged scope is admitted to a scoped outcome, and `launch-outcome` assembles a multi-wave, multi-run round (root 1 `OP-02`, `OP-03`, `OP-04`). | Root 1 OP-02 and OP-04 readings print their after-values; the orchestrator's real `wave_driver.py launch-outcome` for this cycle's own roots at the closing chain head, with no `--capture`, reaches `status` `ok`. Root 1 OP-03's own reading is run and recorded; G-68 governs it (`docs/audits/operator-decisions-20261023-1905-c17-cycle-delegation-and-lost-readings.md#G-68`): when it reads unreadable because its 16.6.0 inputs were destroyed, the effect closes by the decision row G-68 approved, citing IMPL-7's fixture regression of both arms at the delivery commit. |
| BC-3 | The evidence root can be listed and pruned safely: each run's size and status are shown read-only, a run a cycle still needs is never pruned, regenerable checkouts in closed, idle runs are freed, worktrees are removed through Git, and every removal is recorded (root 2 `OP-01` to `OP-03` and root 4 `OP-01`, `OP-02`: a cycle that reaches `cycle_complete` marks its own evidence and wave runs closed, and `wave_driver.py`'s default records root is covered too). | Root 2 OP-01, OP-02 and OP-03 readings print their after-values on the 13-run fixture, and root 4 OP-01 and OP-02 readings print theirs; as a production observation, `python3 tools/evidence_retention.py list --root ~/.local/share/plumbrule/delivery-evidence` run read-only at the closing head exits 0 and lists every direct child directory of the real root with a `status` that agrees with its `reasons`. |
| BC-4 | DIX's dispatched repair and asystent-2's mixed wave run on the toolkit: a context's own global-gate act reaches dispatch, an old-header terminal copy is no second ledger, and two sibling runs with their own reservations close together over an explicit card subset (root 3 `CR-01` to `CR-04`). | Root 3 `CR-01`/`CR-02` (DIX chain) and `CR-03`/`CR-04` (asystent-2 mixed wave) readings print their after-values on their disposable consumer clones. |
| BC-5 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 5,674 (`Ran 5674 tests` at `c60994ced40e939ad4d93c5a96ba1b89d9896476`); every command of CLAUDE.md's published quality block exits 0 at that head; `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |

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
   as its second argument and adds ordinary EFF work without consuming any closing root.
   Clean verification may enter closing outcome only with the current conformance branch's target
   OP/IV/EFF subset empty, complete global checks, and the supplied closing chain head. Queued
   scoped EFF stays open for ordinary effect work after the original roots are accounted for. Join
   pending scoped runs before entering closing so every emitted EFF is retained.
5. In a fresh session run `/outcome-review {current root or effect source} {closing chain head}`.
   Account for ordered original roots against that same head, then drain effect branches in order. An
   emitted EFF replaces only its branch head; achieved emits nothing. Re-measure scoped achieved
   refs iff declared card scope changed since their named commit, using
   the existing card rule. Otherwise carry exact scoped evidence; every original root is still accounted for.
6. Run **Business-verify** for every BC and persist the complete pass/fail table in the authoritative
   terminal ledger before success. The compact reply carries only its artifact/digest proof.
7. This cycle's pipeline is `direct-change`: no closing re-audit is owed, and drained outcomes with green BC and gates reach the terminator.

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
Prowadź docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135-goal.md według references/prototype-delivery-phase-machine.md i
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
Scoped outcome po verify mierzy tylko refs z kartami jawnie verified w bieżącym raporcie (drugi
argument), równolegle z repair; EFF zwykły. Closing outcome dopiero po clean cumulative verify,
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
