# Cycle plan — direct change — convergent delivery, product-complete prototypes, and researched intake

**Toolkit version:** 7.2.0
**Generated:** 2026-08-08 12:59:48 +0200
**Commit:** `c455deb110278b016eb6dbe29249a9f2a24e26b1` — chore: release v7.2.0
**Commit validation:** `git cat-file -t c455deb110278b016eb6dbe29249a9f2a24e26b1` returned `commit`
**Branch:** `main`
**Entry artifact:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md`
**Goal loop available:** yes — a bounded handoff is emitted below; no goal run was started by this plan
**Status:** planned; this artifact invokes no delivery skill and mutates no implementation target

## Scope

**Route:** `direct-change`

**Target:** `.` — the Review Cycle state machine and delivery handoffs, Design Prototype product/use-case contracts and executable checks, and researched conversational intake in `impl-guide` and `review-cycle`

**Supporting evidence:** current contracts named in the entry report; read-only SPA CZ Admin evidence at `/Users/mkoslacz/Workspaces/claude/spa-cz-admin-app`. The SPA repository is evidence only and is excluded from implementation because it contains unrelated active work.

**Target set at emission:**

```text
T(0) = {
  docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-01,
  docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-02,
  docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-03,
  docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-04,
  docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-05
}
```

Only an `IV-nn` or `EFF-nn` with an exact `Source:` chain to a member of `T(0)`
enters the target lineage. The other 200 open findings remain visible in `O(0)` as legacy
integrity evidence and never enter this plan without an operator scope decision.

## Artifact pointers

These are exact paths derived from Markdown handoffs, not a sidecar state store.

| Pointer | Initial value | Update rule |
|---|---|---|
| `root_source` | entry artifact | immutable |
| `work_source` | entry artifact | newest target verification report with plannable `IV-nn`, or newest outcome report with `EFF-nn` |
| `effect_source` | entry artifact | newest outcome report that emitted target `EFF-nn`; never reset to the root |
| `closure_guide` | deferred to step 1 | guide that directly plans the current `effect_source` |
| `current_guide` | deferred to step 1 | guide currently implemented; an IV repair guide may temporarily replace it |
| `latest_impl_report` | deferred to each implementation attempt | exact implementation report emitted by that attempt |
| `verification_chain_head` | deferred to each verification | newest report whose `Source:` chain retains prior scoped verification evidence |
| `repair_cards` | empty | exact failed, partial, or blocked target cards from the latest attempted scope, plus prior cards whose declared scope was actually changed |
| `invocation_interface_cards` | deferred to phase 1 | exact guide cards whose DoD changes the `start-impl` or `impl-verify` invocation interface; record all of them before implementation |
| `target_open` | `T(0)` | exact open refs in target lineage from the public lifecycle graph |

## Runnable phase machine

| Phase | Invocation | Fresh session | Transition rule |
|---|---|---|---|
| 1. Plan current work | `/impl-guide {work_source} low` | no | print the exact guide path; set both `closure_guide` and `current_guide` when planning an effect source |
| 2. Implement | first attempt: `/start-impl {current_guide}`; repair: use the bootstrap below until every `invocation_interface_card` is independently verified and its phase-contract tests are green, then `/start-impl {current_guide} {repair card IDs} {latest verification report}` | no | every repair names only `repair_cards` and the exact feedback report; capture the exact new implementation report |
| 3. Verify conformance | use the bootstrap below until every `invocation_interface_card` is independently verified and its phase-contract tests are green, then `/impl-verify {current_guide} {latest_impl_report}` | yes | inspect only cards attempted in that exact report and prior verified cards whose declared scope changed; mark the rest `not checked`; always run the complete regression, quality gates, and holistic consistency audit |
| 3a. Dirty, directly repairable | return to phase 2 with exactly `repair_cards` | no | no outcome measurement; a new implementation report is mandatory before every new verification |
| 3b. Dirty, new IV work | `/impl-guide {verification_chain_head} low`, then phases 2–3 for only target IV lineage | no | after the auxiliary repair verifies clean, refresh the closure chain for the guide that closes `effect_source`; never import unrelated IVs |
| 4. Measure effect | `/outcome-review {effect_source} {verification_chain_head}` | yes | legal only when the cumulative verification chain proves every target card for the current effect source verified, no target IV remains, and the full regression is green |
| 4a. Unmet effect | set both `work_source` and `effect_source` to the exact new outcome report, then return to phase 1 | no | the next guide contains only emitted EFF findings; achieved effects emitted no EFF and therefore cannot re-enter later outcome scope |
| 4b. Effect achieved | finish | — | legal only when the outcome report emits no target EFF and all source acceptance readings pass |

### Bootstrap until the new invocation contract is verified

The first implementation attempt uses only today's supported signatures. After phase 1, record every
exact guide card whose DoD changes either invocation interface as `invocation_interface_cards`. Until
all of those exact cards are independently verified and the phase-contract acceptance tests are
green, a repair opens the exact latest verification report as feedback in the
surrounding session, prints `Verification feedback: {exact path}`, and invokes
`/start-impl {current_guide} {repair card IDs}`. Verification opens the exact latest implementation
report in the surrounding fresh session, prints `Implementation report under test: {exact path}`,
and invokes `/impl-verify {current_guide}`. The report paths are mandatory evidence, not invented
positional arguments. Only after that complete interface-card set and its tests are green do later
rounds switch to the exact target invocations in phases 2 and 3. A verified card for only one
interface cannot enable the other; the bootstrap remains available for every unfinished interface.

The repaired contract must make this same phase machine authoritative in
`review-cycle/SKILL.md`, `references/goal-loop.md`, the four delivery skills, lifecycle
semantics, examples, and tests. A limit, stall, recurrence gate, scope gate, or operator decision
returns `blocked` with exact pointers and sets; it never satisfies success.

## Implementation workstreams

| Workstream | Findings | Required change |
|---|---|---|
| A — convergent delivery | OP-01, OP-02 | Implement the clean/dirty phase machine; exact implementation-feedback binding; cumulative scoped-verification chain; work/effect source narrowing; low-floor success; blocked stop semantics; lifecycle guard and mutation tests. |
| B — cumulative product specification | OP-03 | Make use cases a mandatory cumulative contract for interactive prototypes; extend schema, preservation, generated docs, workshop merge-by-ID, supersession, refresh/package history, `.fig`, captures, and round-trip tests. |
| C — real prototype behavior | OP-04 | Remove terminal/toast-only success; assign stable product action IDs; require action/use-case set coverage and real effects; generate static and browser checks that execute every relevant step and verify persistence/download/navigation/state. |
| D — researched intake | OP-05 | Add one conditional shared research reference; make conversational `impl-guide` and direct-change/capability Review Cycle consume it before OP emission; add evidence/brief/preview report sections, deterministic web gate, Polish routing, fixtures, and mutation tests. |

The guide may regroup cards by shared root cause, but it must preserve one-to-one source tracing
for every OP. It must explicitly distinguish loose conversational input from an already named report:
existing reports are imported losslessly and are not re-researched.

## Goal handoff

The filled condition is below the 4,000-character bound. It is ready to paste into a new session;
this plan has not invoked any downstream skill.

~~~text
Pracuj wyłącznie w `/Users/mkoslacz/Workspaces/claude/claude-skills`. Otwórz w całości `docs/impl-guides/review-cycle-direct-change-20260808-1259-review-cycle-prototype-research.md` oraz raport źródłowy `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md`, po czym wykonaj zapisany tam Review Cycle Delivery dla dokładnie OP-01–OP-05 z progiem `low`. Zacznij od `/impl-guide ... low`, wypisz „Co zostanie zrobione” i dokładną ścieżkę przewodnika, następnie uruchom `/start-impl`.

Po pierwszym guide zapisz dokładne karty, których DoD zmienia interfejs wywołania start-impl lub impl-verify, jako invocation_interface_cards. Po każdej próbie implementacji uruchom w świeżej sesji `/impl-verify` związany z dokładnym najnowszym impl-reportem. Dopóki wszystkie invocation_interface_cards nie są niezależnie verified i ich testy kontraktu faz nie są zielone, korzystaj z obecnych sygnatur: przed naprawą otwórz verify-report, wypisz osobno `Verification feedback: {exact path}` i wywołaj `/start-impl {guide} {repair card IDs}`; przed weryfikacją otwórz impl-report, wypisz `Implementation report under test: {exact path}` i wywołaj `/impl-verify {guide}`. Dopiero potem przełącz się na nowe dokładne argumenty zapisane w planie. Jeżeli jakakolwiek docelowa karta jest partial/failed/blocked, NIE uruchamiaj outcome-review: popraw wyłącznie karty z ostatniej nieudanej próby (oraz wcześniej verified tylko wtedy, gdy ich deklarowany zakres faktycznie się zmienił), potem zweryfikuj wyłącznie nowo wykonany zakres. Pełna regresja, bramy jakości i audyt spójności zawsze obejmują całość. Każde kolejne verify wymaga nowszego impl-reportu. Zbieraj wynik kart przez jawny łańcuch raportów, tak aby wcześniejsze `verified` nie ginęło przez późniejsze `not checked`.

Dopiero gdy cały bieżący zakres ma skumulowane `verified`, brak docelowych IV i zieloną pełną regresję, uruchom w świeżej sesji `/outcome-review {effect_source} {verification_chain_head}`. Początkowy effect_source to raport OP. Jeśli outcome emituje EFF, ustaw zarówno work_source, jak i effect_source na ten dokładny outcome report, zbuduj guide wyłącznie dla jego EFF, przejdź ponownie implementacja↔weryfikacja aż czysto i zmierz tylko ten nowy effect_source. Dzięki temu kolejne outcome-review obejmuje wyłącznie efekty, które nie przeszły poprzednio.

Po każdej fazie pokaż dokładne ścieżki root_source, work_source, effect_source, current/closure guide, latest_impl_report, verification_chain_head, zbiory O(n), left(n), entered(n), target_open, dla każdego entering ref jego subject i dotychczasową liczbę cykli oraz koszt. Nie włączaj starego backlogu ani zmian z brudnego repo SPA CZ Admin. Sukces dopiero, gdy OP-01–05 są niezależnie verified, brak otwartego docelowego OP/IV/EFF dowolnej ważności, wszystkie Expected effects raportu źródłowego i pełne quality gates są zielone, a finalny outcome nie emituje EFF. Limit: 5 rund implementacyjnych; zastój: 2 rundy bez żadnego exact ref opuszczającego globalny O(n); limit, zastój, recurrence lub operator gate kończą stanem BLOCKED z pełnym handoverem, nigdy sukcesem. Nie osłabiaj testów, bram, lifecycle ani zakresu.
~~~

## Termination

| Element | Value | Source |
|---|---|---|
| progress measure | exact refs in global `left(n) = O(n-1) \ O(n)`, never a count; report the target subset separately | Review Cycle contract |
| stall window K | 2 consecutive implementation rounds with globally empty `left(n)` | default |
| round bound | 5 implementation rounds cycle-wide | default |
| severity floor | `low` | explicit operator requirement to continue until the target is fully clean |
| subject recurrence | count each entering subject at planning; stop at its operator gate | `impl-guide` |
| success | every OP-01–05 independently verified; no open target OP/IV/EFF at any severity; all five Expected effects and full gates green; clean outcome emits no EFF | this plan |
| non-success stop | bound, stall, recurrence, or any operator gate -> `blocked` with exact handoff | this plan |

## Operator gates

| Gate | Pause condition | Required decision |
|---|---|---|
| proposed rejection | any skill proposes a rejected lifecycle row | confirm or decline the exact ref |
| scope | `entered(n)` lacks an exact Source chain to T(0) | include explicitly or keep as integrity evidence |
| recurrence | one subject reaches the configured recurrence threshold | continue, rescope, or stop |
| guide decision | after every phase-1 plan, any exact card the guide marks as needing a decision | copy every such card ref into the running gate table and ask before `/start-impl` |
| version | a release/version bump is proposed | confirm the release action |
| material research gap | an unavailable external source or missing decision materially changes an OP or acceptance observable | provide authority/input or narrow scope |
| destructive prototype migration | implementation attempts to overwrite existing package history or the dirty SPA evidence repo | stop; choose an additive migration target |

At emission no guide exists, so no exact guide-decision card can yet be named. Immediately after
every phase-1 `/impl-guide`, copy all cards it marks as decision-bearing into the live gate table by
exact card ref, print them before cost resolution, and stop before implementation until each is
answered. Every fired or explicitly waived gate is carried into the iteration ledger.

## Cost

Before the implementation guide exists, the cycle-wide upper bound is
`5 × (4 + agents in the emitted guide)` sessions: one planning, one orchestration session plus
its agents, one independent verification, and at most one independent outcome measurement per
implementation round. Direct repair rounds reuse the current guide, so actual cost can be lower.
Print the resolved number immediately after phase 1.

## Iteration ledger

The runtime prints one row after every complete delivery iteration. `O(n)`, `left(n)`, and
`entered(n)` are always the global public sets; the target subset is an additional column, never a
replacement. For every entering ref, record its subject and the number of cycles that subject has
consumed as counted by `impl-guide` Step 1.

| Iter | exact O(n) | exact left(n) | exact entered(n) | exact target subset | entering subjects / cycle counts | Current guide | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|

Rows are printed in the reply, not appended to this immutable plan. At a floor, stall, bound, or gate,
write the accumulated rows once to
`docs/impl-guides/review-cycle-direct-change-20260808-1259-review-cycle-prototype-research-ledger-YYYYMMDD-HHMM.md`
and never append to that ledger.

## Baseline acceptance readings

| Finding | Baseline |
|---|---|
| OP-01/OP-02 | `python3 -m unittest tests.test_review_cycle_phase_contract` fails because the contract module does not exist. |
| OP-03/OP-04 | `python3 -m unittest tests.test_design_prototype_product_contract` fails because the product-contract module does not exist. |
| OP-05 | `python3 -m unittest tests.test_operator_intake_research_contract` fails because the intake-contract module does not exist. |
| lifecycle | `python3 references/finding_guard.py check --root . --base HEAD` passes with 496 findings, 258 cards, and 205 open. |

## Open set at emission

`python3 references/finding_guard.py open --root .` returned this exact public `O(0)` at
2026-08-08 12:59:48 +0200. It is complete integrity evidence, not the target scope. The required severity and target/legacy reading for every exact ref follows the verbatim output.

```text
open findings: 205 / 496
| State | Finding | Evidence |
|---|---|---|
| unplanned | `docs/audits/code-review-report-v11.md#CR-11` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-13` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-14` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-15` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-16` | no guide |
| verification open | `docs/audits/code-review-report-v11.md#CR-17` | docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md:partial |
| unplanned | `docs/audits/code-review-report-v11.md#CR-18` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-20` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-21` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-23` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-27` | no guide |
| verification open | `docs/audits/code-review-report-v11.md#CR-28` | docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md:partial |
| verification open | `docs/audits/code-review-report-v11.md#CR-29` | docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md:partial |
| unplanned | `docs/audits/code-review-report-v11.md#CR-32` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-33` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-35` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-36` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-37` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-39` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-40` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-41` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-42` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-43` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-44` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-45` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-46` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-47` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-48` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-49` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-50` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-51` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-52` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-53` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-54` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-55` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-56` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-57` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-58` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-59` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-60` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-61` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-62` | no guide |
| verification open | `docs/audits/code-review-report-v11.md#CR-65` | docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md:partial |
| unplanned | `docs/audits/code-review-report-v11.md#CR-66` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-67` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-69` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-70` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-71` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-72` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-73` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-74` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-75` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-76` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-77` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-78` | no guide |
| unplanned | `docs/audits/code-review-report-v11.md#CR-79` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-07` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-08` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-09` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-10` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-11` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-12` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-13` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-14` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-16` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-17` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-18` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-19` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-20` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-21` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-22` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-23` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-24` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-25` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-26` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-27` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-28` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-29` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-30` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-31` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-32` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-33` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-34` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-35` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-36` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-37` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-38` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-39` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-40` | no guide |
| unplanned | `docs/audits/code-review-report-v12.md#CR-41` | no guide |
| unplanned | `docs/audits/operator-findings-20260806-1238.md#OP-01` | no guide |
| unplanned | `docs/audits/operator-findings-20260806-1238.md#OP-02` | no guide |
| unplanned | `docs/audits/operator-findings-20260806-1238.md#OP-03` | no guide |
| verification open | `docs/audits/operator-findings-20260806-2119.md#OP-04` | docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md:partial |
| unplanned | `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-01` | no guide |
| unplanned | `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-02` | no guide |
| unplanned | `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-03` | no guide |
| unplanned | `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-04` | no guide |
| unplanned | `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-05` | no guide |
| unplanned | `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | no guide |
| unplanned | `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | no guide |
| verification open | `docs/audits/outcome-review-operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416-20260806-2008.md#EFF-01` | docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md:blocked, docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md:blocked |
| verification open | `docs/audits/outcome-review-operator-findings-20260806-1400-20260806-2007.md#EFF-01` | docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md:partial, docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md:partial |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-01` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-03` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-04` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-06` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-07` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-08` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-09` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-10` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-11` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-12` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-13` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-15` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-16` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-18` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-19` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-20` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-21` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-22` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-23` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-24` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-25` | no guide |
| verification open | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-04` | docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md:partial |
| verification open | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-12` | docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md:partial |
| verification open | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19` | docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md:partial |
| verification open | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-22` | docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md:partial |
| verification open | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-23` | docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md:partial |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-01` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-02` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-verify-report-20260805-1800.md#IV-01` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-13` | no guide |
| verification open | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-01` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md:partial |
| verification open | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-02` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md:partial |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-03` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-04` | no guide |
| verification open | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-05` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md:partial |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-06` | no guide |
| verification open | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-07` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md:partial |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-08` | no guide |
| verification open | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-09` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md:partial |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-10` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-11` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-12` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-13` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-14` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-15` | no guide |
| verification open | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-02` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md:partial |
| verification open | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-04` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md:partial |
| verification open | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-05` | docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md:partial |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-07` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-08` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-09` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-10` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-11` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-12` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-13` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-14` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-15` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-16` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-17` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-18` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-19` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-20` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-21` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-22` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-23` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-24` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-25` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-26` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-27` | no guide |
| unplanned | `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-01` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-02` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-03` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-04` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-05` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-06` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-07` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-08` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-09` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-11` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-12` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-14` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-15` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-16` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-01` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-02` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-03` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-04` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-05` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-06` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-01` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-02` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-03` | no guide |
| verification open | `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-05` | docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md:partial, docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md:partial |
| unplanned | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-01` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-02` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-03` | no guide |
| unplanned | `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-04` | no guide |
```

### Severity and target-scope overlay

| Ref | State | Severity | Target scope |
|---|---|---|---|
| `docs/audits/code-review-report-v11.md#CR-11` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-13` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-14` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-15` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-16` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-17` | verification open | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-18` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-20` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-21` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-23` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-27` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-28` | verification open | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-29` | verification open | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-32` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-33` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-35` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-36` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-37` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-39` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-40` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-41` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-42` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-43` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-44` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-45` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-46` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-47` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-48` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-49` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-50` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-51` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-52` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-53` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-54` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-55` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-56` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-57` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-58` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-59` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-60` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-61` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-62` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-65` | verification open | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-66` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-67` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-69` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-70` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-71` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-72` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-73` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-74` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-75` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-76` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-77` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-78` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v11.md#CR-79` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-07` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-08` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-09` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-10` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-11` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-12` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-13` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-14` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-16` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-17` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-18` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-19` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-20` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-21` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-22` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-23` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-24` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-25` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-26` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-27` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-28` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-29` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-30` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-31` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-32` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-33` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-34` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-35` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-36` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-37` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-38` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-39` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-40` | unplanned | 💡 low | legacy integrity |
| `docs/audits/code-review-report-v12.md#CR-41` | unplanned | 💡 low | legacy integrity |
| `docs/audits/operator-findings-20260806-1238.md#OP-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/operator-findings-20260806-1238.md#OP-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/operator-findings-20260806-1238.md#OP-03` | unplanned | ⚠️ med. | legacy integrity |
| `docs/audits/operator-findings-20260806-2119.md#OP-04` | verification open | ⚠️ med. | legacy integrity |
| `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-01` | unplanned | medium | target |
| `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-02` | unplanned | medium | target |
| `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-03` | unplanned | medium | target |
| `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-04` | unplanned | high | target |
| `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-05` | unplanned | medium | target |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-01` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-latest-changes-review-20260807-1305-20260807-1728.md#EFF-02` | unplanned | 💡 low | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260806-0750-impl-guide-20260806-0846-verify-report-20260806-0935-impl-guide-20260806-1025-verify-report-20260806-1416-20260806-2008.md#EFF-01` | verification open | 💡 low | legacy integrity |
| `docs/audits/outcome-review-operator-findings-20260806-1400-20260806-2007.md#EFF-01` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-03` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-04` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-06` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-07` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-08` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-09` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-10` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-11` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-12` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-13` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-14` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-15` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-16` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-17` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-18` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-19` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-20` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-21` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-22` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-23` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-24` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256-impl-guide-20260804-2305-verify-report-20260805-0116.md#IV-25` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-04` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-12` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-19` | verification open | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-22` | verification open | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260804-2256.md#IV-23` | verification open | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v11-impl-guide-20260804-1951-verify-report-20260805-0117.md#IV-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535-impl-guide-20260805-1545-verify-report-20260805-1800.md#IV-01` | unplanned | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301-impl-guide-20260805-1306-verify-report-20260805-1535.md#IV-13` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-01` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-02` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-03` | unplanned | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-04` | unplanned | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-05` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-06` | unplanned | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-07` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-08` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-09` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-10` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-11` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-12` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-13` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-14` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147-impl-guide-20260805-1152-verify-report-20260805-1301.md#IV-15` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-02` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-04` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-05` | verification open | ❌ crit. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-07` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-08` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-09` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-10` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-11` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-12` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-13` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-14` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-15` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-16` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-17` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-18` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-19` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-20` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-21` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-22` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-23` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-24` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-25` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-26` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-27` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/code-review-report-v12-impl-guide-20260805-1022-verify-report-20260805-1147.md#IV-28` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-03` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-04` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-05` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-06` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-07` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-08` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-09` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-10` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-11` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-12` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-13` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-14` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-15` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260805-0802-impl-guide-20260805-0805-verify-report-20260805-1024.md#IV-16` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-03` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-04` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-05` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260806-2350.md#IV-06` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-02` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948-impl-guide-20260806-2039-verify-report-20260807-0649.md#IV-03` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-1300-impl-guide-20260806-1517-verify-report-20260806-1948.md#IV-05` | verification open | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-01` | unplanned | ⚠️ med. | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-02` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-03` | unplanned | 💡 low | legacy integrity |
| `docs/impl-guides/operator-findings-20260806-2119-impl-guide-20260806-2158-verify-report-20260807-0015.md#IV-04` | unplanned | 💡 low | legacy integrity |
