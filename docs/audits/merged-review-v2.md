# Merged Review v2

## Metadata

**Toolkit version:** 7.2.0

| Source | Path | Version / date | Audited ref | Evidence mode |
|---|---|---|---|---|
| `[OP]` original operator scope | `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md` | v7.2.0, 2026-08-08 12:53 | toolkit `c455deb110278b016eb6dbe29249a9f2a24e26b1`; read-only SPA CZ Admin evidence at its named revisions | local contract, lifecycle, test, runtime, and memory readings; model-prior explicitly isolated as hypothesis; web not needed |
| `[OP]` additive prototype handoff scope | `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md` | v7.2.0, 2026-08-08 13:41 | toolkit `0ac2dc55f4690d9eb41dfb8aa80f44757d1e5bda` | local prototype/delivery contract and generator readings; canonical local memory; model-prior explicitly isolated as hypothesis; web not needed |

**Merge moment:** commit `0ac2dc55f4690d9eb41dfb8aa80f44757d1e5bda` — *docs: plan convergent review and prototype repairs* — tracked tree clean before the new additive report and this presentation artifact.

**Types not included:** code `[CR]`, product `[PR]`, UX `[UX]`, conversion `[CONV]`, legal `[LEG]`. Both selected sources are operator-findings reports. The `[OP]` label below is presentation metadata, not an extension of the review-type vocabulary.

**Coverage caveats — condensed `NOT CHECKED` scope:**

- Both reports are targeted operator investigations, not whole-project or area-sweep reviews. They make no claim about unrelated open findings in this repository.
- SPA CZ Admin was inspected only as read-only evidence of cumulative-documentation and fake-functionality failures. Its dirty working tree and application code are outside the implementation target.
- No current external API or production schema was supplied. This merge specifies how a future API-backed prototype must capture those facts; it does not invent an endpoint or database design now.
- A validated static prototype remains a specification and executable example, not production code. The target repository, security boundary, runtime constraints, and current API must still be checked at implementation time.

## Summary

Seven actionable findings form one delivery scope: two `high` prototype-contract defects and five `medium` delivery/documentation defects.

The original report fixes the execution system around the work: conformance must loop through implementation and selective verification until cumulatively clean; outcome measurement must start only then and carry only failed effects into the next round; prototype behavior must be cumulatively documented and fully functional; conversational planning must research before it emits findings. The additive report closes the remaining translation gap: the cumulative prototype contract must also encode the domain/data/API/integration decisions needed for production, and the validated package must become a first-class input to `impl-guide` and Review Cycle.

These are complementary obligations. Rich technical documentation without real behavior can faithfully describe a fake prototype. Real behavior without the data/API contract still forces engineers to rediscover the product. Direct handoff without the corrected nested verification/outcome loop would only deliver the wrong sequence faster.

## Legal stop-lines

None stated. No legal review participated, so this is absence of legal evidence rather than a compliance conclusion.

## Finding projection

| Source finding | Area | Severity | Location | Problem/evidence | Recommendation |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-04` | `[OP]` prototype behavioral completeness | high | `design-prototype/SKILL.md`; prototype contract/generator/browser tests; read-only SPA CZ Admin evidence | The skill permits unbuilt product actions to terminate in a prototype toast, while static and browser checks can count markers or sheet opening as successful functionality. The observed SPA contains eleven terminal actions, seven generic forms, and a non-persistent approval that pass this weak contract. | Give every visible product action a stable action ID and a documented use-case step with a real navigation, mutation, validated workflow, generated/downloadable artifact, or rendered domain result. Toasts may confirm an effect but never replace it. Remove unavailable actions from the product surface and execute every relevant path across required states in browser tests. |
| `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-01` | `[OP]` implementation-ready prototype specification | high | `design-prototype/SKILL.md`; `design-prototype/tools/build-usecases.js`; generated documentation and refresh/package workflow | The planned cumulative use-case contract still ends at behavior. Current generators have no canonical place for domain entities, field/schema rules, relationships, state machines, API operations, integrations, migrations, evidence status, or unresolved technical decisions, and would not preserve such data losslessly. | Extend the same stable feature/use-case/action identity graph into one versioned machine-readable implementation specification. Trace each relevant action through state transition, domain/data read-write, validation/permission, and observed or proposed integration. Generate product and technical views from that source, tag every claim by epistemic status, preserve it additively, and fail readiness for missing mappings or material unresolved decisions. |
| `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-01` | `[OP]` verification repair loop | medium | `review-cycle/SKILL.md`; `references/goal-loop.md`; `start-impl`; `impl-verify`; `outcome-review`; lifecycle guard/tests | The cycle can measure outcomes after a dirty verification, re-verify without new implementation evidence, and lose earlier verified results when a scoped report marks them `not checked`. | Implement an explicit dirty-verification repair loop: repair only failed/partial/blocked target cards, bind each verification to the exact new implementation report, aggregate cumulative card closure across the report chain, retain global regression/holistic checks, and prohibit outcome measurement until the current target is clean. |
| `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-02` | `[OP]` outcome feedback loop | medium | Review Cycle artifact pointers, goal loop, outcome handoffs and tests | Failed effect findings can be lost because planning and later outcome measurement fall back to the root source or latest verification rather than the latest effect source. | Carry exact Markdown pointers for root, work, and effect sources plus guide/implementation/verification chain. When outcome emits `EFF-nn`, plan only that report, verify its work to clean, and measure that effect source next; achieved effects emit nothing and cannot re-enter. Bound/gate stops are blocked, never success. |
| `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-03` | `[OP]` cumulative product specification | medium | Design Prototype use-case schema, generator, workshop merge, refresh/package history, captures and `.fig` | Use cases are optional state stories and remained byte-identical while substantial observed feature work accumulated. Workshop replacement can silently discard newer published cases. | Make one cumulative product contract mandatory for interactive prototypes with stable feature/action/use-case IDs, full behavior steps and outcomes, tests, deep links, lineage, generated docs, captures, `.fig`, and package history. Merge by ID, gate divergent edits, and allow removal only through explicit retirement or supersession. |
| `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#OP-05` | `[OP]` researched conversational intake | medium | `impl-guide/SKILL.md`; `review-cycle/SKILL.md`; change-entry reference; memory/web/routing fixtures | Raw conversational bullets can become source findings before materials, target code/runtime, memory, external-current facts, and model hypotheses are reconciled; the operator receives no complete execution preview. | Add one conditional shared intake reference used before OP emission by loose-chat `impl-guide` and direct-change/capability Review Cycle. Preserve brief IDs, record an evidence ledger and web decision, keep model knowledge hypothetical, gate missing material decisions, map brief to finding/effect/preview, and print what will be done. Improve honest Polish routing without a new skill or lower threshold. |
| `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#OP-02` | `[OP]` prototype-to-delivery handoff | medium | Design Prototype handoff/readiness manifest; `impl-guide` input contract; Review Cycle multi-source delivery semantics | A prototype is explicitly not an `impl-guide` input. A review must translate it into findings, discarding structured decisions and repeating discovery. A presentation merge preserves IDs but cannot become the sole effect source because outcome review measures one original report per run. | Emit a validated implementation-readiness package and accept its path explicitly in `impl-guide`. Admission checks current target/API drift, gates unresolved decisions, and losslessly projects implementable effects into ordinary OP findings before card creation. Cards use those OP refs as lifecycle `Source:` and carry separate `package@commit::stable-ID` specification refs across UI/domain/data/API/migration/security/observability/testing. Review Cycle retains the original effect-source set and, after one combined clean conformance chain, runs outcome review once per original source report. Prototype changes invalidate stale readiness evidence. |

Every source finding occurs exactly once above. Related rows remain separate because their observable and remediation differ: product behavior, technical implementation semantics, delivery intake, and lifecycle ordering cannot close one another.

## Quick wins

- Establish the canonical identity/schema and evidence-status vocabulary before expanding renderers or handoffs. Every downstream generator, workshop merge, readiness guard, and guide card depends on that shape.
- Reuse the existing `usecases.json` build/refresh pipeline and exact-ref merge semantics where they remain sound; add generated views rather than creating independently edited documents.
- Add the failure fixtures before changing success prose: toast-only action, missing action-to-endpoint mapping, dropped schema field, stale package revision, unresolved material decision, and combined closing report with two effect sources.

## Strategic recommendations

- **One canonical source, several generated views.** Product stories, technical documentation, reviewer pages, readiness manifests, and handoff summaries should project the same stable IDs. Independent authoring surfaces recreate the drift this work is meant to remove.
- **Facts and design decisions are different data.** `observed`, `inferred`, `proposed`, `unresolved`, and reasoned `not applicable` status must survive generation and appear beside source/ref/date boundaries. Current API facts can be refreshed; product proposals remain explicit decisions.
- **Readiness is a gate, not a marketing label.** A package is implementation-ready only when every relevant action has behavioral and technical traceability, all material decisions are resolved, generated outputs match the canonical revision, and the target-repository/API validation reports no unhandled drift.
- **Combined planning must not merge effect identity.** One guide may cover all seven refs and one verification chain may close them, but outcome measurement runs against each original report because each owns its own expected effects.

## Invariants to protect

- Markdown reports remain lifecycle-authoritative. No graph database, sidecar registry, receipt, or second executor is introduced.
- Existing committed reports and plans are immutable. This merge projects their refs; it neither edits them nor mints replacement finding IDs.
- A prototype remains static and framework-free unless the host project already dictates otherwise, but its external static/browser contract and generated readiness checks are mandatory.
- Real product actions cannot be dead, toast-only, or generic demo terminals. A confirmation is allowed only alongside an independently observable effect.
- No endpoint, schema, field, rule, or relationship is invented as an observed fact. Material uncertainty is a gate; model knowledge is a labeled hypothesis.
- Credentials, tokens, personal data, and sensitive production payloads never enter prototype fixtures or generated documentation.
- `impl-guide` admission validates freshness and target drift, emits ordinary OP lifecycle identities, and does not repeat already evidenced discovery merely to change formats. Package IDs remain specification refs, never card-closing identities.
- Every scoped verification requires a newer exact implementation report. Full regression and holistic checks stay global even when card inspection is selective.
- Outcome review starts only after cumulative conformance closure and runs once per original source report against the same closing verification chain.
- No version bump, rejection, destructive migration, scope expansion, or unavailable-material decision proceeds without its existing operator gate.

## Merge notes

**This is an additive superseding planning view, not a lifecycle rewrite.** The earlier five-finding report and its committed cycle plan remain historical and open. The second report adds two new identities because they describe newly supplied outcomes. The next guide must bind cards to all seven original refs, so independent verification closes the old and new scopes without duplicate findings.

**The sources are outside the declared five review types, and that is explicit.** Both are canonical operator-findings reports with stable IDs, complete expected effects, and complete handoffs. The merge is permitted as a presentation convenience because it preserves those exact identities. `[OP]` is only a reader label; no tool derives review coverage from it.

**No rows were de-duplicated.** The closest pairs are original `OP-03` versus additive `OP-01` and original `OP-05` versus additive `OP-02`. The first pair distinguishes product behavior from production data/API architecture; the second distinguishes researched conversational intake from a validated prototype-package input. Each needs different evidence and can fail independently.

**Effect sources remain plural.** This merge is not a source report and owns no expected effects. A future guide follows the refs in `## Finding projection`. Once the combined target is conformantly clean, the Review Cycle runs outcome review separately for the original 12:53 report and the additive 13:41 report against the same closing verification-chain head. Any emitted `EFF-nn` report then becomes its own narrowed work/effect source.

**Web was correctly skipped for this emission.** The missing contract is fully established by local skills, generators, tests, reports, memory, and the operator's requirement. A future prototype that claims an existing external API contract must use the shared research gate and primary/current API evidence before marking it `observed`.

## Handoff

- Source: `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md`, `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md`
- Scope: `docs/audits/operator-findings-20260808-1253-review-cycle-prototype-research.md#{OP-01,OP-02,OP-03,OP-04,OP-05}`, `docs/audits/operator-findings-20260808-1341-prototype-implementation-spec.md#{OP-01,OP-02}`
- State: `reviewed`
- Evidence: current commit `0ac2dc55f4690d9eb41dfb8aa80f44757d1e5bda`; exact source evidence E-01–E-09 and E-01–E-08; `finding_guard.py` validation required before delivery
- Next: `/impl-guide docs/audits/merged-review-v2.md low`
