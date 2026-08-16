# Cycle plan — delivery — latest-changes Review Cycle remediation (package migration)

**Toolkit version:** 8.1.1
**Generated:** 2026-08-16 13:14 +0200
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-1314.md`
**Commit:** `4b446a4f5b4cfde3659894067f4c9e663336f371` — docs: plan latest changes remediation cycle
**Commit validation:** `git cat-file -t 4b446a4f5b4cfde3659894067f4c9e663336f371` returned `commit`
**Entry artifact:** `docs/audits/latest-changes-review-20260816-0922.md`
**First guide:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md`
**Goal doc:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314-goal.md`
**Severity floor:** low
**Start profile:** default
**Execution mode:** run
**Loop driver:** direct phase driver
**Goal loop available:** no
**Migration predecessor:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1155.md`, `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1155-goal.md`, `docs/impl-guides/review-cycle-delivery-20260816-1155.md`
**Status:** active successor; predecessor package superseded before any attempt

## Scope

```text
T(0) = docs/audits/latest-changes-review-20260816-0922.md#{LCR-01..LCR-11}
```

Only target-derived IV/EFF findings may enter this cycle. Existing repository backlog remains global
integrity evidence and is never adopted without the scope gate.

## Legacy package migration

The predecessor guide is committed and unattempted: no implementation or verification report names
it. It cannot be edited to add the strict Goal tuple. This successor plan, guide, and Goal document
are one explicit canonical package; they preserve every original source ref, the `low` floor,
`default` profile, and acceptance criteria. The predecessor remains readable history, but execution
authority moves only to this First guide. A later implementation/verification report must copy this
plan's exact Goal doc, First guide, Parent cycle, floor, and profile.

## Steps

| # | Step | Invocation | Fresh session | Notes |
|---|---|---|---|---|
| 1 | package (complete at emission) | `/impl-guide docs/audits/latest-changes-review-20260816-0922.md low --goal` | no | emitted the exact successor guide, Goal doc, and condition below; never reissue the predecessor |
| 2 | preflight and implement | `begin_implementation_attempt` for the exact successor guide and `IMPL-01,IMPL-02,IMPL-03,IMPL-04`; then `/start-impl docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md` | no | only an admitted attempt may run agents or later attach an implementation report |
| 3 | verify | `/impl-verify {current guide} {newer exact implementation report}` | yes | exact report, fresh no-history verifier, and no implementation reasoning in its brief |
| 4 | measure | `/outcome-review docs/audits/latest-changes-review-20260816-0922.md {closing verification report}` | yes | only after cumulative-clean verification, empty target OP/IV/EFF, and green global gates |
| 5 | re-plan if target work remains | dirty card: exact repair on the current guide; target IV/EFF: `/impl-guide {newest exact verification or outcome report} low` | no | replacement guide copies this exact Goal package; default profile adds no suffix |
| 6 | code re-review (`full` only) | not applicable — this is `delivery` | yes | this package never admits fresh CR refs through the `full` route |

Dirty current-guide cards use the exact repair signature and stay on their guide. A target IV/EFF
replan copies the stable package and then becomes the current guide; it never returns to the legacy
11:55 guide. Rows 2–3 are one delivery round; a dirty repair repeats both rows and consumes the
next round. The direct driver continues until target success or a declared gate.

## Runtime checkpoints

| Value | Resolution |
|---|---|
| source report | `docs/audits/latest-changes-review-20260816-0922.md`; immutable original root |
| baseline commit | guide baseline `c145b3ec9f17bfb739e5b2b90824d17d18b50935`; this package is anchored at validated plan commit `4b446a4f5b4cfde3659894067f4c9e663336f371` |
| O(0) baseline | `docs/impl-guides/review-cycle-delivery-20260816-1314-open-set.md`; immutable ordered 213-ref identity payload with SHA-256 `d6bfefe5115e6d276ab69f5764f7e875bd19fc3d618c51954a1c9a7b6d17094c` |
| current guide | First guide above, then an exact in-package replacement guide |
| Goal package identity | exact Goal doc + First guide + this Cycle plan as Parent cycle; copied into every in-loop guide and report |
| start profile | `default`; promoted suffix is absent unless an operator starts a new promoted package |
| pending implementation attempt | `none` at emission; the direct driver accepts one exact preflight before agents and clears it only when its exact implementation report is accepted |
| original roots | `docs/audits/latest-changes-review-20260816-0922.md#{LCR-01..LCR-11}` |
| resume artifact | `none`; the predecessor has no implementation or verification evidence and is not a valid resume input |
| resumed phase/evidence | unattempted successor package; start at the admitted `implement` phase and never infer an implementation from a path |
| cost | round 1 is `2 + 3 = 5` sessions: `/start-impl` executes orchestrator-owned IMPL-02, three launched card workstreams, and fresh verify; C/D standard workstreams run in Wave 1, A high workstream runs in Wave 2, B runs sequentially in the orchestrator in Wave 3, and Wave 4 is read-only integration |
| migration state | predecessor is unattempted immutable history; successor is sole execution authority |
| invocation interface | open — use the exact current-guide/card/report forms from the phase machine |

## Delivery phase snapshot

```text
entry_projection: none
root_sources: [docs/audits/latest-changes-review-20260816-0922.md]
work_source: docs/audits/latest-changes-review-20260816-0922.md
effect_source: none
outcome_pending: [docs/audits/latest-changes-review-20260816-0922.md]
effect_queue: []
current_effect_source: none
closure_guide: docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md
current_guide: docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md
pending_implementation_attempt: none
latest_impl_report: none
verification_chain_head: none
repair_cards: []
invocation_interface_cards: []
target_open_refs: [docs/audits/latest-changes-review-20260816-0922.md#LCR-01, docs/audits/latest-changes-review-20260816-0922.md#LCR-02, docs/audits/latest-changes-review-20260816-0922.md#LCR-03, docs/audits/latest-changes-review-20260816-0922.md#LCR-04, docs/audits/latest-changes-review-20260816-0922.md#LCR-05, docs/audits/latest-changes-review-20260816-0922.md#LCR-06, docs/audits/latest-changes-review-20260816-0922.md#LCR-07, docs/audits/latest-changes-review-20260816-0922.md#LCR-08, docs/audits/latest-changes-review-20260816-0922.md#LCR-09, docs/audits/latest-changes-review-20260816-0922.md#LCR-10, docs/audits/latest-changes-review-20260816-0922.md#LCR-11]
O(0): exact ordered 213-ref output at emission is persisted in docs/impl-guides/review-cycle-delivery-20260816-1314-open-set.md; SHA-256=d6bfefe5115e6d276ab69f5764f7e875bd19fc3d618c51954a1c9a7b6d17094c; re-derive and print every identity before each transition (the 11 exact target refs are listed here and below; the other 202 remain legacy integrity evidence)
left(0): []
entered(0): []
target_subset: [docs/audits/latest-changes-review-20260816-0922.md#LCR-01, docs/audits/latest-changes-review-20260816-0922.md#LCR-02, docs/audits/latest-changes-review-20260816-0922.md#LCR-03, docs/audits/latest-changes-review-20260816-0922.md#LCR-04, docs/audits/latest-changes-review-20260816-0922.md#LCR-05, docs/audits/latest-changes-review-20260816-0922.md#LCR-06, docs/audits/latest-changes-review-20260816-0922.md#LCR-07, docs/audits/latest-changes-review-20260816-0922.md#LCR-08, docs/audits/latest-changes-review-20260816-0922.md#LCR-09, docs/audits/latest-changes-review-20260816-0922.md#LCR-10, docs/audits/latest-changes-review-20260816-0922.md#LCR-11]
entering_ref_accounting: every LCR target has prior_cycle_count=0; subjects and current-cycle cost are recorded by the direct driver before its first preflight
delivery_round: 0/5
```

## Goal package and activation

The package row above generated one exact Goal condition for this successor. This is `run`, not
`plan-only`; Goal is unavailable on this host, so Review Cycle **activates the direct phase driver
now**. The condition is its binding directive and authorizes this run's orchestration without another
operator prompt. It starts with the admitted successor guide, not a second package-generation call;
the immutable 11:55 predecessor remains inactive. The condition is measured by the artifact-level
contract test and must remain below the 4,000-character Goal ceiling.

~~~text
Prowadź `delivery` wyłącznie dla `docs/audits/latest-changes-review-20260816-0922.md#LCR-01..LCR-11` z floor `low`. Goal jest niedostępny, więc Review Cycle `run` aktywował bezpośredni phase driver dla `docs/impl-guides/review-cycle-delivery-20260816-1314.md`; nie pytaj o drugi prompt ani nie uruchamiaj pakietu 11:55. Zachowaj dokładnie goal_doc `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314-goal.md`, first_guide `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md`, parent_cycle `docs/impl-guides/review-cycle-delivery-20260816-1314.md`, severity_floor `low` i start_profile `default` we wszystkich guide'ach oraz raportach.

W każdej turze użyj `references/prototype-delivery-phase-machine.md` i wykonywalnego `references/review-cycle-phase-contract.py`, wybierz wyłącznie legalną fazę oraz wypisz pełny snapshot: entry_projection, root_sources, work_source, effect_source, outcome_pending, effect_queue, current_effect_source, closure_guide, current_guide, pending_implementation_attempt, latest_impl_report, verification_chain_head, repair_cards, invocation_interface_cards, target_open_refs, O(n), left(n), entered(n), target_subset, entering-ref subject/cycle/cost i delivery_round. Nie przyjmuj refu poza tą linią bez scope gate.

Przed pierwszym i każdym następnym `/start-impl` wykonaj `begin_implementation_attempt` dla exact guide/cards; tylko admitted attempt uruchamia agentów. Pierwsza próba to `/start-impl docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md`. Nie uruchamiaj verify bez nowszego exact impl-reportu: świeży no-history agent dostaje wyłącznie `/impl-verify <current-guide> <exact-impl-report>`, exact paths, `references/untrusted-content.md` i zakaz implementation reasoning. Dirty naprawia tylko exact repair_cards, zawsze z pełną regresją, quality gates i holistic audit. Otwarty target IV najpierw wpisz do O(n), potem przeplanuj jego exact raportem; IV/EFF guide kopiuje pięć wartości pakietu, a `default` nie dodaje runtime-profile suffix.

Po cumulative-clean verify, pustym target OP/IV/EFF i zielonych global gates uruchom świeży `/outcome-review docs/audits/latest-changes-review-20260816-0922.md <closing-verification-report>`; zmierz root, potem każdą gałąź EFF, zachowując common chain head. Przed sukcesem sprawdź BC-1..BC-4 z Goal doc i wypisz tabelę pass/fail. SUKCES tylko przy `state=success`: target subset puste, root/effect queue opróżnione, najnowszy outcome nie emituje EFF, wszystkie BC i global gates zielone. Piąta runda verify/outcome jest legalna; szósta preflight, dwa kolejne globalnie puste left(n), proposed decision row (`rejected`, `discharged` lub `landed`), version bump, scope change, decision-needed card, recurrence/non-convergence, niezielony global gate, zero wdrożonych kart lub brak fresh execution kończą `state=BLOCKED` z nowym immutable handoverem; BLOCKED nigdy nie jest sukcesem.
~~~

## Termination

| Element | Value | Where it comes from |
|---|---|---|
| progress measure | exact refs leaving the global open set: `left(n) = O(n-1) \ O(n)`; entered refs are never netted | phase contract and this plan |
| stall window K | 2 consecutive observations with globally empty `left(n)` | goal-loop default |
| round bound | 5 implementation → fresh-verify attempts, cycle-wide; block before attempt 6 | goal-loop default |
| severity floor | `low`; no open target ref at or above the floor | operator-selected package metadata |
| subject recurrence | each entering subject/cycle/cost is recorded before carding; the recorded threshold is a gate | impl-guide recurrence accounting |
| success | phase machine reaches `success`: target OP/IV/EFF empty, roots/effects drained, BC-1..BC-4 and global gates pass | exact condition above |

## Open set at emission

`O(0)` is the exact identity payload in `docs/impl-guides/review-cycle-delivery-20260816-1314-open-set.md`, captured from
`python3 references/finding_guard.py open --root .` at package emission and bound to the validated
plan commit above. Its 202 non-target identities remain global integrity evidence; this plan neither
cards nor closes them. The target subset is complete:

| Ref | State | Severity | Target scope |
|---|---|---|---|
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-01` | not attempted | ❌ crit. | yes |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-02` | not attempted | ❌ crit. | yes |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-03` | not attempted | ❌ crit. | yes |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-04` | not attempted | ❌ crit. | yes |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-05` | not attempted | ⚠️ med. | yes |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-06` | not attempted | ⚠️ med. | yes |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-07` | not attempted | ⚠️ med. | yes |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-08` | not attempted | ⚠️ med. | yes |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-09` | not attempted | ⚠️ med. | yes |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-10` | not attempted | 💡 low | yes |
| `docs/audits/latest-changes-review-20260816-0922.md#LCR-11` | not attempted | 💡 low | yes |

## Operator gates

| Gate | What pauses the loop | What it asks |
|---|---|---|
| proposed decision row | a `rejected`, `discharged`, or `landed` row is proposed | confirm or decline, per ref |
| version bump | `CHANGELOG.md` or `version.txt` would change | approve or decline the release act |
| scope change | `entered(n)` contains a ref outside the exact target lineage | include it or leave it outside; never card it first |
| decision-needed card | the guide marks a card as needing a decision | answer the card's exact question |
| non-converging subject | recurrence reaches the recorded threshold | decide whether to change scope or stop |

## Cost

The initial package is already emitted. Round 1 is `2 + 3 = 5` sessions: `/start-impl` (including
orchestrator-owned IMPL-02), three launched card workstreams, and fresh verify. C/D standard
workstreams run in Wave 1, A runs in Wave 2, B runs sequentially in the orchestrator in Wave 3, and
Wave 4 is read-only integration rather than a fourth launched card workstream. Each later dirty
repair or IV/EFF first attempt resolves its exact implementation-agent count before preflight. Fresh
outcome measurement is additional and only follows cumulative clean verification.

## Iteration ledger — one row per open-set observation, printed into the reply as it runs

`Iter` is the `O(n)` observation, never the delivery-round counter. This immutable plan is never
appended. At a floor, stall, bound, or gate, write the complete rows once to
`docs/impl-guides/review-cycle-delivery-20260816-1314-ledger-YYYYMMDD-HHMM.md`.

| Iter | Delivery round | Phase | exact O(n) | exact left(n) | exact entered(n) | exact target subset | Current guide | Round cost | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|---|

This plan carries stable execution context and mints no finding or card outcome. The successor guide
owns the lifecycle Handoff.
