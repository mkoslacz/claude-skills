# Implementation Guide — convergent, implementation-ready prototype package

**Toolkit version:** 7.2.0
**Source:** `docs/audits/merged-review-v2.md`
**Generated:** 2026-08-08 15:14:21 +0200
**Severity filter:** low
**Baseline commit:** `d99ad1197a56a21a99518063fb8b44f803d675bf` — docs: extend prototype delivery plan with implementation specs

## Scope and triage

This guide plans exactly the seven original findings projected by `docs/audits/merged-review-v2.md`.
The projection is presentation-only: every card below binds to its original `OP-nn` identity.
Legacy open work remains integrity evidence and must not become a card. The dirty SPA CZ Admin
repository remains read-only supporting evidence and is not a target.

No finding is proposed for rejection. No card requires an operator decision before implementation:
the implementation uses additive fixtures and explicit `unresolved` gates instead of inventing
an external API, schema, target repository, or production decision.

## What will be done

| Workstream | Cards | Result |
|---|---|---|
| Delivery closure | IMPL-01–IMPL-04 | A phase contract binds each verification to newer implementation evidence, retains cumulative closure, narrows EFF work, and makes gates stop as `blocked`. |
| Researched intake | IMPL-05 | Both chat/change entry points share one research-before-emission contract with traceable previews. |
| Canonical prototype | IMPL-06–IMPL-08 | A single versioned `product-contract.json` drives behavioral, product, technical, and refresh outputs; real actions replace terminal/toast-only success. |
| Readiness handoff | IMPL-09–IMPL-11 | An implementation package is validated, admitted into an ordinary OP report, and carried into guides without turning package IDs into lifecycle identities. |

## Invocation-interface cards

The complete exact set whose Definition of Done changes the public invocation interface is:

- `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-02`
- `docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md#IMPL-03`

Until both cards are independently `verified` and
`python3 -m unittest tests.test_review_cycle_phase_contract` is green, repairs use the current
`/start-impl {guide} {card IDs}` signature after printing the exact verification report, and
fresh verification uses `/impl-verify {guide}` after printing the exact implementation report.
The report paths are evidence in that bootstrap, not positional arguments. Only then may the
three-argument repair and two-argument verification signatures be used.

## Decision cards

None. The runtime remains required to stop at the existing material-research/API, unresolved,
scope, recurrence, version, destructive-migration, bound, and stall gates when they actually fire.

### IMPL-01: Add an executable delivery-phase and cumulative-closure contract

**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-01`
**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-02`
**Severity/Priority:** medium
**Workstream:** A — delivery-contract core
**Reasoning tier:** high

#### Context

The lifecycle graph already treats `not checked` as an abstention, but no executable contract
models a chain that combines earlier `verified` outcomes with the newly repaired subset. The
phase machine must reject outcome work until that accumulated closure is clean.

#### What to do

1. Add one shared, conditionally consumed phase-contract reference/module that models pointers,
   implementation/verification evidence, repair selection, cumulative card outcomes, target IVs,
   effect queues, and stop states without persisting a second state store.
2. Make the model reject `VERIFY_DIRTY -> OUTCOME`, a verify pass without a newer exact
   implementation report, a target IV left open, and success after a bound, stall, recurrence, or
   operator gate; only a complete cumulative clean chain may enter outcomes.
3. Add Python contract and mutation tests covering `A=verified, B=partial -> implement B ->
   A=not checked, B=verified`, declared-scope change selection, complete global gates, and exact
   `O(n)`, `left(n)`, `entered(n)` reporting.

#### Scope

- Files: `references/review-cycle-phase-contract.py` (new), `references/prototype-delivery-phase-machine.md` (new), `tests/test_review_cycle_phase_contract.py` (new), `tests/test_finding_guard.py`
- Dependencies: none

#### Definition of Done

- [ ] The contract accepts cumulative closure while preserving a prior `verified` card across a later `not checked` row.
- [ ] It rejects dirty-outcome, stale/no implementation evidence, non-target scope, and terminal-gate success paths.
- [ ] Tests prove full regression, quality gates, and the holistic audit remain global even when card inspection is selective.
- [ ] Existing lifecycle guard behavior remains Markdown-authoritative and green.

#### Test scenarios

- **Unit:** target/legacy source-chain classification, repair-card selection, stale evidence, and outcome queue transitions.
- **Integration:** a multi-report chain reaches outcome only after every target card is cumulatively verified and no target IV remains.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-02, IMPL-03, IMPL-04, IMPL-11

### IMPL-02: Bind repair invocation to explicit verification feedback

**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-01`
**Severity/Priority:** medium
**Workstream:** B — implementation invocation
**Reasoning tier:** high

#### Context

`/start-impl` currently accepts only a guide and optional card list. A repair can therefore be
run against ambiguous or stale feedback, even though the phase machine needs a concrete report and
the exact partial/failed/blocked subset.

#### What to do

1. Extend the public `start-impl` input contract with a third, exact verification-report argument
   valid only for a repair invocation; validate that it belongs to the guide lineage and that its
   selected cards are repairable or prior verified cards whose declared scope changed.
2. Require the implementation report to name the feedback report and attempted card subset; reject
   repeated/ambiguous feedback rather than silently broadening work.
3. Keep the current signature documented as the mandatory bootstrap until the interface-card gate
   is independently satisfied.

#### Scope

- Files: `start-impl/SKILL.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_skill_behaviour.py`
- Dependencies: none

#### Definition of Done

- [ ] `/start-impl {guide} {repair-card-IDs} {latest-verification-report}` has unambiguous, fail-closed semantics.
- [ ] A repair report records the exact feedback path, newest implementation evidence, and only the permitted card subset.
- [ ] The bootstrap documentation explicitly preserves today's two-argument call until both interface cards and phase tests are independently green.
- [ ] Positive and mutation tests reject a stale, unrelated, or broadening report path.

#### Test scenarios

- **Unit:** parse valid first/full and repair invocation shapes; reject a third argument on an initial attempt.
- **Integration:** phase-contract fixture passes the printed-feedback/current-signature bootstrap, then permits the new signature only after the interface gate.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: IMPL-04

### IMPL-03: Bind fresh verification to newer implementation evidence

**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-01`
**Severity/Priority:** medium
**Workstream:** C — verification invocation
**Reasoning tier:** high

#### Context

The current re-measurement wording permits a second verification of the same guide without an
explicit newer implementation report. Selective re-checking is valid only after a real repair and
must not lose the prior independently verified card set.

#### What to do

1. Extend the public `impl-verify` input contract with an exact second implementation-report
   argument for a fresh verification, validating guide lineage, newer evidence, attempted-card
   scope, and the prior verification-chain head.
2. Specify the selective walk exactly: check cards in the new attempt plus prior verified cards
   only when their declared scope truly changed; write `not checked` for other abstentions and
   carry prior verified closure through the chain.
3. Require every verification report to name the exact report under test and to run complete
   regression, quality gates, and holistic consistency analysis regardless of selective scope.

#### Scope

- Files: `impl-verify/SKILL.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_skill_behaviour.py`
- Dependencies: none

#### Definition of Done

- [ ] `/impl-verify {guide} {latest-impl-report}` fails closed without newer, linked implementation evidence.
- [ ] A report records the implementation report under test and a traceable cumulative verification-chain head.
- [ ] `not checked` remains an abstention, while genuine regression downgrades still emit target `IV-nn` work.
- [ ] Tests prove the global sweep executes on every selective pass.

#### Test scenarios

- **Unit:** reject stale/missing/unrelated implementation reports and only select a changed-scope verified card.
- **Integration:** verify the repair chain from IMPL-01 and preserve `A=verified` after a later `A=not checked` row.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: IMPL-04

### IMPL-04: Make Review Cycle and Goal handoffs execute the phase machine

**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-01`
**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-02`
**Source:** `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-02`
**Severity/Priority:** medium
**Workstream:** D — cycle orchestration
**Reasoning tier:** high

#### Context

The plan must make the exact pointers and ordered effect queue authoritative: a combined guide may
close seven findings, yet each original source is measured separately; an EFF report narrows only
its own branch and an achieved effect cannot re-enter.

#### What to do

1. Move detailed phase semantics into the shared phase reference and add short mandatory dispatches
   in Review Cycle, Goal loop, and delivery skill handoffs.
2. Record `entry_projection`, ordered `root_sources`, `work_source`, `outcome_pending`,
   `effect_queue`, `current_effect_source`, guides, implementation evidence, chain head,
   repair/interface cards, and target open refs at every phase.
3. Require the same clean chain head for the two initial independent outcome runs; then dequeue and
   process each target EFF report as its own work/effect source. Print exact global and target sets,
   subject/cycle/cost, and write a separate immutable ledger on every stop.

#### Scope

- Files: `review-cycle/SKILL.md`, `references/goal-loop.md`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_goal_loop_contract.py`, `tests/test_review_cycle_change_brief_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] The combined-source path makes two original outcome runs only after cumulative clean conformance.
- [ ] An EFF source replaces only its own branch; achieved effects do not enter a queue.
- [ ] Every ordinary gate, bound, recurrence, and two-round global stall finishes `blocked`, never success.
- [ ] Tests prove current pointers, queue order, output ledger fields, and no legacy-card expansion.

#### Test scenarios

- **Unit:** two original sources share a closing chain; two EFF branches narrow independently.
- **Integration:** a five-round budget and a two-empty-left stall produce a complete blocked handoff.

#### Dependencies

- Blocked by: IMPL-01, IMPL-02, IMPL-03
- Blocks: IMPL-11

### IMPL-05: Research conversational input before emitting operator findings

**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-05`
**Severity/Priority:** medium
**Workstream:** E — intake contract
**Reasoning tier:** high

#### Context

Loose conversation input must be converted to lifecycle findings only after named materials,
repository evidence, relevant tests/runtime/history, and available canonical context were reconciled.
It must never turn model prior or optional web research into an unlabelled fact.

#### What to do

1. Add one conditionally read shared intake reference used by `impl-guide` conversation input and
   Review Cycle change entries before OP emission.
2. Define stable brief IDs, evidence/conflict/assumption ledger, deterministic web-use/skip rule,
   material-decision gates, model-hypothesis labelling, and brief-to-finding/effect/preview links.
3. Update routing fixtures and templates so representative Polish bullet requests select the intended
   entry point and print the execution preview without adding a new skill or state store.

#### Scope

- Files: `references/operator-intake-research.md` (new), `impl-guide/SKILL.md`, `review-cycle/SKILL.md`, `references/review-cycle-change-entry.md`, `tests/test_operator_intake_research_contract.py` (new), `tests/test_review_cycle_change_brief_contract.py`, `tests/test_skill_behaviour.py`, `tests/fixtures/skill-behaviour/routing-briefs.json`
- Dependencies: none

#### Definition of Done

- [ ] Both entry points dispatch to the same mandatory research contract before writing OP rows.
- [ ] Every emitted sample maps `brief -> evidence -> finding -> expected effect -> execution preview`.
- [ ] Tests distinguish local-only, required-web, supplied-reference, injection, missing-decision, and Polish routing cases.
- [ ] The contract has no generic research or web bypass and no second lifecycle emitter.

#### Test scenarios

- **Unit:** missing material evidence stops before OP emission; model prior remains a hypothesis.
- **Integration:** a Polish bullet list produces a preview and a deterministic web skip/use record.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-11

### IMPL-06: Establish the canonical, versioned product contract

**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-03`
**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-04`
**Source:** `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-01`
**Severity/Priority:** high
**Workstream:** F — product-contract core
**Reasoning tier:** high

#### Context

The optional state-story file cannot safely retain product, domain, data, API, or integration
knowledge gathered during a workshop. One hand-authored `product-contract.json` must be the only
canonical source; generated projections and historical IDs must follow it, never compete with it.

#### What to do

1. Add a versioned `product-contract.json` schema/normalizer/validator with stable IDs for sources,
   implementation targets, roles, features, screens, states, entities/fields/relationships,
   business rules, actions, endpoints, integrations, acceptance, and use cases.
2. Require explicit epistemic status/lifecycle on every atomic record; enforce evidence/decision,
   field type/required/null/default/enums/validation/computed semantics, ownership/source of truth,
   cardinality/invariants/persistence, API auth/request/response/errors/pagination/idempotency,
   events/jobs, and safe example payloads.
3. Enforce exact visible-action equality and non-dangling
   `action -> state -> entity/field -> transport -> endpoint/local/navigation/browser -> integration
   -> acceptance -> use-case step` traces, additive ID evolution, explicit retirement/supersession,
   and rejection of secrets, silent drops, untrusted commands, or material unresolved records.

#### Scope

- Files: `design-prototype/tools/product-contract.js` (new), `design-prototype/tools/product-contract.schema.json` (new), `design-prototype/tools/prototype.example.json`, `design-prototype/tools/test/product-contract/` (new), `tests/test_design_prototype_product_contract.py` (new), `tests/test_design_prototype_implementation_spec_contract.py` (new)
- Dependencies: none

#### Definition of Done

- [ ] `product-contract.json` is the one editable canonical source and no record receives a default status.
- [ ] Validator rejects each missing/dangling trace, missing evidence, stale lineage, dropped field, conflicting same-ID edit, secret, and material unresolved item.
- [ ] A forward API-backed fixture round-trips without losing data/API/relationship semantics.
- [ ] Tests include mutation cases proving the validator can fail.

#### Test scenarios

- **Unit:** schema and epistemic-state validation for entities, APIs, integrations, and retirement.
- **Integration:** a full action trace and a later additive feature remain valid while incompatible same-ID edits fail.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-07, IMPL-08, IMPL-09

### IMPL-07: Generate cumulative product and technical views from the contract

**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-03`
**Source:** `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-01`
**Severity/Priority:** high
**Workstream:** G — contract projections
**Reasoning tier:** high

#### Context

Current use-case generation treats the source as optional and cannot carry domain/API decisions.
Workshop changes must merge by ID and regenerate every published view from the canonical revision.

#### What to do

1. Migrate/compatibly project legacy `usecases.json` from the canonical contract, then prevent it
   from remaining a second editable truth.
2. Extend generators, review pages, refresh, captures, `.fig`, and package history to emit
   `docs/usecases.md`, technical implementation documentation, built reviewer payloads, and digest
   metadata from exactly the same canonical revision.
3. Define merge-by-ID workshop semantics: preserve union, reject divergent same-ID edits, and permit
   deletion only via an explicit retirement/supersession record with decision source.

#### Scope

- Files: `design-prototype/tools/build-usecases.js`, `design-prototype/tools/build-implementation-spec.js` (new), `design-prototype/tools/refresh.js`, `design-prototype/templates/usecases.html`, `design-prototype/templates/prototype-refresh.yml`, `design-prototype/tools/test/refresh/`, `design-prototype/tools/test/review-pages/`, `tests/test_prototype_refresh_workflow_contract.py`, `tests/test_design_prototype_product_contract.py`, `tests/test_design_prototype_implementation_spec_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] Generated product and technical views identify their contract revision/digest and expose the same stable IDs.
- [ ] Refresh fails closed for missing/stale generated outputs and regenerates tests, captures, `.fig`, and package history after an additive feature.
- [ ] Merge preserves the published/local union and catches divergent same-ID edits.
- [ ] Legacy compatibility is lossless or explicitly retired; no second hand-authored source survives.

#### Test scenarios

- **Unit:** generator output escapes/reporting and detects stale digest or a dropped field.
- **Integration:** forward fixture receives a feature increment, refreshes all package outputs, and round-trips through the workshop merge.

#### Dependencies

- Blocked by: IMPL-06
- Blocks: IMPL-09

### IMPL-08: Enforce real, tested effects for every visible prototype action

**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-04`
**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-03`
**Severity/Priority:** high
**Workstream:** H — executable prototype behavior
**Reasoning tier:** high

#### Context

A `data-terminal` marker, generic form, or toast is not product behavior. The static prototype
format remains valid only when every visible control maps to a stable contract action and its
named, observable outcome is executed across relevant demo state.

#### What to do

1. Replace toast-only/terminal success semantics with a generated action-behavior contract that
   accepts navigation, state mutation, validation workflow, download/generated artifact, or rendered
   domain result; a toast may confirm but cannot be the sole effect.
2. Require every visible `data-action-id` to map to a canonical action and use-case step; unavailable
   controls must be removed, not labelled as prototype-only.
3. Generate and run browser behavior coverage across the relevant language, viewport, auth,
   density, inventory, empty/loading/error/permission states; add no-op and toast-only mutation
   cases that fail.

#### Scope

- Files: `design-prototype/SKILL.md`, `design-prototype/templates/proto-tools.js`, `design-prototype/tools/test/`, `tests/test_design_prototype_scaffold_contract.py`, `tests/test_design_prototype_product_contract.py`
- Dependencies: none

#### Definition of Done

- [ ] Every action visible in a complete prototype has exact contract/action/use-case coverage and a real observable effect.
- [ ] Static and browser checks reject dead controls, generic terminals, and toast-only handlers.
- [ ] Relevant state/language/viewport variations are exercised and confirmations remain allowed only beside the real effect.
- [ ] The no-framework/static delivery boundary is retained.

#### Test scenarios

- **Unit:** visible-action inventory equality and invalid action/result combinations.
- **Integration:** browser fixture executes a persistence, download, validation failure, and rendered-result action through relevant state variants.

#### Dependencies

- Blocked by: IMPL-06, IMPL-07
- Blocks: IMPL-09

### IMPL-09: Emit and validate an implementation-readiness package

**Source:** `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-01`
**Source:** `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-02`
**Severity/Priority:** high
**Workstream:** I — readiness package
**Reasoning tier:** high

#### Context

`SPEC_COMPLETE` proves the product contract is internally coherent; it does not prove it is safe
to plan against a real target. A package needs a deterministic guarded admission path and cannot
turn static prototype code or package IDs into production/lifecycle facts.

#### What to do

1. Add a versioned implementation-readiness manifest plus deterministic validation commands that
   reference contract digest, prototype revision, target repository 40-character baseline, current
   material API assumptions, generated output digests, assets/captures, and `.fig`.
2. Distinguish `SPEC_COMPLETE` from `IMPLEMENTATION_READY`; readiness validates target/API drift and
   blocks missing target revision, stale output, unsafe command, material unresolved decision, or
   incomplete trace.
3. Generate a reviewer/readiness handoff that reports exact evidence, resolved/unresolved decisions,
   refresh dependencies, and no secrets/personal data.

#### Scope

- Files: `design-prototype/tools/build-implementation-package.js` (new), `design-prototype/tools/validate-implementation-package.js` (new), `design-prototype/tools/prototype.example.json`, `design-prototype/tools/test/implementation-package/` (new), `tests/test_design_prototype_implementation_spec_contract.py`, `tests/test_prototype_delivery_handoff_contract.py` (new), `design-prototype/SKILL.md`
- Dependencies: none

#### Definition of Done

- [ ] Package validity is deterministic and separate from lifecycle closure.
- [ ] `IMPLEMENTATION_READY` requires valid target/API drift checks beyond `SPEC_COMPLETE`.
- [ ] The guard rejects each stated readiness blocker and stale package output.
- [ ] Fixture package exposes only explicit observed/inferred/proposed/unresolved facts and safe examples.

#### Test scenarios

- **Unit:** validate manifest revision/digest, target baseline, stale output, and no-command/no-secret rules.
- **Integration:** API-backed forward fixture passes readiness, then a target/API change invalidates it until regenerated.

#### Dependencies

- Blocked by: IMPL-06, IMPL-07, IMPL-08
- Blocks: IMPL-10, IMPL-11

### IMPL-10: Admit readiness packages into ordinary lifecycle findings and guide cards

**Source:** `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-02`
**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-05`
**Severity/Priority:** medium
**Workstream:** J — implementation-guide admission
**Reasoning tier:** high

#### Context

The package is structured specification evidence, not a lifecycle store. `impl-guide` must admit
it by validating freshness/drift and emitting ordinary OP findings before cards, without repeating
research whose exact evidence is still current.

#### What to do

1. Add an explicit validated-package input path to `impl-guide`; on admission run the deterministic
   readiness/drift checks and emit a canonical OP report with Expected effects and Handoff before
   creating cards.
2. Require package-derived cards to use emitted OP findings as `Source:` and a separate
   `Specification refs:` line containing every `package@commit::stable-ID` it implements; preserve
   original review refs when the package is combined with them.
3. Cover UI/domain/data/API/integration/migration/security/observability/testing exactly once per
   declared package concern, surface drift/unresolved material as gates, and never write package IDs
   into lifecycle scope or recreate the original research ledger.

#### Scope

- Files: `impl-guide/SKILL.md`, `references/prototype-implementation-package.md` (new), `references/operator-intake-research.md`, `tests/test_prototype_delivery_handoff_contract.py`, `tests/test_lightweight_contract.py`, `tests/test_skill_behaviour.py`
- Dependencies: none

#### Definition of Done

- [ ] A valid package is admitted only after target/API validation and emits ordinary OP findings before cards.
- [ ] Package-derived cards carry exact OP `Source:` refs and distinct `Specification refs:` values.
- [ ] In-scope package concerns are losslessly covered once; drift/material unresolved conditions stop at a named gate.
- [ ] Tests prove no duplicate research, no package-native lifecycle identity, and no card creation from stale input.

#### Test scenarios

- **Unit:** package-only and package-plus-review input selection, OP projection, and missing decision gate.
- **Integration:** a generated guide preserves all package stable IDs and original review refs while current target drift blocks admission.

#### Dependencies

- Blocked by: IMPL-05, IMPL-09
- Blocks: IMPL-11

### IMPL-11: Preserve active findings through consolidation and combined outcome closure

**Source:** `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-02`
**Source:** `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-02`
**Severity/Priority:** medium
**Workstream:** K — projection and end-to-end proof
**Reasoning tier:** high

#### Context

An OP-admission report and later IV/EFF reports are active lifecycle sources. Presentation
consolidation must preserve them without replacing the ordered original effect-source set; a
combined closing verification must still produce one independently measured outcome per source.

#### What to do

1. Generalize presentation consolidation to every active findings report (`OP`, `IV`, `EFF` as well
   as established review types), preserving native severity and exact refs without minting new IDs.
2. Connect the admission and phase contracts so a combined guide can retain original source set,
   selectively repair target work, refresh cumulative verification evidence, and dispatch outcomes
   one source at a time against the same chain head.
3. Add forward end-to-end fixtures and contract tests for package admission, exact trace cards,
   selective repair/verification, two initial source outcomes, EFF branch narrowing, and final
   achieved readings; update shared documentation/installation only where a new dispatch is mandatory.

#### Scope

- Files: `merge-reviews/SKILL.md`, `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/prototype-implementation-package.md`, `tests/test_prototype_delivery_handoff_contract.py`, `tests/test_review_cycle_phase_contract.py`, `tests/test_skill_behaviour.py`, `CLAUDE.md`
- Dependencies: none

#### Definition of Done

- [ ] A projection may combine OP/IV/EFF sources without losing native identity/severity or becoming an effect source itself.
- [ ] A combined clean chain triggers one outcome review per original source; later EFF processing stays in its own branch.
- [ ] The forward fixture proves all package/card/verification/outcome traces and green complete gates without touching SPA CZ Admin or legacy backlog.
- [ ] Documentation names the conditional dispatches without duplicating a state store or executor.

#### Test scenarios

- **Unit:** active findings are preserved in a projection and invalid foreign/legacy IDs are rejected from target scope.
- **Integration:** seven-source-ref cycle produces two outcomes, repairs only an emitted EFF branch, and ends only when its latest reading is achieved.

#### Dependencies

- Blocked by: IMPL-01, IMPL-04, IMPL-05, IMPL-09, IMPL-10
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Executable delivery phase contract | IMPL-01 | `references/review-cycle-phase-contract.py` | IMPL-02, IMPL-03, IMPL-04, IMPL-11 |
| Research-before-OP intake | IMPL-05 | `references/operator-intake-research.md` | IMPL-10 |
| Canonical product contract | IMPL-06 | `product-contract.json` and design-prototype tools | IMPL-07, IMPL-08, IMPL-09 |
| Readiness package admission | IMPL-09 | package validator and `references/prototype-implementation-package.md` | IMPL-10, IMPL-11 |

## Execution plan

Runtime and workspace mode: resolve at execution time per `references/runtime-execution.md`.
The shared working directory requires disjoint file ownership; cards that share a file run in
dependency order.

### Round 1 — `high`

- **Agent A — delivery-contract core** — IMPL-01 — files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`, `tests/test_finding_guard.py` — complexity: L — reasoning: high
- **Agent E — intake contract** — IMPL-05 — files: `references/operator-intake-research.md`, `references/review-cycle-change-entry.md`, `tests/test_operator_intake_research_contract.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/fixtures/skill-behaviour/routing-briefs.json` — complexity: M — reasoning: high
- **Agent F — product-contract core** — IMPL-06 — files: `design-prototype/tools/product-contract.js`, `design-prototype/tools/product-contract.schema.json`, `design-prototype/tools/test/product-contract/`, `tests/test_design_prototype_product_contract.py`, `tests/test_design_prototype_implementation_spec_contract.py` — complexity: L — reasoning: high

### Round 2 — `high` (after Round 1)

- **Agent B — implementation invocation** — IMPL-02 — files: `start-impl/SKILL.md`, `tests/test_lightweight_contract.py` (owned sections), `tests/test_skill_behaviour.py` (owned sections) — complexity: M — reasoning: high
- **Agent C — verification invocation** — IMPL-03 — files: `impl-verify/SKILL.md`, `tests/test_lightweight_contract.py` (owned sections), `tests/test_skill_behaviour.py` (owned sections) — complexity: M — reasoning: high
- **Agent G — contract projections** — IMPL-07 — files: `design-prototype/tools/build-usecases.js`, `design-prototype/tools/build-implementation-spec.js`, `design-prototype/tools/refresh.js`, `design-prototype/templates/usecases.html`, design-prototype Node test subtrees, `tests/test_prototype_refresh_workflow_contract.py` — complexity: L — reasoning: high

### Round 3 — `high` (after Round 2)

- **Agent D — cycle orchestration** — IMPL-04 — files: `review-cycle/SKILL.md`, `references/goal-loop.md`, `tests/test_goal_loop_contract.py` — complexity: L — reasoning: high
- **Agent H — executable behavior** — IMPL-08 — files: `design-prototype/SKILL.md`, `design-prototype/templates/proto-tools.js`, `design-prototype/tools/test/behavior/`, `tests/test_design_prototype_scaffold_contract.py` — complexity: L — reasoning: high

### Round 4 — `high` (after Round 3)

- **Agent I — readiness package** — IMPL-09 — files: `design-prototype/tools/build-implementation-package.js`, `design-prototype/tools/validate-implementation-package.js`, `design-prototype/tools/test/implementation-package/`, `tests/test_prototype_delivery_handoff_contract.py` — complexity: L — reasoning: high
- **Agent J — guide admission** — IMPL-10 — files: `impl-guide/SKILL.md`, `references/prototype-implementation-package.md`, `tests/test_prototype_delivery_handoff_contract.py` (owned sections) — complexity: L — reasoning: high

### Round 5 — `high` (after Round 4)

- **Agent K — projection and end-to-end proof** — IMPL-11 — files: `merge-reviews/SKILL.md`, integration sections of `review-cycle/SKILL.md`, `references/prototype-delivery-phase-machine.md`, `references/prototype-implementation-package.md`, `tests/test_prototype_delivery_handoff_contract.py`, `CLAUDE.md` — complexity: L — reasoning: high

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---:|---|---|---|---|
| 1 | 3 | IMPL-01, IMPL-05, IMPL-06 | L | high | none |
| 2 | 3 | IMPL-02, IMPL-03, IMPL-07 | L | high | Round 1 |
| 3 | 2 | IMPL-04, IMPL-08 | L | high | Round 2 |
| 4 | 2 | IMPL-09, IMPL-10 | L | high | Round 3 |
| 5 | 1 | IMPL-11 | L | high | Round 4 |

## Handoff

- Source: `docs/audits/merged-review-v2.md`
- Scope: `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#{OP-01,OP-02,OP-03,OP-04,OP-05}`, `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#{OP-01,OP-02}`
- State: `planned`
- Evidence: `d99ad1197a56a21a99518063fb8b44f803d675bf`; `python3 references/finding_guard.py open --root .` reports all seven target refs as unplanned
- Next: `/start-impl docs/impl-guides/merged-review-v2-impl-guide-20260808-1514.md`
