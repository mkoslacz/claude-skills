# Goal — self-closing delivery and consumer routes

**Toolkit version:** 16.4.0
**Generated:** 2026-10-20 15:19 CEST
**Goal doc:** `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261020-1437.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md`, `docs/audits/pragmatic-review-report-v3.md`

## Goal

A delegated wave closes itself through toolkit commands and catches its regressions at the wave that caused them, the report kit and the reachability of a reading are toolkit work rather than hand work, and the SPA and asystent-2 consumer routes (global-gate resumption, another artifact root, a pruned native rollout) run on the toolkit alone (`docs/audits/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes.md` B-01 to B-15), while the close pipeline sheds the steps and duplicate checks that never earned their keep (`docs/audits/pragmatic-review-report-v3.md` CR-01 to CR-06).

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is verified by impl-verify; these verify the emergent outcome. Each "How to verify" runs the named source findings' own `Read how` cells (copied verbatim into the first guide's `#### Reading at guide time`) at the closing verification-chain head and compares each with its after-value; the integrated whole-tree gate and the published quality block pass at that head.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A delegated wave with one executor-`FAILED` card and one dead launcher closes through `wave_driver.py` commands only, with no collection or capture assembled by hand: a report header with trailing text or a verbatim repeat is read, a died wrapper's retry needs no hand-written sidecar, `retain` classifies a launcher that relayed no receipt from the wrapper's own files, admission is per card, and the `readings` step reads the toolkit-root lead, records each reading's exit and can be skipped (B-01, B-14). | OP-01, OP-02, OP-03, OP-05 and OP-06 readings print their after-values (OP-06's composite D14 clause, which measured the rejected OP-04, is superseded by CR-04), and `python3 -m unittest tests.test_wave_driver.SelfClosingWaveTests.test_a_failed_card_and_a_dead_launcher_close_by_toolkit_commands_only` passes. |
| BC-2 | Every non-final `close-round` runs the integration lane over the transitive importer closure of the paths its wave changed, helpers included, and stops before the next wave on a failure; the final close does not repeat a lane measured at the same head and range (B-03). | OP-07 and OP-08 readings print their after-values, and the first guide's executing close-round test for OP-07 passes. |
| BC-3 | One toolkit command generates the drafter's and the signer's briefs and launch scripts, and the renderer always emits the mandatory header-only `## Card walk` table (B-04). | OP-09 and OP-10 readings print their after-values, and `round_close.py report-kit` over a fixture guide writes briefs naming every card ID and the mandatory tables, with no placeholder left and each script carrying its brief's digest. |
| BC-4 | A bespoke reading whose `Value at emission` predicts an after-value is refused at emission unless it declares a positive control that printed that after-value, within the trigger the operator decides for item 4 (B-05). | OP-11's reading prints its after-value. |
| BC-5 | A cycle that stops at the global gate has an operator route: `round_close.py resume` admits one committed resource or report-readiness resumption act per blocked verification, native `resume` succeeds on the read-only SPA docs clone, and the supersession refusals name the canonical ending (B-06, B-08). | OP-12, OP-13 and OP-14 readings print their after-values. |
| BC-6 | `launch-outcome` and `launch-verify` serve a repository whose artifact root is `docs/plumbrule/` and refuse a bad input before any step or gate runs: canonical and physical paths both pass, `--collection` with `--capture` is refused first, a stale model cache is refused first, and a non-SHA `--capture-base` is refused before any gate (B-09, B-13). | OP-15, OP-16, OP-17, OP-18 and OP-22 readings print their after-values; Business-verify runs `wave_driver.py launch-outcome` on a shared clone of asystent-2 (artifact root `docs/plumbrule/`) with no wrapper and records that it passes the source-tuple stage. |
| BC-7 | The operator can open each delegated worker's Codex thread from a printed `codex://threads/<id>` link, and G-01's wording is amended by a register row rather than an edit (B-10, B-11). | OP-19 and OP-20 readings print their after-values. |
| BC-8 | A committed not-read recovery stays readable after its native rollouts are pruned, while an unpublished draft still re-reads them live: `finding_guard.py check` on asystent-2 exits 0 with the rollout absent (B-15). | OP-23 and OP-24 readings print their after-values. |
| BC-9 | Each close-time invariant has one owner and the close runs no step that never ran: `close` has no `install`, `prepare-next` or `re-test` step and no `--no-install`, `--next` or `--retest` option; `collect` alone judges ownership overlap; honouring reads the executor's session from the launcher record `retain` kept, so a launcher that chained `wait` or rewrote a path passes without `--skip honouring`; `integrate` keeps its ancestry check without the base-equality refusal or `--after-close`; and no subtraction lowers the whole-tree test count (CR-01 to CR-06; B-12's chained-launcher case). | CR-01 to CR-06 readings print `False` for every key, and the whole-tree test count at the closing head is not below the count at the guide's base. |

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
Prowadź docs/impl-guides/operator-findings-20261020-1434-self-closing-delivery-and-consumer-routes-impl-guide-20261020-1519-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-9; nie osłabiaj testów.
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
