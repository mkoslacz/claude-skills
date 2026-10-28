# Goal — 16.9.0 part 2: wave close, delegated admission, native continuation, writer provenance, one report author and evidence assembly (pragmatic reviews v23 to v30)

**Toolkit version:** 16.8.3
**Generated:** 2026-10-28 08:30:00
**Goal doc:** `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830-goal.md`
**First guide:** `docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20261028-0830.md`
**Severity floor:** low
**Start profile:** default
**Round bound:** 5
**Review Cycle pipeline:** delivery
**Resume artifact:** none
**Source reports:** `docs/audits/pragmatic-review-report-v23.md`, `docs/audits/pragmatic-review-report-v24.md`, `docs/audits/pragmatic-review-report-v25.md`, `docs/audits/pragmatic-review-report-v26.md`, `docs/audits/pragmatic-review-report-v27.md`, `docs/audits/pragmatic-review-report-v28.md`, `docs/audits/pragmatic-review-report-v29.md`, `docs/audits/pragmatic-review-report-v30.md`

## Goal

16.9.0 ships with these properties, beside part 1's:
- A delegated wave closes without repeating the full gate, a card that failed only inside the writer sandbox is admitted by the orchestrator's own re-measurement, and the delegated pipeline's briefs, returns and corpus-row rule no longer refuse correct work.
- A consumer committing its gate-reuse boundary during a wave is told the route that admits it, and a multi-round cycle assembles its writer evidence without hand-built captures.
- The verifier's PHPUnit probes are not refused because a repository vendors a JavaScript test.
- A native writer survives a context compaction without losing its work, and an operator budget recovery is told its cause and route.
- A repair that restores a planned writer's paths no longer blocks verification, and one standard/default author writes every implementation report.
- The lifecycle rules state the scope the guard enforces, and an identity refusal names its value.

Each property is reached by a subtraction or a narrow fix that the eight roots priced: `docs/audits/pragmatic-review-report-v23.md` (`CR-01`..`CR-04`; `docs/audits/operator-decisions-20261027-1335-v23-lane-reversal-and-queue.md#G-116`), `docs/audits/pragmatic-review-report-v24.md` (`CR-01`, `CR-02`), `docs/audits/pragmatic-review-report-v25.md` (`CR-01`, `CR-02`), `docs/audits/pragmatic-review-report-v26.md` (`CR-01`), `docs/audits/pragmatic-review-report-v27.md` (`CR-01`..`CR-03`), `docs/audits/pragmatic-review-report-v28.md` (`CR-01`; `docs/audits/operator-decisions-20261027-1945-v24-v28-queue.md#G-118`), `docs/audits/pragmatic-review-report-v29.md` (`CR-02`) and `docs/audits/pragmatic-review-report-v30.md` (`CR-01`, `CR-02`).

## Business acceptance criteria

These are goal-level and immutable for the whole loop. They are NOT per-card DoD — per-card DoD is verified by impl-verify; these verify the emergent outcome. Each "How to verify" for BC-1 to BC-6 runs the named source findings' own `Read how` cells, as the first guide's `#### Reading at guide time` copies and expands them, at the closing verification-chain head. It compares each with its after-value. The integrated whole-tree gate and the published quality block pass at that head.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | A delegated wave closes without repeating the full gate: a non-final `close-round` runs no clone and no integration lane. A card the executor declared FAILED is admitted when the orchestrator's own re-measurement at the card commit exits 0 and is refused exactly as before without one. The fix stage is told the commit-subject card-list grammar, the no-delivery return names the `--decisions` relaunch, and a measure-only last card takes the corpus row at the last committing card (v23 `CR-04`, `CR-03`; v26 `CR-01`; v27 `CR-01`; v29 `CR-02`). | v23 `CR-04`'s reading prints `non-final lane planned: False`; IMPL-3's production-effect replay for `IMPL-16` prints `refusals: []` and v23 `CR-03`'s reading, which supplies no re-measurement, prints its value at emission byte for byte (`#G-117`); v26 `CR-01`'s, v27 `CR-01`'s and v29 `CR-02`'s readings exit 0. |
| BC-2 | The integration owner's ownership refusal names the existing `--integration-path`/`--integration-repair` route, and `references/full-measurements.md` names v2 `receipt_roles`. `launch-outcome` derives the lifecycle gaps between rounds and each launch-verify final owner carries its head, and `close-round` captures orchestrator commits made before integration (v23 `CR-01`; v30 `CR-01`, `CR-02`). | v23 `CR-01`'s reading prints exactly `minimal_edit: pass --integration-path .plumbrule/full-gate-boundary.json and --integration-repair .plumbrule/full-gate-boundary.json=<reason> to close or close-round; the guide stays unchanged`; v30 `CR-01`'s and `CR-02`'s readings exit 0. |
| BC-3 | A PHPUnit probe validates in a repository holding a vendored JavaScript test, while a Python or Node prediction naming no test is still refused (v23 `CR-02`). | v23 `CR-02`'s reading exits 0 and its `php-nojs` control exits 0. |
| BC-4 | A native writer continues after a context compaction behind its retained first admission, with every first-start refusal kept; an operator budget amendment's refusal names its cause and the `observe` route, and `implement` is a pending implementation (v24 `CR-01`, `CR-02`). | v24 `CR-01`'s reading exits 0; v24 `CR-02`'s reading exits 0. |
| BC-5 | A repair writer restoring a planned writer's paths no longer blocks verification, while an unattributed, unrestored or unread path still refuses. One standard/default author drafts, decides and signs a report of any size or outcome, committed reports keep validating, and the author brief names a `--report` draft and keeps its `authorship` (v25 `CR-01`, `CR-02`; v28 `CR-01`). | v25 `CR-01`'s reading exits 0 and its consumer reading on Litoralul's merged collection at `1e7b08998e0294ac659e4aeefd3c7a0f1266a947` prints `ADMITTED`; v28 `CR-01`'s reading exits 0 and its supplementary reading over c19's report prints `19 ['failed', 'implemented'] single_author_class = True`; the first guide's committed-report reading prints `refused: 0`; v25 `CR-02`'s reading exits 0. |
| BC-6 | The immutability rule states the five-field Handoff scope the guard enforces, and a comma-joined identity's refusal names the offending value (v27 `CR-02`, `CR-03`). | v27 `CR-02`'s and `CR-03`'s readings exit 0. |
| BC-7 | The batch lands without regressions: no test is weakened, a deleted test is deleted only with its subject, the context figures are re-recorded, and the release gate stays green (integrity). | The only deleted test methods are the ones IMPL-4's and IMPL-13's implementation reports name with their deleted subject or surviving cover. The whole-tree count at the closing head is not below the package base's count (`Ran 5813 tests` at `6d48a0125a1be7d6a7996a16fac1325f327fcd34`) minus that named set. Every command of `CLAUDE.md`'s published quality block exits 0 at that head, `tests.test_skill_behaviour` among them, and `python3 references/finding_guard.py check --root . --base HEAD` exits 0. |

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
Prowadź docs/impl-guides/pragmatic-review-report-v23-impl-guide-20261028-0830-goal.md według references/prototype-delivery-phase-machine.md i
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
zwykłą regułą kart; resztę przenieś z dowodem. Zapisz pass/fail BC-1..BC-7; nie osłabiaj testów.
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
