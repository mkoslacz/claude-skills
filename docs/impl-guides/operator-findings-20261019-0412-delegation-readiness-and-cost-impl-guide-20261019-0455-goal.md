# Goal — delegation, readiness and cost

**Toolkit version:** 16.3.1
**Generated:** 2026-10-19 04:55 CEST
**Goal doc:** `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261019-0416.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md`, `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md`

## Goal

A Review Cycle delivers through the public toolkit, on Claude and Codex alike, without hand-run workarounds, skipped checks or paid verifications lost to defects that readiness, transport or validation could have caught first — bundles B1–B9 of the operator's backlog, the research-helper route and the 16.3.1 round's own close defects (`docs/audits/operator-findings-20261019-0412-delegation-readiness-and-cost.md` B-01 to B-15).

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is verified by impl-verify; these verify the emergent outcome. Each "How to verify" runs the named source findings' own `Read how` cells (copied verbatim into the first guide's `#### Reading at guide time`) at the closing verification-chain head and compares each with its after-value; the integrated whole-tree gate and the published quality block pass at that head.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A delegated Codex wave closes through `close-round` with no per-round pending-check rule, no hand-run integration, no hand-moved records and no `--skip honouring`: an altered relay or an executor-declared failure starts `fix`, a pending-only card reads `OK`, a cross-session resume passes honouring under its launch act, a later same-wave run integrates on the named earlier close, a base control is admitted, a resumed pipeline is retained, and one wave gate admits a proven same-agent re-delivery (B-02, B-03). | OP-01 to OP-07 and `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-02` readings print their after-values; the next delegated wave's executor report marks pending-only cards `OK` against its writer-check ledger (A-02). |
| BC-2 | A report the verifier must block is refused by readiness at every hook — draft and signer, `--before-verifier`, the protected payload — before any paid dispatch: a missing, prose or bare-code wave-gate entry, a wrongly skipped wave, an absent measurement supplement a reader adjudication owes, an unrecognised supersession sentence; and a committed report that omitted its supplement has a public same-attempt successor (B-04). | OP-08 to OP-12 readings print their after-values; `report_preflight.py --before-verifier` and `context_packet.py protected-payload` refuse OP-08's descriptive report before any launch. |
| BC-3 | Continuation, ledger and outcome replay read exactly what their producers admit: chained grants, a planned row after a repair, a ledger-like file committed later, fenced or closing ledger copies, a quoted package document, a committed scoped outcome, a reused scoped achievement at closing, and a direct-only IV replan beside a queued scoped EFF (B-05, B-06). | OP-13 to OP-20 readings print their after-values. |
| BC-4 | The protected Codex verifier route serves a repository of any size without losing paid time: the same-head descriptor is a bounded digest, an oversized turn is refused before `thread/start`, the same-head re-probe runs under the run's recorded environment, the owner's time starts at its turn, an interrupted owner names the fresh route, the documented scoped outcome launches, and a capacity shortfall is refused before any owner turn (B-07, B-09). | OP-21 to OP-25 and OP-29 readings print their after-values. |
| BC-5 | Validation before semantic work costs one derivation per frozen subject: collection coverage reads one memoized diff per commit pair, a repeated identical derivation starts no Git process, and a review-evidence build measures its range once (B-08). | OP-26, OP-27 and OP-28 readings print their after-values. |
| BC-6 | Plan ownership, PHPUnit identity and diagnostics are expressive and truthful: the template's integration wave and a record-only `none` cell pass plan ownership, a PHPUnit data-set prediction in PHPUnit's own form matches, and the skip and temp-root reasons state only what was established (B-10, B-11, B-12). | OP-30 to OP-34 readings print their after-values. |
| BC-7 | A read-only research, code-mapping or drafting helper resolves an advisory `standard/default` route on both runtimes, and every judged route resolves as before (B-14). | OP-35's reading prints its after-value. |
| BC-8 | The 16.3.1 round's own close defects are gone: a final `close-round`'s gate-run records are reusable by the next verifier, `launch-verify` and the operator-acts step read the head every collection reaches, a card's shared reading command yields one required reading, and a promoted-profile package's Codex terminal owner resolves the pair the operator decided for IV-01 (B-15). | OP-36, OP-37 and OP-38 readings and `docs/impl-guides/operator-findings-20261016-0502-spa-consumer-delivery-gaps-impl-guide-20261016-0504-verify-report-20261019-0203.md#IV-01`'s reading print their decided after-values. |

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
5. In a fresh session run `/outcome-review <current root or effect source> <closing chain head>`.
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
Prowadź docs/impl-guides/operator-findings-20261019-0412-delegation-readiness-and-cost-impl-guide-20261019-0455-goal.md według references/prototype-delivery-phase-machine.md i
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
