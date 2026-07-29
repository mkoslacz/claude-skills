# Implementation Guide — Complete active-backlog coverage without mixed provenance

- **Source:** `docs/impl-guides/active-backlog-art_active_backlog_proposal_20260729.md`
- **Generated:** 2026-07-29
- **Severity filter:** n/a — an operator proposal has no severity model; all three capability cases are in scope
- **Toolkit version:** 1.28.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_active_backlog_plan_20260729` / `art_active_backlog_plan_20260729`
- **Based on:** source artifact `art_active_backlog_proposal_20260729` at `sha256:7a333362ec8da98ca4de903d7acdadbef10e68cf3eec05b8b65c1b68eb4e08d7`, producing run `run_active_backlog_proposal_20260729`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:5fa57cd7c95d55d0ddb1b8c3f2e758e4a4724b21984932dfd2254e777a58c930`; graph frontier at planning preflight was `evt_a0be8c1c2efc1d7ccf5cd5c4`. This is one operator proposal, not a merged review.
- **Cases:** `case_2d8d176d1d8b3f2253b846f2`, `case_3136de5fc22591bc1141f5d4`, `case_655c5cff5b9e3031f34143bf` — all `kind: capability`; each card below names exactly one source item.
- **Authority:** this immutable guide is neither an attempt nor evidence that any historical case is fixed, verified, integrated, or closed. It changes the producer contract so a later run can account for every active case lawfully.

## Semantic retrieval

- **Semantic summary:** A redo review currently shows graph-open work for an operator but treats that section as reporting only; an implementation guide then plans only newly observed source rows. The result can be a correct source-bound guide which is still an incomplete operational backlog. The repair is a re-derived active-planning set and a **plan set**: one immutable guide per lawful local source artifact/ref group, plus exact verification, target-review, or owner-carry handoffs for every other active row.
- **Delivery state:** planned — not implementation, verification, merge, deployment, or live proof.
- **Source provenance:** the operator proposal above, at the exact source ref set above.
- **Retrieval terms:** active case census; redo review; source-bound guide; plan set; prior guide coverage; implemented but unverified; foreign target review; owner carry; no mixed provenance.

---

## Non-negotiable coverage contract

At one explicit graph frontier, an active case is every non-closed case in the
requested project scope. `redo-code-review` must re-derive, rather than carry
forward prose, a read-only `active_planning_set`. Each row contains at least:

| Field | Why it is authoritative |
|---|---|
| canonical case ID and current work state | prevents title-based duplicates and hidden retries |
| source artifact, run, exact ref set, producer literal, and observation | preserves the only lawful guide source |
| attempt / integration / verification evidence state | distinguishes unstarted work from implemented-but-unverified work |
| measured target root and source-root relation | prevents a source repository from planning a foreign repair |
| current-tree measurement or its explicit unavailability | does not turn historical prose into a current defect |
| one disposition and its receipt / prerequisite | makes the coverage total auditable |

Every active row has **exactly one** disposition:

1. `new_local_guide` — a fresh guide whose source is that row's own local
   source artifact/ref group;
2. `existing_guide` — an already registered guide that names the same case and
   remains the next implementation route;
3. `verification_handoff` — an implemented or environmentally blocked attempt
   needs `/impl-verify` or named external evidence, never a blind code retry;
4. `scoped_target_review` — the case's repair target is another repository or
   its current measurement is stale/unavailable; only a fresh target review may
   open target cases;
5. `owner_carry` — the target is an external system or owner-controlled
   boundary, with a concrete carry brief and no pretend local card.

No disposition closes a case. A plan-set index is an operational projection,
not an evidence artifact and not an alternate source for an implementation
guide. Source-only `/impl-guide` behaviour remains the default; the active
backlog route is available only from a verified redo-review receipt and must
re-derive after a graph or code frontier changes.

---

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Read-only, structured active-planning set with total dispositions | IMPL-1 | `redo-code-review/SKILL.md`, supporting deterministic helper/tests as needed | IMPL-2, IMPL-3 |
| Source-bound active-backlog **plan set**, never a mixed-source mega-guide | IMPL-2 | `impl-guide/SKILL.md`, lineage/planner helper/tests as needed | future redo → impl-guide runs |
| Coverage and provenance contract suite | IMPL-3 | `tests/`, relevant lineage projection/resolver contract tests | IMPL-1, IMPL-2 and future changes |

## Workstream A — Re-derive what is active before choosing work

**Attempt:** `attempt_active_backlog_a_redo_projection`
**Hypothesis ID:** `hyp_267656ffd9aba9cc` — `sha256:267656ffd9aba9cc7490b35658afc68a76dac15dbe1c4efadbc0f1bf37e9d04c`
**Approach digest:** `sha256:5c683df21655a8e356e556cc4d0a1e4d42115669a247cd471769d57861038423`

**Hypothesis:** A redo review that emits an exact read-only active-planning set, rather than an unconnected prose appendix, gives the planner every fact needed to account for every active case without reopening, closing, or reclassifying it by title.

**Approach:** Teach `redo-code-review` to emit an exact, read-only active-planning set that classifies every non-closed case by its source provenance, target root, attempt evidence, and lawful next disposition.

### IMPL-1: Make redo review produce the active-planning set

**Source:** `art_active_backlog_proposal_20260729`#item `PROP-a24509eefd13`
**Case ID:** `case_2d8d176d1d8b3f2253b846f2`
**Source artifact:** `art_active_backlog_proposal_20260729` at `sha256:7a333362ec8da98ca4de903d7acdadbef10e68cf3eec05b8b65c1b68eb4e08d7`
**Severity/Priority:** n/a — capability
**Workstream:** A — Re-derive what is active before choosing work
**Model:** opus

#### Context

`## Open on the graph` is deliberately read-only today, which protects the
ledger but leaves the planner no total, machine-checkable routing contract.
The missing operation is not admission: a redo review must not manufacture
observations, update a historical artifact, or move case state. It is a
deterministic projection of the current graph plus fresh measurements that says
which next authority can act on each row.

#### What to do

1. Add an explicit active-backlog mode to the redo-review procedure, retaining
   the present source-only report and `## Open on the graph` behaviour for
   ordinary reviews.
2. Resolve the requested project/repository scope and exact graph frontier;
   derive every non-closed case from graph state, not from the previous report's
   heading or filenames.
3. Produce a structured `active_planning_set` companion/section with the fields
   and five dispositions in the coverage contract above. Bind it to the exact
   review source/ref set and graph heads it observed.
4. Measure only what the target/root relation permits. A foreign or external
   target records a target-review or owner-carry prerequisite; it is never
   described as fixed or placed in a source-root implementation card.
5. For a case with an existing guide, record its artifact ID and whether it is
   still a lawful next route. For `implemented` / `unverified` evidence,
   record the verification contract and missing environmental evidence instead
   of proposing an identical retry.
6. Make stale source refs, unavailable source bytes, ambiguous targets, and
   code/head movement named states that force re-derivation or a scoped review.
   Do not silently drop such rows.

#### Scope

- Files: `redo-code-review/SKILL.md`; only the smallest supporting parser,
  projection, fixture, and test files needed to make output deterministic
- Dependencies: none
- Must not change: case lifecycle, `ingest-*`, resolver provenance rules, or
  registered historical artifacts

#### Definition of Done

- [ ] A redo active-backlog run emits one row for every active project case at
  its declared graph frontier
- [ ] Every row includes the canonical source artifact/ref and exactly one of
  the five dispositions
- [ ] The output is read-only: a before/after graph event and case census is
  unchanged by deriving it
- [ ] Foreign, external, stale, and unavailable rows remain visible with their
  named prerequisite; none becomes a local repair claim
- [ ] A moved graph/code frontier invalidates the old planning set rather than
  allowing a stale planner handoff
- [ ] The regular redo-review flow remains source-only and does not promise a
  mixed guide

#### Test scenarios

- **Unit:** an active-case fixture covering all five dispositions yields a
  stable set ordered by canonical case ID.
- **Integration:** a redo run with a local unstarted case, an existing guide,
  an implemented/environmental case, a foreign case, and an external case
  produces five rows and no graph event.

#### Dependencies

- Blocks: IMPL-2 and IMPL-3

## Workstream B — Turn the census into a lawful plan set

**Attempt:** `attempt_active_backlog_b_plan_set`
**Hypothesis ID:** `hyp_a20aac8a620721d6` — `sha256:a20aac8a620721d6822cc9fa07ea8e9a45d9e99715f4d8bf35307d80b41ba353`
**Approach digest:** `sha256:a3bbe9c0d39760f2cc59ef99c95c7a89de5ea95161feefb2c14a35916d487b46`

**Hypothesis:** A planner that creates a set of source-bound guides and explicit non-code handoffs can cover all active work without weakening the V4 rule that a guide's cases must have observations on its declared source artifact/ref.

**Approach:** Teach `impl-guide` to consume a redo active-planning set into a coverage-complete plan set, preserving one immutable source-bound guide per local source group and emitting handoffs instead of mixed-provenance cards.

### IMPL-2: Make impl-guide account for every active row without mixing sources

**Source:** `art_active_backlog_proposal_20260729`#item `PROP-800c3d21f6c2`
**Case ID:** `case_3136de5fc22591bc1141f5d4`
**Source artifact:** `art_active_backlog_proposal_20260729` at `sha256:7a333362ec8da98ca4de903d7acdadbef10e68cf3eec05b8b65c1b68eb4e08d7`
**Severity/Priority:** n/a — capability
**Workstream:** B — Turn the census into a lawful plan set
**Model:** opus

#### Context

The resolver correctly refuses a normal guide that combines cases from
different source artifacts or refs. Replacing that refusal with an aggregate
source would destroy the evidence boundary and make historical observations
look current. The planner needs an aggregate *index*, not aggregate guide
provenance.

#### What to do

1. Add an active-backlog entry path to `impl-guide` that accepts only a verified
   redo active-planning set at its exact graph/source frontiers. Keep ordinary
   report/proposal/merged-review routing unchanged.
2. Validate the full set before writing any guide: canonical IDs are unique;
   every active case appears once; every disposition is recognised; source
   artifact/ref and target-root relation are present; and all stated frontiers
   are current or lawfully carried forward.
3. Partition `new_local_guide` rows by their **own** source artifact and exact
   ref group. Create and register one immutable guide per partition, each
   resolved with that source's cases only. Never use the active-backlog index as
   a guide source and never make one mixed guide merely to meet coverage.
4. Put `existing_guide` rows into the coverage index with the registered guide
   receipt; do not duplicate their cards. Route `verification_handoff` rows to
   `/impl-verify` with the attempt/evidence IDs and exact missing proof.
5. Emit a concrete commissioned target-review brief for `scoped_target_review`
   rows, naming the target root, cases, measurement scope, and requirement that
   only fresh target observations may open target cards. Emit an owner-carry
   brief for external boundaries with named owner, required evidence, and
   return trigger.
6. Write a dated coverage index outside artifact registration. It is a
   projection proving total disposition, never a substitute for any source
   guide, attempt, verification, or closure.
7. Fail atomically before registration if any active row is omitted, duplicated,
   has an unsafe disposition, or a planned source group would fail the existing
   resolver's source-observation check.

#### Scope

- Files: `impl-guide/SKILL.md`, its referenced planner/projection helpers and
  focused tests; `references/lineage-v4.md` only if the existing contract needs
  a normative plan-set definition
- Dependencies: IMPL-1
- Must preserve: one-source guide resolver invariant, immutable artifacts,
  existing explicit merged-review route, and no guide-created cases

#### Definition of Done

- [ ] An active-backlog run produces a coverage index whose rows equal the
  active-case census, with one and only one disposition per case
- [ ] Each new guide resolves against one original source artifact/ref group;
  `MISSING_REF:source_observation` remains a refusal for an illegal mixed card
- [ ] Existing-guide, verification, scoped-target-review, and owner-carry rows
  have executable handoff receipts rather than placeholder prose
- [ ] The planner neither opens cases from its cards nor marks any case closed
- [ ] A failure in one partition leaves no partially registered plan set
- [ ] A normal source-only impl-guide invocation has no changed output or
  widened authority

#### Test scenarios

- **Contract:** two active local cases from different source refs yield two
  guides plus one index, never a mixed guide.
- **Routing:** a prior guide, an implemented/environmental attempt, a foreign
  target, and an external harness each produce their required non-code receipt.
- **Negative:** absent source observation, duplicate ID, stale frontier, or
  unmeasured target causes no guide registration.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-3

## Workstream C — Make a coverage regression impossible to hide

**Attempt:** `attempt_active_backlog_c_contracts`
**Hypothesis ID:** `hyp_339269619e6e1761` — `sha256:339269619e6e17612c8cbe4e756ec99fe8066766a5b49a76f833f7787f2c2df9`
**Approach digest:** `sha256:12a7d930b8f1a8f5a1d375d32ae582cfb1d84be6f3e05be0f7f0ab4ad25d54a5`

**Hypothesis:** Fixture-backed coverage and provenance assertions will make an omitted active case, a false local card, or a blind retry fail before a guide is registered.

**Approach:** Add contract-level fixtures that make every active-case disposition and source-bound coverage decision reproducible and reject missing, duplicate, or unsafe routes.

### IMPL-3: Lock the active-backlog contract with focused tests

**Source:** `art_active_backlog_proposal_20260729`#item `PROP-f448a4a1cc5b`
**Case ID:** `case_655c5cff5b9e3031f34143bf`
**Source artifact:** `art_active_backlog_proposal_20260729` at `sha256:7a333362ec8da98ca4de903d7acdadbef10e68cf3eec05b8b65c1b68eb4e08d7`
**Severity/Priority:** n/a — capability
**Workstream:** C — Make a coverage regression impossible to hide
**Model:** opus

#### Context

A prose promise that all open work is covered recreates the original gap. The
test boundary must exercise the same graph projections and resolver that reject
mixed provenance, not a mock list of titles that can drift from the ledger.

#### What to do

1. Build minimal, readable graph fixtures with representative cases for: new
   local work; a pre-existing guide; implemented-but-unverified environmental
   work; a foreign target; an external boundary; a stale/unavailable source;
   and two local source refs that cannot share a guide.
2. Test active-planning-set determinism, total active-case coverage, exactly-one
   disposition, canonical ID ordering, source/ref preservation, and zero graph
   mutations during redo derivation.
3. Test planner atomicity and all refusal paths before artifact registration:
   missing/duplicate rows, stale head, missing source observation, mixed source
   group, forged target relation, and blind retry of implemented work.
4. Test the real resolver against every generated guide partition; do not
   weaken resolver assertions merely to pass the plan-set feature.
5. Add an end-to-end contract fixture asserting that fresh target review is the
   only route that can create target-repository cards from a foreign source.
6. Run the focused suite, then the repository's full unit suite required by
   `CLAUDE.md`; record exact commands, result counts, and known unrelated
   failures in the implementation report.

#### Scope

- Files: focused `tests/test_*active*`, lineage resolver/projection test modules,
  and only production files changed by IMPL-1/IMPL-2
- Dependencies: IMPL-1 and IMPL-2

#### Definition of Done

- [ ] Every representative active state has a fixture and an asserted lawful
  disposition
- [ ] The tests fail when an active case is omitted, duplicated, planned under
  another source, or silently routed as local despite a foreign/external target
- [ ] The tests fail when an implemented/unverified case becomes a new code
  attempt without new hypothesis/evidence
- [ ] Real `resolve` calls verify every generated local guide partition
- [ ] Focused and full required suites pass, with their evidence recorded

#### Test scenarios

- **Regression:** reproduce the six-new / sixteen-historical split; the index
  reports all twenty-two rows and never produces a single cross-source guide.
- **Cross-root:** an app report names a toolkit target; the source planner emits
  a target-review brief, while only the target review can create new toolkit
  findings.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2

---

## Execution order

1. Implement and test IMPL-1 on a disposable graph fixture; record the
   read-only active-planning set shape.
2. Implement IMPL-2 against that exact shape; validate every partition through
   the real resolver before registering a guide.
3. Implement IMPL-3 alongside the two changes and run the full unit suite.
4. Use the resulting skill once on the current app graph. Its output must be a
   plan set/coverage index: existing V3 guides remain immutable, local V2R work
   receives its own source-bound guide, environmental V2 work receives
   verification handoffs, toolkit work receives a scoped target review, and the
   external harness receives an owner carry brief.

## Out of scope

- Editing any registered guide or review to make it look complete after the fact
- Treating old foreign findings as new target cases without a fresh target
  observation
- Marking a case fixed, verified, integrated, or closed from the coverage index
- Relaxing V4 source/ref provenance to enable one visually convenient guide
