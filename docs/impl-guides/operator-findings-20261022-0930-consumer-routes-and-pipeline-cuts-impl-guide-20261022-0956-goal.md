# Goal — consumer routes and pipeline cuts

**Toolkit version:** 16.5.0
**Generated:** 2026-10-22 09:56:01
**Goal doc:** `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20261022-0915.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md`, `docs/audits/pragmatic-review-report-v4.md`, `docs/audits/pragmatic-review-report-v5.md`

## Goal

Every consumer route asystent-2, SPA, Litoralul and DIX need runs on the toolkit alone — closing outcomes launch, a global-gate stop continues under one general act, consumer waves close and verify through toolkit commands — while the delivery pipeline sheds the copies, staged states and reruns that never earned their keep (`docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md` B-01 to B-08, `docs/audits/pragmatic-review-report-v4.md` CR-01 to CR-03, `docs/audits/pragmatic-review-report-v5.md` CR-01 to CR-06).

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is verified by impl-verify; these verify the emergent outcome. Each "How to verify" runs the named source findings' own `Read how` cells (copied verbatim into the first guide's `#### Reading at guide time`) at the closing verification-chain head, from the toolkit repository root, and compares each with its after-value; the integrated whole-tree gate and the published quality block pass at that head.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A closing outcome can be launched for a wave whose ledger reservation was committed after its writer base, and for a cycle whose latest observation holds only queued effect-pending refs: cycle B's closing outcome for both its roots is launched between waves 1 and 2, and SPA's observation check passes (OP-01, OP-02). | OP-01 and OP-02 readings print their after-values; the orchestrator's `wave_driver.py launch-outcome` for cycle B's two roots reaches `status=ok`. |
| BC-2 | A Review Cycle stopped at the global gate continues under one committed, approved general act that imports no verdict: one act kind replaces the two narrow ones, `observe` and `repair-preflight` carry it, the handover names the route and the digest refusal names `observe` (v4 CR-01 to CR-03, OP-03 to OP-05). | v4 CR-01 prints `False` for all four names and the readiness module, CR-02 and CR-03 print `0`; OP-03 prints `no-act: exit=1; act: exit=0 O(1)-row=written; repair-preflight: exit=0` on its DIX clone; OP-04 and OP-05 print their after-values. |
| BC-3 | A consumer repository closes its waves through toolkit commands: the non-final lane and the context step need no toolkit-only file, a measure-only workstream and a documentation card are admitted, the integrator brief keeps disposable copies small, both committed consumer reading grammars are read, and a same-head rerun passes its gate (OP-07 to OP-10, OP-15, OP-18, OP-21). | OP-07, OP-08, OP-09, OP-10, OP-15, OP-18 and OP-21 readings print their after-values. |
| BC-4 | Each of this cycle's waves closed after the cuts landed closes in exactly one `close-round` run with zero `--skip` flags and no hand-committed reservation (OP-17 with v5 CR-02 and CR-04). | OP-17's reading prints `c16-w4: runs=1 skip-flags=0` with waves 1 to 3 named exempt by their start commit; v5 CR-02 prints `0` and CR-04 prints both names `False`. |
| BC-5 | The launch and preparation routes derive what they can and refuse early: `launch-verify` needs no base, cards, verification, between-wave collection or pre-made target and checks the floor first, `prepare` admits a replan's first pass and prints its stale instant, `report-kit` binds its signer and guards expiry, and `retain` keeps a launcher resume (OP-06/EFF-01, OP-11, OP-12, OP-14, OP-19, OP-22). | OP-06, EFF-01, OP-11, OP-12, OP-14, OP-19 and OP-22 readings print their after-values. |
| BC-6 | The Claude and the Codex final close share one readings step and record the same rows, and one guide-level decisions file serves every wave (v5 CR-05, OP-13, v5 CR-06). | v5 CR-05 and CR-06 print `0`; OP-13 prints its after-value. |
| BC-7 | The toolkit proposes routing a pipeline-only IV to the next release, tells a gate-quoting card to admit its base with `gate-reuse`, and its staged guide gate names a card whose reading the readings step cannot read (OP-20, OP-23, OP-16). | OP-20, OP-23 and OP-16 readings print their after-values, and `python3 tools/skill_payload_budget.py` exits 0. |
| BC-8 | The cuts land without regressions: the final close runs no lane, the committed-evidence recovery test module is gone while asystent-2's `finding_guard.py check` stays at exit 0, and no subtraction lowers the whole-tree test count (v5 CR-01, CR-03; integrity). | v5 CR-01 prints `False` and CR-03 `0 False`; `python3 references/finding_guard.py check --root <fresh git clone --shared of asystent-2> --base HEAD` exits 0 with no `not-read recovery:` line; the whole-tree count at the closing head is not below the base's 5,628. |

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
Prowadź docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-goal.md według references/prototype-delivery-phase-machine.md i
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
