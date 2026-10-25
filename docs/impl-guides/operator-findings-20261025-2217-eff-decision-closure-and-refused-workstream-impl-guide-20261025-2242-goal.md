# Goal — EFF decision closure, a wholly refused delegated workstream, and receiptless blocked cards

**Toolkit version:** 16.7.0
**Generated:** 2026-10-25 22:42:00
**Goal doc:** `docs/impl-guides/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-impl-guide-20261025-2242-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-impl-guide-20261025-2242.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261025-2229.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md`

## Goal

16.8.0 ships with a Review Cycle that completes by its own terminator when a committed decision closes its effect finding, a delegated wave that closes without `--cards` when one workstream is wholly refused, and independent verification that admits an honestly `blocked` card no writer names, and this cycle itself ends at `cycle_complete: true` (`docs/audits/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream.md` B-01, B-02, B-05 and B-06; `docs/audits/operator-decisions-20261025-2250-root1-authoring-choices.md#G-98`).

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is verified by impl-verify; these verify the emergent outcome. Each "How to verify" for BC-1 to BC-3 runs the named source finding's own `Read how` cell (copied verbatim into the first guide's `#### Reading at guide time`) at the closing verification-chain head, from the toolkit repository root, and compares it with its after-value; the integrated whole-tree gate and the published quality block pass at that head.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A cycle whose effect finding a committed decision row closes completes by its own terminator: `resume` over the 16.7.0 chain at its committed artifacts, with its ledger and closing outcomes, reports `cycle_complete: true` with no new outcome, while the same chain before the decision, and with the decision row made inadmissible, still does not (`OP-01`). | `OP-01`'s reading prints `decided: complete=yes cycle_complete=true effect_pending=[]`, with its `no-decision` and `inadmissible` arms exactly as at emission. |
| BC-2 | A delegated wave with one wholly refused workstream that committed bytes closes without `--cards`: that workstream's capture leaves `collect`, its cards stay not admitted, and `collect` passes; a release-gate path drives it through the real toolkit (`OP-02`). | `OP-02`'s reading prints `refused_workstream=pass target=met` with a close-round step `cards=no` over a wholly refused workstream with `bytes=True`, `to-collect=False collect=ok` and every refused card in `not-admitted`; its negative control `--path collect_adoption` prints as at emission; the closing head's whole-tree run executes `tests.test_delivery_flow_e2e`. |
| BC-3 | An implementation report that records a never-launched or writer-less card `blocked` reaches independent verification without relabelling it: such a card is exempt from receipt coverage, a `blocked` card that a collected writer names keeps its requirement, and an `implemented` card without a receipt is still missing (`OP-03`). | `OP-03`'s reading prints `i0b1: receiptless=[IMPL-163,IMPL-164,IMPL-167,IMPL-169,IMPL-170,IMPL-171,IMPL-172,IMPL-173,IMPL-174,IMPL-175,IMPL-176,IMPL-177] missing=[]` with both control arms unchanged. As a production observation, not this criterion's verdict (A-06), asystent-2's rerun of `launch-verify` on its I0b-1 report passes `before-verifier`. |
| BC-4 | The batch lands without regressions: no test is deleted or weakened, and the release gate stays green (integrity). | The whole-tree count at the closing head is not below the guide baseline's 5,750 (`Ran 5750 tests` at `10e453e6b5c61bf31ef9c86b2713ae4c2f723858`); every command of `CLAUDE.md`'s published quality block exits 0 at that head; `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |
| BC-5 | This cycle reaches its own `floor met` terminator: its closing `resume` reports the cycle complete (G-98). | `python3 tools/round_close.py resume --root . --guide <current guide> --verification <closing chain head> --ledger <absolute live ledger path>`, with every closing outcome as `--outcome` and its `--outcome-accounting`, at the closing head prints `"cycle_complete": true`. |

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
Prowadź docs/impl-guides/operator-findings-20261025-2217-eff-decision-closure-and-refused-workstream-impl-guide-20261025-2242-goal.md według references/prototype-delivery-phase-machine.md i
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
