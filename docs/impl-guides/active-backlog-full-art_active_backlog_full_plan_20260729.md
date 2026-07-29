# Implementation Guide — Complete active-backlog coverage from either code-review entry point

- **Source:** `docs/impl-guides/active-backlog-art_active_backlog_proposal_20260729.md`
- **Generated:** 2026-07-29
- **Severity filter:** n/a — all three source capability cases remain in scope
- **Toolkit version:** 1.28.0

## Lineage

- **Project:** `project_claude_skills` / `github.com/mkoslacz/claude-skills`; initiative `N/A`
- **Planning run / guide artifact:** `run_active_backlog_full_plan_20260729` / `art_active_backlog_full_plan_20260729`
- **Based on:** source artifact `art_active_backlog_proposal_20260729` at `sha256:7a333362ec8da98ca4de903d7acdadbef10e68cf3eec05b8b65c1b68eb4e08d7`, producing run `run_active_backlog_proposal_20260729`, at exact `ref_set` `repo_claude_skills` / `toolkit` → `sha256:5fa57cd7c95d55d0ddb1b8c3f2e758e4a4724b21984932dfd2254e777a58c930`.
- **Supersedes:** `art_active_backlog_plan_20260729`. The prior guide remains immutable history; this is its execution revision, not a mutation of it.
- **Cases:** `case_2d8d176d1d8b3f2253b846f2`, `case_3136de5fc22591bc1141f5d4`, `case_655c5cff5b9e3031f34143bf` — all `kind: capability`; each card below names exactly one source item.
- **Authority:** this immutable guide is neither an attempt nor evidence that any historical case is fixed, verified, integrated, or closed. It changes the producer and planner contracts only.

## Operator scope clarification

The source proposal named `redo-code-review`. The operator subsequently made the
required compatibility explicit: the same active-backlog route must be available
from **both** `extended-code-review` and `redo-code-review`. This revision keeps
the source proposal and its three capability cases, expands the implementation
surface, and supersedes the earlier redo-only guide. It does not create a new
case, edit a registered document, or weaken source provenance.

## Semantic retrieval

- **Semantic summary:** A full or delta code review currently prints graph-open work but does not hand a total, machine-checkable routing contract to the planner. The repair is an opt-in, read-only `active-planning-set` projection available from both review entry points, followed by a source-bound plan set: one immutable guide per lawful local source artifact/ref group plus exact verification, target-review, or owner-carry handoffs for every other row.
- **Delivery state:** planned — not implementation, verification, merge, deployment, or live proof.
- **Source provenance:** the operator proposal above, at the exact source ref set above; the scope clarification is recorded in this successor guide.
- **Retrieval terms:** active case census; extended code review; redo code review; source-bound guide; active planning set; plan set; prior guide coverage; implemented but unverified; foreign target review; owner carry; no mixed provenance.

---

## Non-negotiable coverage contract

The normal review and planning flows remain source-only. The expanded route is
entered only by the explicit `--active-backlog` mode of either
`extended-code-review` or `redo-code-review`.

After a review's immutable report has passed detached ingress, the selected
review skill derives a **detached** companion:

```text
docs/audits/active-planning-set-{review_artifact_id}.json
```

It is deliberately not inserted into the review Markdown: the report was
finalized and hashed before ingress, while the planning set must observe the
post-ingress graph frontier that includes that review's own observations. The
companion is an operational projection, never a registered artifact, guide
source, attempt, verification record, or lifecycle writer.

At one explicit graph frontier, an active case is every case whose outcome is
not in `INACTIVE_OUTCOMES`. The common projection must derive, not trust from
copied prose:

| Required row data | Why it is authoritative |
|---|---|
| canonical case ID and current work/evidence state | prevents title-based duplicates and hidden retries |
| source artifact, run, exact ref set, producer literal, and observation | preserves the only lawful guide source |
| registered-guide and attempt/evidence references | separates unstarted work from existing routes and implemented-but-unverified work |
| measured target root and source-root relation | prevents a source repository from planning a foreign repair |
| current-tree measurement or named unavailability | does not turn historical prose into a current defect |
| exactly one disposition and its receipt/prerequisite | makes total coverage auditable |

Each active row has exactly one disposition:

1. `new_local_guide` — a fresh guide whose source is that row's own local
   source artifact/ref group;
2. `existing_guide` — a registered guide already names the same case and
   remains its lawful next implementation route;
3. `verification_handoff` — an implemented or environmentally blocked attempt
   needs `/impl-verify` or named external evidence, never a blind code retry;
4. `scoped_target_review` — repair belongs to another repository or the current
   target measurement is stale/unavailable; only a fresh target review may open
   target cases;
5. `owner_carry` — an external system or owner-controlled boundary has a named
   owner, required evidence, and return trigger.

The helper resolves source observation, artifact/run/ref, guide and attempt
references from the graph instead of trusting strings in the companion. It
fails before writing when IDs are omitted, duplicated or unknown; the frontier
is divergent or stale; a source is unlawful; a disposition is unknown; or its
required evidence is absent. It appends no graph event.

`impl-guide --active-backlog <companion>` must re-derive and validate the set
at the declared current frontier. It partitions only `new_local_guide` rows by
their own source artifact and exact ref group, then calls the ordinary resolver
for every partition. It places every other disposition in a dated coverage
index with executable receipts. It never uses the index as a guide source and
never constructs a mixed-source mega-guide.

The existing writers register one guide at a time. Therefore validate every
partition and resolver gate **before** the first registration; if a later CAS
write fails, stop, preserve the resumable coverage index, and never claim an
atomic all-partition registration that did not occur.

---

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Shared read-only active-planning-set projection and validator | IMPL-1 | `lineage/active_planning.py`, `lineage/cli.py`, `references/lineage-v4.md` | both review skills, IMPL-2, IMPL-3 |
| Explicit `--active-backlog` mode and detached companion | IMPL-1 | `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md` | IMPL-2 |
| Source-bound active-backlog plan set, never a mixed guide | IMPL-2 | `impl-guide/SKILL.md` | future full/redo review → planner runs |
| Coverage, provenance and read-only contract suite | IMPL-3 | `tests/`, profile harness, project docs | IMPL-1, IMPL-2 and future changes |

## Workstream A — Derive one factual active set from either review

**Attempt:** `attempt_active_backlog_full_a_review_projection`
**Hypothesis ID:** `hyp_67a46ebb2adccba5` — `sha256:67a46ebb2adccba53c7e0f7aab01fe1fbfee7fa7d0eeda9732210375d2ab24c2`
**Approach digest:** `sha256:ddc5cc1b20bb53fbdfad81ba4c4022f2f1a0266bea7d1e0fdba91c2ef207f5ad`

**Hypothesis:** A full or redo review that derives the same active-planning set
from the current graph gives the planner total coverage without changing case
lifecycle.

**Approach:** Introduce one shared active-planning-set contract that both full
and delta code reviews derive from the current graph before finalization.

### IMPL-1: Make both code-review entry points emit a verified active-planning set

**Source:** `art_active_backlog_proposal_20260729`#item `PROP-a24509eefd13`
**Case ID:** `case_2d8d176d1d8b3f2253b846f2`
**Source artifact:** `art_active_backlog_proposal_20260729` at `sha256:7a333362ec8da98ca4de903d7acdadbef10e68cf3eec05b8b65c1b68eb4e08d7`
**Severity/Priority:** n/a — capability
**Workstream:** A — Derive one factual active set from either review
**Model:** opus

#### Context

`## Open on the graph` is intentionally a read-only human report today. Both
review entry points need an opt-in, machine-checkable projection without
silently changing their normal source-only behaviour. `project-cases` is not a
sufficient substitute: it intentionally exposes only a subset of provenance,
so a dedicated projection must resolve the source/guide/attempt facts from the
graph itself.

#### What to do

1. Add `lineage/active_planning.py` with a pure, read-only
   `project_active_planning_set(root, request)` API. It must load one resolved
   head, enumerate exactly the cases whose outcome is active, order rows by
   canonical case ID, resolve observation → artifact/run/ref and relevant
   guide/attempt facts, validate the reviewer's measured route assessment, and
   append nothing.
2. Add `active-planning-set --root . --request <json>` to
   `references/lineage-v4.py` / `lineage/cli.py`. The request must enumerate a
   route assessment for every active case. Validate exact coverage, unique IDs,
   a current graph frontier, allowed source/target relationships, and one of
   the five dispositions with its mandatory receipt fields. Reject omissions,
   duplicates, stale or parallel heads, forged source/ref data, illegal local
   planning, and an implemented case routed to a blind retry.
3. Define the normative JSON schema, route requirements, sidecar location and
   non-authority boundary in `references/lineage-v4.md`. Keep it compact and
   name the source facts that the helper resolves instead of trusting from the
   request.
4. Add explicit `--active-backlog` modes to both
   `extended-code-review/SKILL.md` and `redo-code-review/SKILL.md`. Keep their
   ordinary invocation and existing `## Open on the graph` section unchanged.
   In the mode, finalise and ingress the immutable review first; only after a
   complete receipt derive the detached sidecar bound to that post-ingress
   review receipt and graph frontier. Do not amend the review Markdown.
5. Require the review to record current target measurement or explicit
   unavailability. A foreign/external/stale target stays visible as a
   `scoped_target_review` or `owner_carry` prerequisite; it is never claimed as
   a local code repair.
6. Register the new dispatcher operation as a read-only operation in
   `lineage/profile_harness.py`, including routine inventory/classification and
   public API coverage. Update `lineage/__init__.py` only if its public API
   convention requires it.

#### Scope

- Files: `lineage/active_planning.py`, `lineage/cli.py`,
  `lineage/profile_harness.py`, `references/lineage-v4.md`,
  `extended-code-review/SKILL.md`, `redo-code-review/SKILL.md`, focused tests,
  and exact inventory/documentation files made stale by the new module/command
- Dependencies: none
- Must not change: case lifecycle, ingest writers, normal review output,
  resolver provenance rules, or registered historical artifacts

#### Definition of Done

- [ ] Either review skill, but only with `--active-backlog`, produces a
  post-ingress detached sidecar with one validated row for every active case
- [ ] Default full and redo review remain source-only and still render their
  read-only `## Open on the graph` behaviour unchanged
- [ ] The projection resolves source facts from the graph and accepts exactly
  one valid disposition per row
- [ ] Foreign, external, stale and unavailable rows remain visible with named
  prerequisites; none becomes a local repair claim
- [ ] Before/after graph event and case census are identical when the helper
  derives or validates a set
- [ ] A moved graph/code frontier invalidates the old set rather than allowing
  a stale planner handoff

#### Test scenarios

- **Unit:** a representative fixture covering all five dispositions yields a
  stable, canonical-ID-ordered set whose facts match graph observations.
- **Integration:** full and redo active-backlog modes each derive the same
  post-ingress companion contract, while ordinary modes do not promise one.
- **Negative:** omitted/duplicate active IDs, divergent head, stale ref,
  forged source/ref, missing target measurement and blind implemented retry
  are refused without a graph event.

#### Dependencies

- Blocks: IMPL-2 and IMPL-3

## Workstream B — Turn either census into lawful source-bound coverage

**Attempt:** `attempt_active_backlog_full_b_plan_set`
**Hypothesis ID:** `hyp_9bb9edda27b2d9ee` — `sha256:9bb9edda27b2d9eea9b59d22bc991b3588213ccbe2bb3228e928214b9015334e`
**Approach digest:** `sha256:8d526581f1045a5cb9af3a88d126dca3115454f8b94253c92abfe5302646564f`

**Hypothesis:** A planner that accepts a verified active-planning set from
either code-review producer can cover every active case without weakening the
one-source guide rule.

**Approach:** Make impl-guide consume a verified active-planning set from either
review producer and emit only source-bound guide partitions plus explicit
handoffs.

### IMPL-2: Make impl-guide consume either review producer without mixed provenance

**Source:** `art_active_backlog_proposal_20260729`#item `PROP-800c3d21f6c2`
**Case ID:** `case_3136de5fc22591bc1141f5d4`
**Source artifact:** `art_active_backlog_proposal_20260729` at `sha256:7a333362ec8da98ca4de903d7acdadbef10e68cf3eec05b8b65c1b68eb4e08d7`
**Severity/Priority:** n/a — capability
**Workstream:** B — Turn either census into lawful source-bound coverage
**Model:** opus

#### Context

The resolver correctly refuses a normal guide that combines cases from different
source artifacts or refs. The active-planning companion is an input manifest,
not a source artifact; using it as a guide source would destroy the observation
boundary. Both full and redo reviews must be accepted only through the same
validated sidecar contract.

#### What to do

1. Add an explicit `impl-guide --active-backlog <companion-path>` entry path.
   It accepts only a sidecar that names a completed `extended-code-review` or
   `redo-code-review` receipt and passes `active-planning-set` re-derivation at
   its declared graph/source frontiers. Keep ordinary report/proposal/
   merged-review routing unchanged.
2. Validate the full set before any guide registration: canonical IDs are
   unique; every active case appears once; every disposition is recognised;
   source artifact/ref and target-root relation are current; and each local
   partition passes the ordinary resolver on its own source cases.
3. Partition only `new_local_guide` rows by their **own** source artifact and
   exact ref group. Create one immutable guide per partition. Never use the
   companion as a guide source and never make one mixed guide merely to meet
   coverage.
4. Put `existing_guide` rows into a dated coverage index with its registered
   guide receipt; do not duplicate cards. Route `verification_handoff` rows to
   `/impl-verify` with attempt/evidence IDs and missing proof. Emit a concrete
   target-review brief for `scoped_target_review` and an owner-carry brief for
   external boundaries.
5. Validate all planned partitions and their ordinary resolver results before
   the first registration. If a later CAS append fails, stop, retain the
   resumable index and exact completed receipts, and state that no atomic
   aggregate registration exists.
6. Write the coverage index outside artifact registration. It proves total
   disposition only; it cannot open a case, replace a source guide, start an
   attempt, record verification, or close work.

#### Scope

- Files: `impl-guide/SKILL.md`, its relevant planner contract tests, and only
  the shared validator/reference files necessary to consume both producers
- Dependencies: IMPL-1
- Must preserve: one-source guide resolver invariant, immutable artifacts,
  explicit merged-review route, and no guide-created cases

#### Definition of Done

- [ ] Active-backlog planning accepts a verified sidecar from either full or
  redo review and produces a coverage index equal to its active-case census
- [ ] Each generated guide resolves against one original source artifact/ref
  group; `MISSING_REF:source_observation` remains a refusal for illegal mixed
  cards
- [ ] Existing-guide, verification, scoped-target-review and owner-carry rows
  contain executable handoff receipts rather than placeholder prose
- [ ] The planner neither opens cases from cards nor marks any case closed
- [ ] A normal source-only impl-guide invocation has no changed output or
  widened authority
- [ ] Later writer failure is reported as resumable partial progress, never as
  a false atomic success

#### Test scenarios

- **Contract:** two local cases from different source refs yield two guide
  partitions plus one index, never a mixed guide, for both producer literals.
- **Routing:** a prior guide, an implemented/environmental attempt, a foreign
  target and an external harness each produce the required non-code receipt.
- **Negative:** wrong producer, absent source observation, duplicate ID, stale
  frontier, forged target relation or invalid sidecar causes no registration.

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-3

## Workstream C — Lock the shared contract and release metadata

**Attempt:** `attempt_active_backlog_full_c_contracts`
**Hypothesis ID:** `hyp_a0c495080b749a6d` — `sha256:a0c495080b749a6d029a7118edee45ac0a6040e4284ec8caa6db58c7317e2876`
**Approach digest:** `sha256:a5126987cdccbf8c7f9f1ed656f5519853a192e03fae19524e7d01ee494dd75b`

**Hypothesis:** Shared contract tests over both review producers and the planner
make omission, mixed provenance, and stale handoff regressions observable before
registration.

**Approach:** Add shared contract tests that prove both review producers, the
planner, and the lineage boundary cannot omit or cross-plan an active case.

### IMPL-3: Make the two-producer coverage regression impossible to hide

**Source:** `art_active_backlog_proposal_20260729`#item `PROP-f448a4a1cc5b`
**Case ID:** `case_655c5cff5b9e3031f34143bf`
**Source artifact:** `art_active_backlog_proposal_20260729` at `sha256:7a333362ec8da98ca4de903d7acdadbef10e68cf3eec05b8b65c1b68eb4e08d7`
**Severity/Priority:** n/a — capability
**Workstream:** C — Lock the shared contract and release metadata
**Model:** opus

#### Context

A prose promise that a review covers everything recreates the original gap. The
tests must exercise the real graph projection and resolver boundary, assert both
producer contracts, and prevent an inventory addition from silently escaping
the profiling harness or project documentation.

#### What to do

1. Add focused `tests/test_lineage_v4_active_planning.py` fixtures for new local
   work, an existing guide, implemented-but-unverified environmental work, a
   foreign target, an external boundary, stale/unavailable measurement, and two
   local source refs that cannot share a guide.
2. Assert deterministic active coverage, exactly one disposition, canonical
   ordering, source/ref preservation and zero graph mutations. Reuse the
   read-only projection test shape instead of a mock title list.
3. Extend review contract tests to pin that **both** review skills offer the
   explicit opt-in mode, generate a post-ingress detached companion, and keep
   normal review output source-only. Extend planner contracts for both producer
   literals, source partitions, handoffs and every refusal path.
4. Update CLI parser/classification/profile-harness contract tests, public API
   tests and all exact inventory counts after adding the new command/module.
   Update `CLAUDE.md`'s lineage module inventory and current-state text so it
   accurately names the public operation.
5. Treat this as a minor capability release: bump `version.txt`, add a concise
   English `CHANGELOG.md` entry, and update only the project documentation that
   becomes factually stale. Do not manufacture a new skill.
6. Run focused tests, then all four required cache-redirected quality gates
   from `CLAUDE.md`. Run the main-tree symlink test only in the main tree. Record
   exact commands, counts, cache locations and any unrelated baseline failure in
   the implementation report.

#### Scope

- Files: focused tests, existing review/planner/profile tests, `CLAUDE.md`,
  `version.txt`, `CHANGELOG.md`, and production files changed by IMPL-1/IMPL-2
- Dependencies: IMPL-1 and IMPL-2
- Must not change: lifecycle outcome rules, historical artifacts, symlink
  materialisation, or unrelated untracked pending files

#### Definition of Done

- [ ] Every representative active state and all five dispositions have a real
  fixture and asserted lawful outcome
- [ ] Tests fail when either review producer omits an active case, a set is
  stale, a row is duplicated, a guide crosses source provenance, or an
  implemented/unverified case is blindly retried
- [ ] Profile harness classifies the new operation as read-only and its exact
  command/routine inventories remain complete
- [ ] Documentation and release metadata describe the new capability accurately
- [ ] Focused and all required repository gates pass with cache redirected

#### Test scenarios

- **Regression:** reproduce the six-new / sixteen-historical split; either
  producer's index reports all twenty-two rows and never generates one
  cross-source guide.
- **Cross-root:** an app review names a toolkit target; the source planner emits
  a target-review brief, while only a fresh target review can create toolkit
  findings.
- **Purity:** before/after event files and `project-cases` output are byte-equal
  around active-planning projection and validation.

#### Dependencies

- Blocked by: IMPL-1, IMPL-2

---

## Execution order

1. Complete IMPL-1 and prove the helper is read-only.
2. Complete IMPL-2 against the concrete helper contract; do not write planner
   instructions that assume a different sidecar schema.
3. Complete IMPL-3, release metadata and the full gate suite.
4. Integrate only after every attempt has a postflight receipt. Do not close any
   capability case; `/impl-verify` alone may record `verified_delivered`.

## Handoff to the attempt writer

| Card | Case | Attempt | Required approach digest |
|---|---|---|---|
| IMPL-1 | `case_2d8d176d1d8b3f2253b846f2` | `attempt_active_backlog_full_a_review_projection` | `sha256:ddc5cc1b20bb53fbdfad81ba4c4022f2f1a0266bea7d1e0fdba91c2ef207f5ad` |
| IMPL-2 | `case_3136de5fc22591bc1141f5d4` | `attempt_active_backlog_full_b_plan_set` | `sha256:8d526581f1045a5cb9af3a88d126dca3115454f8b94253c92abfe5302646564f` |
| IMPL-3 | `case_655c5cff5b9e3031f34143bf` | `attempt_active_backlog_full_c_contracts` | `sha256:a5126987cdccbf8c7f9f1ed656f5519853a192e03fae19524e7d01ee494dd75b` |

All three cases are `kind: capability`: use `approach_digest`, not
`root_cause_digest`; record an eventual successful verification as
`verified_delivered`, never `verified_resolved`.
