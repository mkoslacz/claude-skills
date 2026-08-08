# Cycle plan — delivery — convergent implementation-ready prototype package

**Toolkit version:** 7.2.0
**Generated:** 2026-08-08 13:44:45 +0200
**Commit:** `0ac2dc55f4690d9eb41dfb8aa80f44757d1e5bda` — docs: plan convergent review and prototype repairs
**Commit validation:** `git cat-file -t 0ac2dc55f4690d9eb41dfb8aa80f44757d1e5bda` returned `commit`
**Branch:** `main`
**Entry artifact:** `docs/audits/merged-review-v2.md`
**Original effect sources:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md`, `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md`
**Supersedes for execution:** `docs/impl-guides/review-cycle-direct-change-20260808-1259-review-cycle-prototype-research.md`; that committed plan remains immutable and no implementation run was started from it
**Goal loop available:** yes — a bounded handoff is emitted below; no goal run was started by this plan
**Status:** planned; this artifact invokes no delivery skill and mutates no implementation target

## Scope

**Route:** `delivery` from the named merged presentation artifact

**Target:** `.` — the Review Cycle state machine and delivery handoffs; Design Prototype's cumulative behavior, domain/data/API specification, executable completeness and package tooling; researched conversational intake; direct validated handoff into `impl-guide` and Review Cycle

**Supporting evidence:** both exact source reports and their local evidence; read-only SPA CZ Admin evidence remains outside implementation because that repository contains unrelated active work.

**Target set at emission:**

```text
T(0) = {
  docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-01,
  docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-02,
  docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-03,
  docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-04,
  docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-05,
  docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-01,
  docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-02
}
```

Only an `IV-nn` or `EFF-nn` with an exact `Source:` chain to a member of `T(0)` enters the target lineage. The other 200 open findings remain visible in `O(0)` as legacy integrity evidence and never enter this plan without an operator scope decision.

## Artifact pointers

These are exact paths derived from Markdown handoffs, not a sidecar state store.

| Pointer | Initial value | Update rule |
|---|---|---|
| `entry_projection` | `docs/audits/merged-review-v2.md` | immutable; presentation only, never an effect source |
| `root_sources` | ordered set of the two original effect sources above | immutable; each owns its own findings and Expected effects |
| `work_source` | entry projection | after the first combined closure, the head of `effect_queue` |
| `outcome_pending` | ordered `root_sources` | after initial sweep, exactly the current narrowed effect source; one source report per run |
| `effect_queue` | empty | append each outcome report that emits target `EFF-nn`; process in source order |
| `current_effect_source` | none until an EFF report is dequeued | replace only with the newer outcome report emitted while measuring this same branch |
| `closure_guide` | deferred to phase 1 | guide that directly plans the current entry/work source |
| `current_guide` | deferred to phase 1 | guide currently implemented; an IV repair guide may temporarily replace it |
| `latest_impl_report` | deferred to each implementation attempt | exact implementation report emitted by that attempt |
| `verification_chain_head` | deferred to each verification | newest report whose `Source:` chain retains prior scoped verification evidence |
| `repair_cards` | empty | exact failed, partial, or blocked target cards from the latest attempted scope, plus prior cards whose declared scope was actually changed |
| `invocation_interface_cards` | deferred to phase 1 | full exact set of guide cards whose DoD changes the `start-impl` or `impl-verify` invocation interface |
| `target_open` | `T(0)` | exact open refs in target lineage from the public lifecycle graph |

## Runnable phase machine

| Phase | Invocation | Fresh session | Transition rule |
|---|---|---|---|
| 1. Plan current work | initial: `/impl-guide docs/audits/merged-review-v2.md low`; narrowed branch: `/impl-guide {effect_queue head} low` | no | cards from a merge bind only to exact original refs; print exact guide path; set `closure_guide` and `current_guide` |
| 2. Implement | first attempt: `/start-impl {current_guide}`; repair: use the bootstrap below until all invocation-interface cards are independently verified and phase-contract tests are green, then `/start-impl {current_guide} {repair card IDs} {latest verification report}` | no | repair only `repair_cards`, name exact feedback, capture exact new implementation report |
| 3. Verify conformance | use the bootstrap below until all invocation-interface cards are independently verified and phase-contract tests are green, then `/impl-verify {current_guide} {latest_impl_report}` | yes | inspect cards attempted by that exact report plus prior verified cards whose declared scope changed; mark the rest `not checked`; always run complete regression, quality gates, and holistic consistency audit |
| 3a. Dirty, directly repairable | return to phase 2 with exactly `repair_cards` | no | no outcome measurement; every verification requires a newer exact implementation report |
| 3b. Dirty, new IV work | `/impl-guide {verification_chain_head} low`, then phases 2–3 for only target IV lineage | no | after auxiliary repair verifies clean, refresh the cumulative closure chain; never import unrelated IVs |
| 4. Build outcome sweep | initial clean closure: `outcome_pending = root_sources`; narrowed clean closure: `outcome_pending = {current_effect_source}` | no | the presentation merge is never measured; all runs in a sweep use the same clean `verification_chain_head` |
| 4a. Measure one source | `/outcome-review {next outcome_pending source} {verification_chain_head}` | yes, separately for every source | legal only when cumulative verification proves every target card for the current closure verified, no target IV remains, and full regression is green |
| 4b. Unmet effect | append the exact emitted outcome report to `effect_queue`; remove measured source from `outcome_pending` | no | complete the pending sweep, then set `work_source` and `current_effect_source` to queue head and return to phase 1; a newer EFF report replaces only that branch's head |
| 4c. Effect achieved | remove measured source from `outcome_pending` without enqueueing | — | achieved effects emit no EFF and cannot re-enter |
| 5. Finish or continue | if pending is empty and queue non-empty, dequeue next branch to phase 1; if both empty, finish | — | success also requires the low-floor target-open and acceptance gates below |

### Bootstrap until the new invocation contract is verified

The first implementation attempt uses only today's supported signatures. After phase 1, record the full exact set of cards whose DoD changes either invocation interface as `invocation_interface_cards`. Until all of those cards are independently verified and the phase-contract acceptance tests are green, a repair opens the exact latest verification report as feedback in the surrounding session, prints `Verification feedback: {exact path}`, and invokes `/start-impl {current_guide} {repair card IDs}`. Verification opens the exact latest implementation report in the surrounding fresh session, prints `Implementation report under test: {exact path}`, and invokes `/impl-verify {current_guide}`. The paths are mandatory evidence, not invented positional arguments. Switch to the new signatures only after the complete interface-card set and its tests are green; a verified card for one interface cannot enable the other.

The repaired contract must make this phase machine authoritative in `review-cycle/SKILL.md`, `references/goal-loop.md`, all delivery-skill handoffs, lifecycle semantics, examples, and tests. It must also preserve `outcome-review`'s one-source-per-run rule while allowing one closing verification chain to feed an ordered source set. A limit, stall, recurrence gate, scope gate, or operator decision returns `blocked` with exact pointers and sets, never success.

## What will be done

| Workstream | Findings | Required change |
|---|---|---|
| A — convergent delivery | original OP-01, OP-02 | Implement clean/dirty phases, exact implementation-feedback binding, cumulative scoped-verification closure, work/effect narrowing, multi-source outcome queue, low-floor success, blocked stops, lifecycle guard and mutation tests. |
| B — cumulative product behavior | original OP-03 | Make the product contract mandatory and additive with stable feature/action/use-case IDs, full behavioral steps, generated docs, merge-by-ID workshop semantics, retirement/supersession, captures, `.fig`, package history, and round-trip tests. |
| C — real prototype behavior | original OP-04 | Remove toast-only/generic-terminal success; map every visible action to a real observable effect and execute every relevant use-case step across state, language and viewport, including persistence/download/error paths. |
| D — researched intake | original OP-05 | Add one conditional shared research reference before OP emission; include brief/evidence/effect/preview traceability, deterministic web gating, Polish routing, fixtures and mutation tests. |
| E — implementation contract | additive OP-01 | Establish one canonical `product-contract.json` and a detailed shared reference. Model sources, roles, entities/fields/relationships, domain/UI states, rules, actions, endpoints, integrations, acceptance and use cases with stable IDs; enforce evidence status, full action→state→entity/field→transport/integration traceability, additive lineage, generated product/technical views, and readiness/freshness tests. |
| F — prototype delivery adapter | additive OP-02 | Add an implementation-readiness manifest/guard and deterministic admission adapter to canonical operator findings; accept validated package paths in `impl-guide`; validate target/API drift and gates; use OP refs as card `Source:` and `package@commit::stable-ID` values as separate specification refs; preserve exact review refs; extend presentation consolidation to active OP/IV/EFF sources or provide an equivalent canonical projection; teach Review Cycle combined-source outcome semantics. |

The guide may regroup cards by shared file ownership and dependency, but every card must cite every exact source ref it implements. One canonical product contract is not a second lifecycle store: generated operator findings remain the sole delivery identities. Existing reports are not re-researched; a prototype package's observed facts are re-read only for freshness/drift against the named target.

## Prototype implementation package contract

Put the detailed producer/consumer contract in one conditionally read shared reference such as `references/prototype-implementation-package.md`. `design-prototype/SKILL.md`, `impl-guide/SKILL.md`, and `review-cycle/SKILL.md` receive short mandatory dispatches and invariants only: `review-cycle/SKILL.md` is already 29,912 B and `design-prototype/SKILL.md` is a reviewed 43,714 B exemption. Put the detailed delivery phase machine in a conditional shared reference as well; do not push either skill over its reviewed payload boundary.

`product-contract.json` is the single hand-authored canonical source. Existing `usecases.json` receives a lossless migration/compatibility path and then becomes a generated/product-view projection or is retired explicitly; it must not remain a second editable truth. The minimum collections are:

| Collection | Minimum semantics |
|---|---|
| `sources` / `implementationTargets` | exact locator, captured revision/time/digest and boundary; target repository, 40-character baseline commit and surface; no self-referential commit hash |
| `roles`, `entities`, `states`, `businessRules` | stable IDs; fields/types/required/null/default/enums/classification/validation/computed values; ownership/source of truth; relationships/cardinality/invariants/persistence; domain/UI/session/loading/empty/error states and lifecycle |
| `actions` | exact screen and `data-action-id`, actor, preconditions, from/to transition, entity-field reads/writes, validation/permission, transport, integration and acceptance refs |
| `endpoints`, `integrations` | observed or proposed method/path, auth, request/response/error shapes, pagination, idempotency and rate limits; direction/protocol/trigger, timeout/retry/reconciliation/failure states, events/webhooks/jobs, dependency order and owner |
| `acceptance`, `usecases` | executable observable/read method/expected/baseline; actor, goal, trigger, ordered action steps, inputs, alternatives/error/empty/permission paths, postconditions, rules, screens/deep links and lineage |

Every atomic record carries an epistemic `status` and a separate `lifecycle`. `observed` requires exact evidence; `inferred` requires observed derivation, rationale and confidence; `proposed` requires an operator/design decision plus acceptance; `unresolved` requires a question, options and exact blocked IDs; `not applicable` requires a reason. No default status is legal. Retirement requires reason, decision source and `replacedBy` or explicit `noReplacement`; conflicting same-ID edits fail instead of last-write-wins.

The validator proves exact visible-action set equality, complete and non-dangling `action -> transition -> entity/field read/write -> transport endpoint/local/navigation/browser -> integration -> acceptance -> use-case step` traces, additivity, status/evidence rules, generated-output digests, and executable effects across reload plus relevant language/view/state changes. It rejects toast-only behavior, secrets/personal data, untrusted manifest-declared commands, missing target revisions, stale generated views, silent field dropping, and any in-scope material unresolved item.

Expose two distinct results:

- `SPEC_COMPLETE`: the canonical contract, generated `docs/usecases.md`, generated `docs/implementation-spec.md`, reviewer payload, screens/captures/assets and `.fig` are internally complete, consistent and fresh.
- `IMPLEMENTATION_READY`: admission additionally validates the exact target repository baseline and current material API assumptions, then emits the ordinary OP report with Expected effects. Only this state may proceed to guide cards.

The admission report carries exact package revision/digest and specification IDs. Each guide card uses an OP finding as lifecycle `Source:` and a separate `Specification refs:` line. The package never enters Handoff Scope as a finding and never closes work. `merge-reviews` must be generalized from its current CR/PR/UX/CONV/LEG-only declaration to every active findings report (including OP, IV and EFF), preserving native severity and exact refs; otherwise the existing OP+OP merge is guard-valid but not skill-supported.

Minimum new or extended verification surfaces: `tests/test_design_prototype_implementation_spec_contract.py`, `tests/test_prototype_delivery_handoff_contract.py`, `tests/test_review_cycle_phase_contract.py`, scaffold/stakeholder/refresh contract suites, `tests/test_skill_behaviour.py`, `tests/test_finding_guard.py`, Node schema/status/trace/additivity/readiness/browser tests, and mutation probes for every rejection above. A forward fixture must start from an API-backed prototype, update it with a later feature, generate the package and OP projection, produce exact-trace guide cards, survive selective repair/verification, and measure both original source reports without rediscovering settled product decisions.

## Goal handoff

The filled condition below is ready to paste into a new session and stays below the 4,000-character bound. This plan has not invoked any downstream skill.

~~~text
Pracuj wyłącznie w `/Users/mkoslacz/Workspaces/claude/claude-skills`. Otwórz w całości `docs/impl-guides/review-cycle-delivery-20260808-1344-prototype-implementation-package.md`, `docs/audits/merged-review-v2.md` oraz oba raporty źródłowe wskazane w planie. Wykonaj Review Cycle dla dokładnie siedmiu target refs z progiem `low`; wcześniejszy plan 12:59 jest historyczny i nie został uruchomiony. Zacznij od `/impl-guide docs/audits/merged-review-v2.md low`, wypisz „Co zostanie zrobione”, dokładną ścieżkę guide'a i wszystkie decision cards, potem `/start-impl`.

Po guide zapisz pełny exact set kart zmieniających interfejs start-impl lub impl-verify. Dopóki wszystkie nie są niezależnie verified i testy faz nie są zielone, używaj obecnych sygnatur oraz jawnie otwieraj/wypisuj exact verify-report przed naprawą i exact impl-report przed świeżą weryfikacją. Gdy karta jest partial/failed/blocked, nie uruchamiaj outcome: popraw tylko te karty i wcześniej verified wyłącznie, jeśli ich deklarowany zakres faktycznie się zmienił; zweryfikuj tylko nowo wykonany zakres, ale zawsze uruchom pełną regresję, bramy jakości i audyt spójności. Każdy verify wymaga nowszego impl-reportu; skumuluj wcześniejsze verified przez łańcuch raportów mimo późniejszego not checked.

Dopiero po czystej skumulowanej weryfikacji uruchom osobno, w świeżych sesjach, `/outcome-review` dla każdego z dwóch oryginalnych source reports przeciw temu samemu verification_chain_head. Merge v2 nie jest effect source. Zbierz raporty emitujące EFF do kolejki. Dla każdego kolejno: `/impl-guide {outcome report} low`, implementacja↔weryfikacja do czystości, potem outcome tylko dla tego najnowszego effect source. EFF zastępuje wyłącznie własną gałąź; achieved nic nie emituje.

W zakresie prototypu wymagaj jednego versionowanego `product-contract.json`: stable IDs i ślad action→state→entity/field→endpoint/integration; struktury danych, typy, required/null/default/enums/walidacje, relacje/cardinality/source-of-truth/lifecycle; API auth/request/response/errors/pagination/idempotency/events/jobs; status observed/inferred/proposed/unresolved z dowodem lub decyzją. Generuj z niego use case'y, dokumentację techniczną i readiness handoff. Każda widoczna akcja ma realny, testowany efekt; brak mapowania, stale output lub material unresolved blokuje impl-ready. Admission `impl-guide` waliduje target/API drift, emituje zwykły OP report przed kartami, a karty mają `Source:` do OP i osobne `Specification refs:` typu `package@commit::stable-ID`; bez powtórnego researchu aktualnych dowodów.

Po każdej fazie pokaż wszystkie pointery, kolejki, globalne O(n)/left(n)/entered(n), target subset oraz subject/cycle count/cost każdego entering ref. Nie włączaj legacy backlogu ani nie zmieniaj SPA CZ Admin. Sukces dopiero, gdy wszystkie 7 source refs i ich target IV/EFF są zamknięte niezależną weryfikacją, oba początkowe outcome zostały wykonane, każdy historycznie wyemitowany EFF przeszedł własną pętlę naprawa→selektywna weryfikacja, brak otwartych target EFF, a najnowszy outcome każdej gałęzi nie emituje dalszego EFF i daje zielony najnowszy odczyt właściwego pierwotnego Expected effect; pełne gates też są zielone. Limit 5 rund implementacyjnych; zastój 2 rundy z globalnie pustym left(n); każdy limit, zastój, recurrence, material decision lub inny operator gate kończy BLOCKED z pełnym handoverem, nigdy sukcesem. Nie osłabiaj testów, bram, lifecycle ani zakresu.
~~~

## Termination

| Element | Value | Source |
|---|---|---|
| progress measure | exact refs in global `left(n) = O(n-1) \ O(n)`, never a count; target subset reported separately | Review Cycle contract |
| stall window K | 2 consecutive implementation rounds with globally empty `left(n)` | default |
| round bound | 5 implementation rounds cycle-wide across the combined and narrowed branches | default |
| severity floor | `low` | operator requires the whole target to land |
| subject recurrence | count every entering subject at planning; stop at its operator gate | `impl-guide` |
| success | all seven exact source refs independently verified; both initial source outcomes executed; every emitted EFF independently repaired and verified; no open target OP/IV/EFF at any severity; the latest outcome in each effect lineage emits no further target EFF and supplies the latest achieved reading for its original Expected effect; full gates green | this plan |
| non-success stop | bound, stall, recurrence, or any operator gate -> `blocked` with exact handoff | this plan |

## Operator gates

| Gate | Pause condition | Required decision |
|---|---|---|
| proposed rejection | any skill proposes a rejected lifecycle row | confirm or decline the exact ref |
| scope | `entered(n)` lacks an exact Source chain to `T(0)` | include explicitly or keep as integrity evidence |
| recurrence | one subject reaches the configured recurrence threshold | continue, rescope, or stop |
| guide decision | after every phase-1 plan, any exact card the guide marks as needing a decision | copy all such refs into the running gate table and ask before `/start-impl` |
| version | a release/version bump is proposed | confirm the release action |
| material research/API gap | required primary/current API, schema, target baseline, authority, or source is unavailable and changes the contract | provide authority/input or narrow the readiness scope |
| unresolved product/technical decision | an in-scope `unresolved` record blocks an action, entity, API, integration, acceptance or migration | decide, explicitly remove from this production scope, or stop |
| destructive prototype migration | implementation would overwrite canonical IDs/history or mutate the dirty SPA evidence repository | stop and choose an additive migration target |

At emission no guide exists. Immediately after every phase-1 guide, copy all exact decision-bearing cards into the live gate table, print them before cost resolution, and stop before implementation until answered. Every fired or explicitly waived gate is carried into the iteration ledger.

## Cost

The initial combined round costs `5 + A0` sessions: planning, orchestration plus `A0` executing agents, one independent verification, and two independent outcome runs. A later narrowed branch costs `4 + An`: planning, orchestration plus agents, verification, and one outcome run. Direct repairs reuse the current guide. Before all guides exist, a safe cycle-wide upper bound is `5 × (5 + Amax)` sessions; print the resolved current-round and remaining bound after every phase 1.

## Iteration ledger

The runtime prints a row after every complete delivery iteration. Global `O(n)`, `left(n)`, and `entered(n)` are never replaced with a private target filter. Every entering ref carries its subject and prior cycle count from `impl-guide` Step 1.

| Iter | exact O(n) | exact left(n) | exact entered(n) | exact target subset | effect queue / pending source | entering subjects / cycle counts | Current guide | Progress | Gate | Terminator |
|---|---|---|---|---|---|---|---|---|---|---|

Rows are printed in replies, not appended to this immutable plan. At a floor, stall, bound, or gate, write them once to `docs/impl-guides/review-cycle-delivery-20260808-1344-prototype-implementation-package-ledger-YYYYMMDD-HHMM.md` and never append.

## Baseline acceptance readings

| Finding | Baseline |
|---|---|
| original OP-01/OP-02 | `python3 -m unittest tests.test_review_cycle_phase_contract` fails because the contract module does not exist; current ordering and source pointers do not implement the nested loop. |
| original OP-03/OP-04 | `python3 -m unittest tests.test_design_prototype_product_contract` fails because the product-contract module does not exist; use cases are optional and toast-only behavior remains allowed. |
| original OP-05 | `python3 -m unittest tests.test_operator_intake_research_contract` fails because the shared intake contract does not exist. |
| additive OP-01 | `python3 -m unittest tests.test_design_prototype_implementation_spec_contract` fails because no canonical data/API implementation-spec contract or readiness gate exists. |
| additive OP-02 | `python3 -m unittest tests.test_prototype_delivery_handoff_contract` fails because no validated prototype input route, drift check, exact-ID adapter, or source-set outcome contract exists. |
| lifecycle | `python3 references/finding_guard.py check --root . --base HEAD` passes with 498 findings, 258 cards, and 207 open before this plan is written. |

## Open set at emission

`python3 references/finding_guard.py open --root .` returned this exact public `O(0)` at 2026-08-08 13:44:45 +0200. It is complete integrity evidence, not the target scope. The required severity and target/legacy reading for every exact ref follows the verbatim output.

```text
open findings: 207 / 498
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
| unplanned | `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-01` | no guide |
| unplanned | `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-02` | no guide |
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
| `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-01` | unplanned | high | target |
| `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-02` | unplanned | medium | target |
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
