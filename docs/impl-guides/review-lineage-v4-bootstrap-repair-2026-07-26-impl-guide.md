# Implementation Guide — V4 Review-Lineage Bootstrap and Repair

- **Source:** conversation plus blocked V4 implementation verification on 2026-07-26; cross-review audit of extended-code-review, product-review, conversion-review, ux-review, and merge-reviews
- **Generated:** 2026-07-26
- **Severity filter:** low (all findings, including P0–P2)
- **Toolkit version:** 1.11.0

## V4 lineage

- **Status:** BLOCKED — graphless bootstrap exception. This file is deliberately not a V4 artifact.
- **Project / planning run / guide artifact:** N/A. No root review run, report artifact, case records, or graph frontier exist yet.
- **Source provenance:** uncommitted working tree at the time of the audit; the preceding verification was correctly blocked by LEDGER_UNAVAILABLE and was not recorded as a successful verification.
- **Authority:** this plan authorizes repair of the V4 mechanism only. It is not implementation, verification, merge, deployment, release, or live evidence, and it must not be presented to the current start-impl resolver as V4-authoritative.

## Semantic retrieval

- **Semantic summary:** Repair the V4 case graph so every code, product, conversion, and UX review creates immutable, hash-verified source evidence; make guide, implementation, merge, and verification preserve that evidence without false closure, scope bypasses, or reconciliation deadlocks.
- **Delivery state:** planned (one-time bootstrap exception only).
- **Retrieval terms:** V4 review ingress, review artifact hash, review case mapping, partial verification, retry scope, reconciliation, UX conversion external build.

## Bootstrap admission and boundary

The normal V4 entry condition is absent: all four root-review skills currently
emit only Markdown reports and no V4 run, artifact, case, relation, or
observation events. Creating a normal V4 guide from that state would fabricate
provenance. This guide is therefore a narrowly scoped remediation plan.

Before any card is complete:

1. Do not initialize a ledger only to make this guide appear valid.
2. Do not register this guide, the blocked verification, or the conversation as
   a successful review, implementation, or verification artifact.
3. Do not set a case to verified_resolved, infer deployment, or infer live state.
4. Do not use latest, a branch name, an artifact retrieval handle, or a host-local
   path as authority.

After IMPL-1 through IMPL-8, run a fresh, real root review against a canonical
snapshot, let it create V4 evidence, and generate a new V4-authoritative
successor guide from that artifact. That successor — not this bootstrap file —
is the input to normal start-impl.

## Findings inventory

| ID | Severity | Finding | Covered by |
|---|---|---|---|
| F-01 | P0 | No root-review producer records a V4 review run, artifact, cases, relations, or observations. | IMPL-2, IMPL-3, IMPL-4 |
| F-02 | P0 | A first guide has no safe bootstrap path or canonical dirty-worktree snapshot. | IMPL-1, IMPL-2 |
| F-03 | P0 | Artifact digest validation is format-only; guide content digest is self-referential. | IMPL-1 |
| F-04 | P0 | start-impl omits attempt_progressed and required integration source/proof. | IMPL-6 |
| F-05 | P0 | An attempt is incorrectly required to cover every guide case, blocking independent workstreams. | IMPL-6 |
| F-06 | P0 | A verification containing one unresolved case cannot close another resolved case. | IMPL-7 |
| F-07 | P0 | conversion-review and ux-review mark items Fixed on re-audit and remove issue history without an impl-verify closure. | IMPL-4 |
| F-08 | P0 | merge-reviews selects reports by latest/highest rather than explicit V4 sources and has no provenance-preserving merge. | IMPL-5 |
| F-09 | P1 | Case fingerprints are stored but do not drive duplicate, regression, or ambiguity handling. | IMPL-2 |
| F-10 | P1 | A retry can narrow its scope and bypass an earlier unresolved case. | IMPL-6, IMPL-7 |
| F-11 | P1 | Reconciliation can become permanently impossible after a conflict returns to one head. | IMPL-8 |
| F-12 | P1 | Code-review guidance says a review can mark/remove RESOLVED, contradicting impl-verify-only closure. | IMPL-3, IMPL-9 |
| F-13 | P1 | Reports expose local IDs or filenames but not V4 artifact/run/ref/digest identity. | IMPL-3, IMPL-4 |
| F-14 | P1 | Conversion and UX external-build/release boundaries are not represented as V4 evidence. | IMPL-4 |
| F-15 | P1 | CLAUDE.md says review skills write observations, but the producers do not. | IMPL-9 |
| F-16 | P2 | Failed or unresolved verification writes a non-canonical evidence_state value. | IMPL-7 |
| F-17 | P2 | Ledger errors can be translated into GENESIS, so append does not reliably fail closed. | IMPL-1, IMPL-8 |
| F-18 | P2 | impl-verify documentation names fields that do not match resolver input. | IMPL-7, IMPL-9 |

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Canonical snapshot and artifact proof | IMPL-1 | lineage package and shared V4 reference | IMPL-2–IMPL-9 |
| Root-review ingress receipt | IMPL-2 | lineage model/resolver/CLI | IMPL-3–IMPL-5 |
| Stable review-case projection | IMPL-2 | lineage model plus report metadata | IMPL-3–IMPL-5, IMPL-9 |
| Case-scoped attempt and verification evidence | IMPL-6, IMPL-7 | lineage model/resolver and skills | IMPL-8, IMPL-9 |

---

### IMPL-1: Make bootstrap, snapshot identity, and artifact integrity fail closed

**Source:** F-02, F-03, F-17
**Severity/Priority:** P0
**Workstream:** A — lineage foundation
**Model:** opus
**Complexity:** XL

#### Context

The existing command initializes a graph through separately appended events, and
the model accepts a syntactically valid sha256 string without proving that it
matches report bytes. A dirty worktree is allowed as a ref concept, but there is
no deterministic snapshot generator or verifier. This makes the very first
review and guide either unsafe or unrecoverable after a partial write.

#### What to do

1. Define one canonical, host-agnostic repository snapshot manifest. It must
   specify normalized relative paths, byte digest, file mode where relevant,
   symlink target where relevant, explicit exclusions, repository identity, and
   an exact ref-set digest. It must not encode an absolute workspace path,
   hostname, branch-as-authority, or a dot component identifier.
2. Add a snapshot generator and verifier that are deterministic for the same
   repository state and reject a changed, missing, extra-in-scope, or
   differently typed file.
3. Make graph initialization atomic from the caller's perspective. Either append
   the complete initialization batch atomically or provide an idempotent,
   verifiable recovery protocol that cannot create an ambiguous half-initialized
   graph after a crash between events.
4. Make artifact registration bind the declared content digest to actual,
   finalized bytes. A report/guide must be finalized and hashed before
   registration; a later mutation must be detectable. Remove any
   self-referential guide-digest design.
5. Validate project, repository, component, locator, and ref fields at the
   trust boundary. Component identifiers must be meaningful project components,
   not a synthetic dot root.
6. Treat storage, parsing, and head-resolution failures as unavailable/error.
   Never convert a LedgerError to GENESIS or append on an uncertain frontier.
7. Document the snapshot and recovery contract in references/lineage-v4.md.

#### Scope

- lineage package, CLI, event-store persistence, resolver, and their tests
- references/lineage-v4.md

#### Definition of Done

- [ ] A dirty worktree produces one deterministic snapshot manifest and digest on repeated runs.
- [ ] A changed file, changed symlink, changed executable bit, and changed in-scope file set all fail verification.
- [ ] Artifact registration rejects a digest that does not match finalized bytes.
- [ ] A guide has a content digest generated externally from its final bytes, never a digest calculated over text that contains itself.
- [ ] Initialization is atomic or safely resumable and idempotent after every injected crash boundary.
- [ ] Ledger failures fail closed with an unavailable/error result; no GENESIS fallback occurs.
- [ ] Existing and new lineage tests pass.

#### Edge cases

- Empty repository, ignored files, nested repositories, symlinks, executable
  files, a report outside the repository, a full disk, and recovery after only
  the first durable write.

#### Test scenarios

- **Unit:** Canonicalize the same fixture twice and compare manifest bytes and digest.
- **Unit:** Mutate one permitted filesystem property at a time; each verification fails with a specific reason.
- **Integration:** Interrupt initialization at each event-store boundary, restart, and prove exactly one coherent initial graph.
- **Integration:** Register a report, alter its bytes, and prove resolver/preflight rejects it.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8, IMPL-9

---

### IMPL-2: Add a common root-review ingress and explicit case matching

**Source:** F-01, F-02, F-09
**Severity/Priority:** P0
**Workstream:** A — lineage foundation
**Model:** opus
**Complexity:** XL

#### Context

The resolver has flows for impl-guide, start-impl, impl-verify, and redo review,
but no legal root-review flow. The case fingerprint is stored without being used
to determine whether a report item opens a new case, relates to an existing
case, represents a regression, or is too ambiguous to automate.

#### What to do

1. Introduce one shared root-review ingress contract and CLI/helper for all
   review producers. The successful sequence must create:
   review run, finalized review artifact, stable case records, explicit
   case-to-artifact relations, and one observation per reviewed case.
2. Require the ingress to bind the immutable review artifact to the canonical
   snapshot/ref set from IMPL-1, with a graph frontier/CAS check and a postflight
   lint. It must be usable for an initial root and for a later re-review without
   relying on latest.
3. Define a stable review-case projection: producer-local identifiers and
   normalized fingerprints are inputs, but the canonical V4 case ID is produced
   or explicitly matched by the graph.
4. Implement matching outcomes explicitly: new case, exact existing case,
   related case, regression of a previously resolved case, and ambiguous match.
   Ambiguity must stop automatic closure/merge and require a declared human or
   guided choice; it must not silently deduplicate.
5. Define a source-unavailable result for a review that has no trustworthy
   repository snapshot or external build identity. It can be a useful report,
   but it must not become a source for an implementation guide until the
   evidence boundary is supplied.
6. Add preflight and postflight output that states the source artifact, run,
   ref set, graph heads, cases created/related, and any blocked ambiguity.

#### Scope

- lineage/model.py, lineage/resolver.py, CLI/helper layer, tests
- references/lineage-v4.md
- shared report metadata contract

#### Definition of Done

- [ ] A graphless root review can be safely ingested after IMPL-1.
- [ ] Every ingested review finding has an immutable artifact, run, case relation, and observation.
- [ ] Existing, regression, related, and ambiguous matching states are distinguishable in machine-readable output.
- [ ] An ambiguous fingerprint never causes a silent case merge or closure.
- [ ] A review lacking trustworthy source identity is visibly blocked from planning rather than represented with fake provenance.
- [ ] Preflight/postflight and linter reject missing or inconsistent review evidence.

#### Edge cases

- Four reviews on the same snapshot, duplicate wording with different components,
  a previously verified-resolved issue reappearing, two equally plausible matches,
  and a report generated without source access.

#### Test scenarios

- **Unit:** Exercise each matching outcome and assert exact case/relation state.
- **Integration:** Ingest a root review, a related re-review, and a regression; inspect the full graph ancestry.
- **Integration:** Submit an ambiguous pair and verify planning is blocked with no destructive merge.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-3, IMPL-4, IMPL-5, IMPL-9

---

### IMPL-3: Connect extended-code-review and product-review to V4 ingress

**Source:** F-01, F-12, F-13
**Severity/Priority:** P0
**Workstream:** B — code and product review producers
**Model:** opus
**Complexity:** L

#### Context

extended-code-review and product-review currently materialize Markdown only.
Their report-local finding numbers and versioned filenames do not create
case-level V4 provenance. Code review guidance also permits RESOLVED/removal
semantics that contradict the rule that only impl-verify can set
verified_resolved.

#### What to do

1. Add the common ingress procedure from IMPL-2 to both skills after report
   bytes are finalized and before a report is announced as a planning source.
2. Give each report a compact V4 retrieval header: immutable artifact/run
   identity, content digest, canonical ref set, graph frontier, and a
   case/observation mapping table. Preserve a useful graphless report when
   ingress is blocked, but label it non-plannable.
3. Map code-review and product-review local findings/proposals/gaps to stable
   producer identifiers and normalized case projections. Do not make the
   Markdown row number itself the V4 case ID.
4. Replace review-level “RESOLVED”, “fixed”, deletion, and equivalent closure
   instructions with observational language. A review can say not observed at a
   precise ref; only a valid impl-verify flow can set verified_resolved.
5. Ensure re-review records a new observation and maintains history rather than
   overwriting or deleting the prior report/case evidence.
6. Add focused fixtures that generate each report type, ingest it, and prove
   guide preflight accepts only complete V4 evidence.

#### Scope

- extended-code-review/SKILL.md
- product-review/SKILL.md
- shared review-report helpers/templates and tests as needed

#### Definition of Done

- [ ] Both skills emit V4 evidence when source identity and ingress are available.
- [ ] Both clearly label graphless/source-unavailable output and do not claim planning authority.
- [ ] Every report item maps to a V4 observation through a stable projection.
- [ ] No code or product review can close a case or erase prior V4 evidence.
- [ ] Existing review report quality, atomic write behavior, and audit output location remain intact.

#### Edge cases

- No findings, a report with only product opportunities, duplicate issue text,
  previously resolved case reappearing, and a failed ingress after report
  generation.

#### Test scenarios

- **Integration:** code review → V4 ingress → impl-guide preflight succeeds.
- **Integration:** product review → V4 ingress → impl-guide preflight succeeds.
- **Regression:** a report that says an issue is absent creates an observation,
  not verified_resolved.

#### Dependencies

- Blocked by: IMPL-2
- Blocks: IMPL-5, IMPL-9

---

### IMPL-4: Connect conversion-review and ux-review without losing external boundaries

**Source:** F-01, F-07, F-13, F-14
**Severity/Priority:** P0
**Workstream:** C — conversion and UX review producers
**Model:** opus
**Complexity:** L

#### Context

conversion-review and ux-review also write report-local IDs only. Their delta
sections can call an item Fixed after a re-audit and remove it from known issues,
which creates an unsupported closure path. These reviews are often performed
against an external or running product, so repository, build, deployment, and
live evidence need an explicit boundary rather than invented source provenance.

#### What to do

1. Add the shared V4 review ingress from IMPL-2 to both skills, including a
   compact retrieval header and case/observation table after final report bytes
   are known.
2. Treat UX-nn and CONV-nn as stable producer keys only. Map them through the
   common case matcher; do not equate them with canonical V4 case IDs.
3. Replace delta “Fixed” and issue-removal behavior with case-scoped
   observational states such as observed, not_observed_at_ref, regression, or
   unresolved. Keep old report evidence immutable.
4. Require a trustworthy external build/release identity before a report can be
   used as a V4 implementation source. If it is unavailable, label the result
   source-unavailable/blocked for planning, with no fake repository ref.
5. Keep code state, evidence state, integration state, deployment state, and
   live/release proof separate. Conversion’s testing or release notes must not
   become deployment evidence; UX must state the same boundary.
6. Preserve the existing no-production-write safety protocol and ensure the new
   lineage recording is local/reversible metadata only.

#### Scope

- conversion-review/SKILL.md
- ux-review/SKILL.md
- shared review-report helpers/templates and tests as needed

#### Definition of Done

- [ ] Both skills produce sourceable V4 evidence only when the actual source/build boundary is proven.
- [ ] External-only reviews remain valuable but are unambiguously blocked from impl-guide input.
- [ ] Delta reports never close cases, erase old evidence, or imply deployment/live success.
- [ ] UX-nn and CONV-nn map deterministically or surface an explicit ambiguity.
- [ ] Existing review safety rules and report destinations remain preserved.

#### Edge cases

- Screenshot-only audit, signed-in external environment, no repository checkout,
  build digest available but deployment absent, an issue disappearing visually,
  and an issue regressing after verified resolution.

#### Test scenarios

- **Integration:** conversion review with verified build identity → ingress → guide preflight succeeds.
- **Integration:** UX external-only review → source-unavailable result → guide preflight refuses it.
- **Regression:** delta says not observed while the graph retains the open case and earlier observation.

#### Dependencies

- Blocked by: IMPL-2
- Blocks: IMPL-5, IMPL-9

---

### IMPL-5: Make merge-reviews a provenance-preserving multi-source operation

**Source:** F-08, F-13
**Severity/Priority:** P0
**Workstream:** D — review merge
**Model:** opus
**Complexity:** L

#### Context

merge-reviews currently discovers reports by recency/severity and produces a
Markdown consolidation without V4 source identities. That can select unrelated
reports and destroys the link from a merged finding back to its original
observation.

#### What to do

1. Replace implicit latest/highest report selection for continuation flows with
   explicit source artifact IDs and exact compatible ref sets. Discovery may
   propose candidates for a new root, but never becomes authority.
2. Define compatibility rules: same project/repository, exact or explicitly
   comparable snapshot/ref sets, trusted source state, and no blocked
   source-unavailable report. Surface incompatibility rather than merging it.
3. Register a finalized merged report as its own run/artifact with explicit
   relations to every input artifact and a case mapping that preserves all
   source cases, including a single merged presentation row that represents
   several cases.
4. Do not use merge output to close, deduplicate silently, or alter source-case
   state. Ambiguous overlap remains visible and blocks an automatic change.
5. Pass the complete source/merged provenance set to impl-guide preflight and
   require the new guide to list the cases it plans.

#### Scope

- merge-reviews/SKILL.md
- lineage model/resolver/CLI integration
- merge fixtures and tests

#### Definition of Done

- [ ] A merge has explicit V4 sources, compatible ref evidence, its own immutable artifact, and case-preserving relations.
- [ ] A graphless, wrong-project, incompatible-ref, or source-unavailable report cannot be silently selected as input.
- [ ] A merged table row can retain multiple source cases without losing identities.
- [ ] Merge never creates verified_resolved or deletes source evidence.

#### Edge cases

- Four reports at one snapshot, same issue named differently in two reviews,
  two candidate reports with the same date, incompatible source commits, and an
  external-only UX report.

#### Test scenarios

- **Integration:** code + product + conversion + UX reviews at one ref → merged artifact → guide preflight succeeds.
- **Integration:** incompatible refs or a source-unavailable review → deterministic blocked output.
- **Regression:** re-run merge with different discovery order and prove the explicit-source result is identical.

#### Dependencies

- Blocked by: IMPL-2, IMPL-3, IMPL-4
- Blocks: IMPL-9

---

### IMPL-6: Repair case-scoped implementation attempts and integration proof

**Source:** F-04, F-05, F-10
**Severity/Priority:** P0
**Workstream:** E — implementation lineage
**Model:** opus
**Complexity:** XL

#### Context

The model currently requires an attempt case set to equal the entire guide case
set, preventing independent workstreams or card subsets. start-impl also does
not consistently record attempt_progressed and the required source/proof for an
integration. A narrowed retry can hide unresolved work.

#### What to do

1. Separate guide scope, attempt scope, card scope, and retry scope. An attempt
   may cover a valid explicit subset of guide cases, but the graph must retain
   the unattempted cases and make the remaining work visible.
2. Require every attempt lifecycle transition, including attempt_progressed, to
   carry the selected case set, exact code/ref evidence, and a declared outcome.
3. Require integrations to cite the attempts they integrate, the exact source
   evidence, and the proof run/artifact. Reject integrations missing any
   required source, proof, or compatible ref.
4. Make retry/continuation rules preserve outstanding case obligations. A retry
   may select a subset for work, but cannot make an earlier unresolved case
   disappear from guide/verification completeness or use scope reduction as a
   success path.
5. Define and enforce canonical evidence-state values for implementation
   transitions; never write ad hoc unresolved values outside the schema.
6. Update start-impl prompts, output receipts, resolver preflight/postflight,
   and tests so a parallel card batch does not overwrite another batch’s state.

#### Scope

- start-impl/SKILL.md
- lineage/model.py, lineage/resolver.py, CLI/helper layer, tests
- references/lineage-v4.md

#### Definition of Done

- [ ] Two independent attempts can progress different case subsets of one guide without violating graph invariants.
- [ ] Each implementation attempt records explicit progress, case scope, ref, and outcome.
- [ ] Every integration names valid source attempts and proof evidence.
- [ ] A narrowed retry cannot turn a guide/verification incomplete state into a success.
- [ ] Evidence states are schema-valid and machine-readable.

#### Edge cases

- One-card retry, a failed attempt followed by a partial fix, concurrent
  workstreams, duplicate case selection, integration after a changed snapshot,
  and an attempt with no code change.

#### Test scenarios

- **Unit:** Validate allowed subset attempts and reject empty, foreign, and duplicate case scopes.
- **Integration:** Start two case subsets, progress both, integrate one, and prove the other remains outstanding.
- **Regression:** Retry a narrowed subset after a failed full attempt and prove unresolved cases remain visible.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2
- Blocks: IMPL-7, IMPL-8, IMPL-9

---

### IMPL-7: Make verification case-scoped and reserve closure for valid impl-verify evidence

**Source:** F-06, F-10, F-16, F-18
**Severity/Priority:** P0
**Workstream:** E — implementation lineage
**Model:** opus
**Complexity:** XL

#### Context

A verification containing multiple cases currently behaves all-or-nothing: an
unresolved case prevents a separate resolved case from reaching
verified_resolved. Meanwhile failed/unresolved paths write a non-canonical
evidence state, and skill documentation names identifiers differently from the
resolver.

#### What to do

1. Model verification outcomes per case. A valid impl-verify run may set only
   its positively verified cases to verified_resolved while retaining unresolved,
   blocked, or unverified cases in their correct state.
2. Require each closure to cite the guide case, implementation/integration
   sources, verification run, verification artifact, exact ref set, and
   passing proof. No review, merge, re-audit, or report disappearance can use
   this transition.
3. Make verification completeness explicit: a run may be partial, but it must
   report precisely which guide cases remain outstanding and why. A retry cannot
   rewrite the prior failed/unresolved observation.
4. Replace non-canonical evidence-state writes with the schema’s approved
   values and add a migration/rejection strategy for old malformed events.
5. Align impl-verify instructions, emitted receipt fields, model schema, and
   resolver names. In particular, use the exact verification_run_id and
   verify_artifact_id contract where those are the resolver inputs.
6. Keep code, integration, verification, deployment, release, and live states
   separate in both validation and human-readable output.

#### Scope

- impl-verify/SKILL.md
- lineage/model.py, lineage/resolver.py, CLI/helper layer, tests
- references/lineage-v4.md

#### Definition of Done

- [ ] A valid verification can resolve case A while case B in the same run remains unresolved.
- [ ] Every verified_resolved transition has complete, hash-verified evidence.
- [ ] Partial verification output names all outstanding cases without hiding them.
- [ ] Invalid evidence-state values are rejected or migrated deterministically.
- [ ] Skill documentation and resolver field names agree exactly.
- [ ] No non-verification producer can close a case.

#### Edge cases

- One pass and one fail in one run, no tests available, stale proof at a
  different ref, re-verification after regression, and a report with an unknown
  case ID.

#### Test scenarios

- **Integration:** Verify two cases with opposite outcomes and inspect independent final states.
- **Unit:** Reject missing verification artifact, stale ref, unknown evidence state, and missing integration source.
- **Regression:** A review or merge event attempting verified_resolved fails validation.

#### Dependencies

- Blocked by: IMPL-6
- Blocks: IMPL-8, IMPL-9

---

### IMPL-8: Make conflicts, reconciliation, and recovery reachable and safe

**Source:** F-11, F-17
**Severity/Priority:** P1
**Workstream:** E — implementation lineage
**Model:** opus
**Complexity:** L

#### Context

The current reconciliation logic can require multiple parents after the graph
has already collapsed to one head, permanently locking a legitimate
reconciliation path. Coupled with error-to-GENESIS fallback, this makes
concurrent or recovered work unsafe.

#### What to do

1. Specify reconciliation transitions for zero, one, and multiple current heads
   without weakening CAS/conflict checks. A resolved conflict must be
   representable even if a preceding repair leaves one head.
2. Preserve complete parent/provenance information for every reconciliation;
   do not overwrite or silently choose a competing event.
3. Ensure append, head lookup, recovery, reconciliation, and linter behavior
   fail closed on storage/parsing errors and communicate a repairable
   unavailable/conflict state.
4. Cover interactions with case-scoped attempts and partial verification so a
   reconciliation cannot drop open, unresolved, or regressed cases.
5. Document operational recovery steps that do not involve manually editing
   append-only events.

#### Scope

- lineage/model.py, lineage/resolver.py, event-store/CLI layer, tests
- references/lineage-v4.md

#### Definition of Done

- [ ] Every reachable conflict state has either a valid reconciliation path or a precise, non-destructive block reason.
- [ ] A single-head post-conflict state is not permanently locked out of recovery.
- [ ] Reconciliation retains all relevant parents/evidence and cannot erase unresolved case state.
- [ ] Ledger errors never cause an append on an assumed frontier.
- [ ] Recovery instructions are documented and testable.

#### Edge cases

- Two concurrent review ingresses, crash during recovery, one surviving head,
  three competing heads, reconciliation after partial verification, and a
  corrupt event file.

#### Test scenarios

- **Integration:** Construct each head shape, reconcile it, and lint the resulting graph.
- **Regression:** Inject a LedgerError during head calculation and prove no new event is appended.

#### Dependencies

- Blocked by: IMPL-6, IMPL-7
- Blocks: IMPL-9

---

### IMPL-9: Prove the full four-review lifecycle and correct cross-skill documentation

**Source:** F-01 through F-18
**Severity/Priority:** P0
**Workstream:** F — contract tests and documentation
**Model:** opus
**Complexity:** XL

#### Context

The defect is cross-cutting. Unit tests alone cannot prove that a review created
source evidence, a guide preserved it, an implementation progressed it, a
verification closed only valid cases, and a re-review traced a regression back
to its origin. Documentation currently overstates what review producers do.

#### What to do

1. Add executable end-to-end fixtures for each root producer:
   code review → guide → subset implementation → integration → partial verify →
   re-review; repeat for product, conversion, and UX.
2. Include a four-source merge fixture that proves source provenance and case
   relations survive into the merged artifact and successor guide.
3. Add negative fixtures for graphless report input, source-unavailable external
   review, wrong project/ref, tampered report bytes, ambiguous fingerprint,
   narrowed retry, one-pass/one-fail verification, concurrent heads, and crash
   recovery.
4. Exercise a regression after verified_resolved and prove it traces to the
   original case while opening the correct new observation/review evidence.
5. Update every affected skill and shared guide:
   extended-code-review, product-review, conversion-review, ux-review,
   merge-reviews, impl-guide, start-impl, impl-verify, redo-code-review,
   session-wrap-up, references/lineage-v4.md, CLAUDE.md, AGENTS.md, README,
   and brain-memory provenance instructions where their statements need to
   reflect the implemented contract.
6. Correct the false statement that review skills already write V4 observations.
   Add explicit wording for graphless/source-unavailable output, the
   bootstrap-exception boundary, and the impl-verify-only closure rule.
7. Run all targeted and broader repository tests. Report exact commands,
   artifact paths/digests, graph heads, and the boundary between tested local
   evidence and deployment/live state.

#### Scope

- tests and fixtures
- all affected skills, references, and repository documentation

#### Definition of Done

- [ ] Each of the four root-review paths produces a legal V4 source artifact when its source identity is available.
- [ ] Each source-unavailable path fails planning safely with a useful explanation.
- [ ] The four-review merge preserves every source case and supports a valid successor guide.
- [ ] Case-scoped implementation, partial verification, retry protection,
  regression, tamper detection, reconciliation, and recovery all pass end to end.
- [ ] Documentation describes only behavior actually exercised by tests.
- [ ] A fresh real review creates the first V4-authoritative remediation guide after this bootstrap work.

#### Edge cases

- Parallel reviews at the same ref, an external review with only screenshots,
  a graph with no events, disk-write failure, duplicate local finding IDs across
  report types, and a later deployment that must not be inferred from tests.

#### Test scenarios

- **End to end:** Four legal root reviews → merge → guide → two implementation attempts → integration → mixed-result verify → re-review regression.
- **End to end:** Each invalid provenance condition returns a stable blocked/unavailable result and appends nothing.
- **Manual:** Read every touched skill in a fresh session and confirm the stated command/field names match the tested resolver contract.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4, IMPL-5, IMPL-6, IMPL-7, IMPL-8
- Blocks: a new real root review and the V4-authoritative successor guide

---

## Execution plan

### Round 0 (sequential bootstrap)

- **Agent 1 — Workstream A: lineage foundation** — IMPL-1, IMPL-2 — files: lineage package, shared V4 reference — complexity: XL — model: opus

The same agent owns this round because snapshot, artifact, bootstrap, event, and
resolver contracts are coupled. Do not create a synthetic V4 event for this
guide during the work.

### Round 1 (parallel after Round 0)

- **Agent 2 — Workstream B: code and product review producers** — IMPL-3 — files: extended-code-review, product-review, their fixtures — complexity: L — model: opus
- **Agent 3 — Workstream C: conversion and UX review producers** — IMPL-4 — files: conversion-review, ux-review, their fixtures — complexity: L — model: opus
- **Agent 4 — Workstream E: implementation lineage** — IMPL-6, IMPL-7, IMPL-8 — files: start-impl, impl-verify, lineage model/resolver — complexity: XL — model: opus

IMPL-6, IMPL-7, and IMPL-8 must remain one workstream because they edit the
same state machine and resolver.

### Round 2 (sequential integration)

- **Agent 5 — Workstream D: review merge** — IMPL-5 — requires: Workstreams B and C — complexity: L — model: opus
- **Agent 6 — Workstream F: contract tests and documentation** — IMPL-9 — requires: Workstreams A through E — complexity: XL — model: opus

### Round 3 (sequential evidence reset)

1. Run a fresh root review at the current canonical snapshot.
2. Record it through the repaired ingress and lint/postflight the graph.
3. Generate and hash a new V4-authoritative implementation guide from the new
   source artifact.
4. Use normal start-impl only with that successor guide and explicit resolver
   inputs.

| Round | Agents | Cards | Complexity | Model | Dependencies |
|---|---:|---|---|---|---|
| 0 | 1 sequential | IMPL-1, IMPL-2 | XL | opus | none |
| 1 | 3 parallel | IMPL-3, IMPL-4, IMPL-6–IMPL-8 | XL | opus | Round 0 |
| 2 | 2 sequential | IMPL-5, IMPL-9 | XL | opus | Round 1 |
| 3 | 1 sequential | fresh V4 review and successor guide | XL | opus | Round 2 |

## Completion boundary

Completion of this file means that the mechanism has been repaired and proven
locally. It does not mean that any review finding has been implemented,
deployed, released, or verified live. Only the fresh V4-authoritative successor
guide may begin that normal lifecycle.
