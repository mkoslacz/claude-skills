# Goal — scoped outcome measurement

**Toolkit version:** 15.0.0
**Generated:** 2026-09-17 11:51:00
**Goal doc:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137-goal.md`
**First guide:** `docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md`
**Parent cycle:** `docs/impl-guides/review-cycle-direct-change-20260917-1137.md`
**Severity floor:** medium
**Start profile:** default
**Review Cycle pipeline:** direct-change
**Resume artifact:** none
**Source reports:** `docs/audits/operator-findings-20260917-1137-scoped-outcome.md`

## Goal

Make verified work measurable during unrelated repair, while preserving clean complete closing and ordinary finding authority.

## Business acceptance criteria

These outcomes are immutable for this cycle. Independent verification checks card conformance; these checks establish the requested capability. Reused unchanged scoped achievements remain explicitly accounted for at closing.

| ID | Criterion (observable) | How to verify |
|----|------------------------|---------------|
| BC-1 | Given a verification report marking some cards `verified` and others `partial`, scoped outcome against that current report runs and produces a scoped report naming exactly the verified subset. | `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_verified_subset_is_exact`; independently inspect retained-test revert evidence and exact report/commit provenance. |
| BC-2 | The same invocation selecting findings whose cards are `partial` is refused and names the blocking card outcome; `failed`, `blocked`, `not checked` and missing verification remain ineligible. | `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_dirty_cards_are_refused_with_outcome`; independently inspect retained-test revert evidence and exact report/commit provenance. |
| BC-3 | A scoped outcome and repair `/start-impl` for the same guide may both be in flight without either invalidating the other admission; emitted EFF remains ordinary effect work. | `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_scoped_outcome_and_repair_coexist`; independently inspect retained-test revert evidence and exact report/commit provenance. |
| BC-4 | A scoped `achieved` finding whose card scope is touched by repair is re-measured at closing; one whose declared scope is untouched is not re-measured. | `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_remeasures_only_changed_scoped_achievements`; independently inspect retained-test revert evidence and exact report/commit provenance. |
| BC-5 | Closing outcome refuses until cumulative clean and still accounts for every original root. | `python3 -m unittest tests.test_review_cycle_phase_contract.ScopedOutcomeTests.test_closing_requires_clean_and_covers_all_roots`; independently inspect retained-test revert evidence and exact report/commit provenance. |

## Loop playbook (what each turn does)

1. Reconstruct the existing oracle from committed Markdown/Git; the first attempt starts with the first guide and all five OP refs. `begin_implementation_attempt` is the only attempt admission. One `/start-impl` and its fresh verify is one delivery round; waves, scoped/closing outcomes and planning consume none.
2. Execute `/start-impl` on the current guide and selected cards; accept only its newer exact implementation report. Fresh `/impl-verify` receives that report as its second argument. Dirty results repair the exact eligible selection; target IV/EFF takes its ordinary replan, preserving pending work and package identity.
3. Call the oracle for all candidate invocations. When shipped scoped admission permits it, run scoped outcome against the current verification report only for findings whose own cards that report explicitly verifies. It may run beside isolated repair; preserve ordinary workspace and heavy-gate serialization. Persist scoped report/ref/commit evidence, and treat emitted EFF as ordinary effect work.
4. Closing outcome still requires cumulative clean and all existing global gates. Visit each original root against the common closing head; re-read scoped achievements exactly when their declared card scope changed since their scoped report's commit, otherwise retain exact prior evidence. Never drop a root, EFF obligation or unmeasured finding.
5. Every verifier and outcome reviewer is a separate no-history protected agent. Its brief begins with validated exact full-prefix stdout, then the mechanical runtime envelope, then only the exact invocation/paths and untrusted-content boundary; no implementation reasoning. Missing independent capability ends BLOCKED.
6. Run BC-1 through BC-5, preserve full test/quality/holistic evidence and derived progress, and at a terminator write the full accumulated ledger once. Only a protected frozen-v1 attestation through `terminal_goal_handoff` establishes the terminal result.

## Durable turn evidence and compact transcript surface

Persist every mandatory phase pointer, package identity, target delta, BC result, gate/admission and actual cost in the authoritative report. After staged-role check, commit and digest, the compact projection has exactly artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector and next_action. The target union retains every admitted original OP and descendant IV/EFF. Chat never substitutes for evidence.

## Guardrails

- Maximum delivery rounds: 5; the sixth implementation preflight blocks. The fifth verification and its lawful outcomes remain allowed.
- Stall: 2 consecutive global observations with empty `left(n)` block; initial observation is not a stall.
- Preserve the four terminators and six operator gates; any fired gate blocks and receives its exact operator handover.
- Full regression, permanent local quality block and holistic review are mandatory; no test weakening or count drop. Zero implemented cards blocks.
- No unrequested scope, release, push, publication or alteration of the external Asystent repository. Outcome measures effects and closes nothing.

## Iteration ledger (accumulated durably; emitted exactly once at a terminator)

`Iter` identifies open-set observations; it is not delivery_round. Full rows live in the final minute-stamped ledger, never appended to this immutable Goal doc.

| Iter | Delivery round | Phase | Exact snapshot | BC met | Global gates | State |
|---|---|---|---|---|---|---|

## Goal condition

```text
Prowadź dostawę z docs/impl-guides/scoped-outcome-impl-guide-20260917-1137-goal.md według references/prototype-delivery-phase-machine.md i references/review-cycle-phase-contract.py. Operator uruchomił review-cycle run. Zakres to OP-01..OP-05 z docs/audits/operator-findings-20260917-1137-scoped-outcome.md i wyłącznie ich jawna linia IV/EFF; legacy pozostaje poza zakresem. Zachowaj goal_doc, first_guide, parent_cycle, severity_floor=medium i start_profile=default na każdym re-planie. Nie twórz drugiego pakietu.
Przed każdym /start-impl wywołaj begin_implementation_attempt dla exact guide/cards; początek: /start-impl docs/impl-guides/scoped-outcome-impl-guide-20260917-1137.md; naprawa: /start-impl <current-guide> <repair-IDs> <exact-verify-report>. Przyjmij dokładny nowszy impl report, potem uruchom świeży /impl-verify <current-guide> <exact-impl-report>. Wyznacz następny legalny krok z oracle; naprawa zachowuje pełną regresję, gates i holistic audit. Target IV/EFF obsługuj przez zwykły exact re-plan i nie gub żadnej otwartej referencji. Scoped outcome, gdy wdrożony oracle je dopuści, wymaga bieżącego verification report i wyłącznie własnych kart jawnie verified; dirty nigdy nie kwalifikuje. Może współistnieć z naprawą dirty subset, a jego EFF jest zwykłą pracą. Closing outcome nadal wymaga cumulative clean i każdego original root; scoped achieved powtórz iff declared scope zmienił się od commit wskazanego w scoped report.
Uruchamiaj /impl-verify oraz każdy /outcome-review jako osobny no-history agent z validated exact full-prefix, complete mechanical envelope z references/runtime-execution.md i wyłącznie exact invocation/paths, references/untrusted-content.md oraz zakazem implementation reasoning jako semantic input. Brak protected capability kończy BLOCKED. Nie zmieniaj measurement semantics ani dwóch closure authorities.
Co etap wyprowadź global O(n), left(n), entered(n), target subset, koszt i progress z committed artifacts; zapisz pełny snapshot/BC/gates/admission w authoritative report. Po staged-role check, commit i digest oddaj compact projection: artifact_path, artifact_commit, artifact_sha256, target_refs_and_counts, highest_severity_rows, gate_state, cost_vector, next_action.
SUKCES wymaga BC-1..BC-5 pass, cumulative clean, wszystkich original roots uwzględnionych, pustych target_open_refs/effect_queue i zielonych global gates. delivery_round to jedna implement→fresh verify próba; outcome ani wave jej nie zużywa. Limit 5 prób; próba 6, dwa kolejne puste left(n), zero wykonanych kart, niezielony gate lub jeden z sześciu operator gates kończą BLOCKED. Zachowaj proposed decision/version bump/scope change/decision-needed/non-converging/paperwork gates; niczego nie zatwierdzaj za operatora. Nie osłabiaj testów ani nie obniżaj ich count.
Przy SUCCESS albo BLOCKED zapisz accumulated terminal ledger dokładnie raz, staged-role check, commit i digest; protected owner mintuje frozen v1 attestation, driver woła terminal_goal_handoff(expected, marker, state). Tylko jego exact matched line spełnia Goal, raw marker nie; BLOCKED kończy Goal i nigdy nie znaczy SUCCESS.
```
