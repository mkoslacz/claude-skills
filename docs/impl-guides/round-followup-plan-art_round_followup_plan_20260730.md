# Implementation Guide — Round follow-up for newly admitted findings

- **Source:** docs/impl-guides/round-followup-art_round_followup_proposal_20260730.md
- **Generated:** 2026-07-30
- **Severity filter:** n/a — a proposal has no severity model; all five capability cases are in scope
- **Toolkit version:** 1.30.0

## Lineage

- **Project:** project_claude_skills / github.com/mkoslacz/claude-skills; initiative N/A
- **Planning run / guide artifact:** run_round_followup_plan_20260730 / art_round_followup_plan_20260730
- **Based on:** source artifact art_round_followup_proposal_20260730 at sha256:8680f5f5b7886e08bb0ba13a908131c86b12cf44692d0d894fa7c716365907d2, producing run run_round_followup_proposal_20260730, at exact ref set repo_claude_skills / toolkit → sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8; graph frontier at planning preflight was evt_14a82073e46c359ccfdbf1b4. This is one operator proposal, not a merged review.
- **Cases:** case_29824712e169896224ad5995, case_de3df24e05b74b1a85f51bd1, case_350f8f5cbff40d9fa741eeb4, case_139969ebb07d016bc63aa644, case_8817cce15efa0e6f30a33a41 — all kind: capability; each card below names exactly one source item.
- **Authority:** this immutable plan is not an attempt, implementation, integration, verification, merge, deployment, or live proof. It must not open, retry, or close an existing case while it is planned.

## Semantic retrieval

- **Semantic summary:** Adds a narrow, opt-in operational path for findings first observed while a guide is implemented and independently verified: the graph already admits those findings as open cases, but normal planning accepts one source artifact and active backlog is intentionally a review-wide census, so the missing layer is a receipt-bound round set that yields lawful source partitions and handoffs without inventing a synthetic source or premature closure.
- **Delivery state:** planned — not implementation, verification, merge, deployment, or live proof.
- **Source provenance:** the operator proposal above, at content-addressed worktree ref set sha256:c32bf41e266623179862aada33ea78c09d7086502aaebd76222269eec92702d8.
- **Retrieval terms:** round follow-up; newly admitted findings; source-bound plan set; implementation report; verification report; active backlog; open threads; presentation-only merge.

---

## Operator outcome and non-negotiable boundaries

The implementation must make the following routes visibly different. The
operator gets one convenient entry point for each job; the graph retains the
separate evidence authority underneath it.

| Need | Opt-in route after this change | What it produces | What it must not do |
|---|---|---|---|
| Findings from the just-finished implementation → verification round | /start-impl --follow-findings guide → /impl-verify --follow-findings seed → /impl-guide --follow-findings set | one bounded coverage index, source-bound follow-up guides, and handoffs | select historical work by name, merge sources, or close a fresh finding in its discovering verify |
| Every active case across the project after a current code review | /extended-code-review --active-backlog or /redo-code-review --active-backlog → /impl-guide --active-backlog set | a complete active-case coverage index, multiple source-bound guides, and handoffs | make a mega-guide or claim that ordinary review covers inherited open cases |
| Historic/orphaned/unadmitted material that needs reconciliation | /open-threads explicit-repositories | admission receipts where legal, measurements, and next-route handoffs | plan, merge, start an attempt, or close a case |
| A reader-facing view across explicitly selected review receipts | /merge-reviews explicit-receipts | one presentation-only merged review | merge implementation/verification reports, mint a common guide source, or change case state |

### Round follow-up contract

Use a new detached schema, lineage-round-follow-up-set/v1. It has a
non-authoritative implementation seed and a final verification-bound set:

1. /start-impl --follow-findings writes
   docs/impl-guides/round-followup-seed-{implementation_artifact_id}.json only
   after its implementation report is registered and that exact report's
   findings ingress is complete. The seed contains the full guide receipt,
   implementation report receipt, attempt IDs, exact findings_observed receipt,
   graph heads, and current ref set.
2. /impl-verify --follow-findings seed independently verifies the original guide
   and its selected attempts as usual. Only after its own report is registered
   and its findings ingress is complete does it validate the seed, bind the
   exact verification receipt, and write
   docs/impl-guides/round-followup-set-{verification_artifact_id}.json.
3. /impl-guide --follow-findings set revalidates that exact set and creates a
   resumable coverage index plus one ordinary guide per lawful source tuple, or
   an exact verification/scoped-review/owner handoff.

The final set contains only active canonical cases returned by the two named
findings-ingress receipts. It stores every qualifying round observation and one
deterministically selected source observation per case for planning. Select the
earliest qualifying observation in the round's immutable ingress order; keep
later corroborating observations in the row. Thus the same canonical case cannot
be silently omitted or planned twice when both reports mention it.

The seed and set are read-only operational sidecars. They append no graph event,
open no case, start no attempt, and close no case. A stale graph head, moved code
tree, missing or forged receipt, implementation report not explicitly linked to
the selected attempts, verification report from another guide, incomplete
coverage, duplicate case, or unmeasured target fails closed. Do not retrofit
missing linkage into historical reports: return an explicit unavailable handoff
to a fresh verification instead.

The existing five routing dispositions remain the only ones:
new_local_guide, existing_guide, verification_handoff, scoped_target_review, and
owner_carry. Their validation belongs in one shared read-only core used by both
active backlog and round follow-up; active-planning-set/v1 stays review-only and
total for backward compatibility.

### Closure boundary

The original guide's selected cases may close only through its normal fresh
impl-verify record. A case opened from a finding in the implementation or
verification report has no covered attempt in that verification and therefore
stays open. It can become verified_resolved (defect) or verified_delivered
(capability) only after a later source-bound guide, start-impl, and independently
fresh impl-verify.

---

## New patterns this guide introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Receipt-bound round follow-up seed and final set | IMPL-1 | lineage/, start-impl/SKILL.md, impl-verify/SKILL.md | IMPL-2, IMPL-5 |
| Source-partitioned round-follow-up coverage index | IMPL-2 | impl-guide/SKILL.md and lineage/ | follow-up implementation runs |
| Explicit operational route matrix | IMPL-3, IMPL-4, IMPL-5 | code-review, open-threads, merge, and shared lineage documentation | operators and contract tests |

---

## Workstream A — Bind a follow-up set to one real round

**Attempt:** attempt_round_followup_a_receipts
**Hypothesis ID:** hyp_0a1eee4c1ca69fb1 — sha256:0a1eee4c1ca69fb1979a2dc5a361a57b5001cfe7e458eb0fdd0d1799a0c9c4ac
**Approach digest:** sha256:319e09a90b52635090f536394b5bb538236145a7d1976b89bc92e04e9b0c4dcd

**Hypothesis:** An opt-in seed and final round-follow-up set anchored to exact guide, attempt, implementation, verification, and findings-ingress receipts can collect only new round findings without guessing historical provenance.

**Approach:** Add a read-only round-follow-up projection alongside the active-planning core, plus explicit immutable report linkage fields that validate the round before a set is written.

**Files this workstream owns exclusively:** lineage/round_followup.py (or the
smallest equivalent module), lineage/active_planning.py only for extracted shared
validators, lineage/cli.py, lineage/__init__.py, start-impl/SKILL.md,
impl-verify/SKILL.md, tests/test_lineage_v4_round_followup.py, and focused
findings/attempt fixtures.

### IMPL-1: Produce and validate the bounded set of round findings

**Source:** docs/impl-guides/round-followup-art_round_followup_proposal_20260730.md#item PROP-f716280825c1
**Case ID:** case_29824712e169896224ad5995
**Source artifact:** art_round_followup_proposal_20260730 at sha256:8680f5f5b7886e08bb0ba13a908131c86b12cf44692d0d894fa7c716365907d2
**Severity/Priority:** capability — no severity
**Workstream:** A — Bind a follow-up set to one real round
**Model:** opus

#### Context

Start-impl and impl-verify each register their own findings and may open cases.
The graph deliberately stores no generic “latest implementation report for this
attempt” pointer, so a continuation cannot safely find that report by filename,
report date, or a loosely related based_on list. The missing product is not
another lifecycle writer; it is an immutable, receipt-bound selection rule for
one completed round.

#### What to do

1. Add a dedicated, read-only round-follow-up-set CLI/projection surface with
   schema lineage-round-follow-up-set/v1. Extract only the common row, target,
   disposition, and source-tuple validation from active_planning.py; leave the
   existing active-planning schema, producer allow-list, and all-active census
   semantics unchanged.
2. Add an explicit --follow-findings opt-in to start-impl. After the
   implementation report has been finalized, registered, and admitted through
   its own ingest-findings, emit a detached seed with exact guide receipt,
   selected attempt IDs, implementation report receipt, ingress event ID and
   digest, graph heads, and current ref set. Default invocation produces no seed
   and retains current output.
3. Make new implementation reports state their exact guide receipt and attempt
   IDs in the immutable Lineage section. Make new verification reports state the
   exact implementation report receipt(s) used and their attempt linkage. The
   set validator must parse and cross-check these values against graph facts
   rather than trusting a filename or free prose.
4. Add --follow-findings seed to impl-verify. Preserve its normal, independent
   verification sequence. After registration and admission of its own findings,
   validate the seed, verification receipt, original guide, selected attempts,
   receipt ancestry, current graph head/ref set, and every admitted mapping
   before writing the final set.
5. Select the union of cases returned by the seed's and final report's exact
   findings_observed receipts, not project-cases, a title search, or all
   observations in either document. Include only active canonical cases, retain
   every matching round observation, sort deterministically, and choose the
   earliest valid round observation as the sole routing source per canonical case.
   A valid zero-row set is an explicit “nothing to follow up” result.
6. For old or ambiguous artifacts, emit a precise unavailable / fresh-verify
   handoff. Do not append report links to old artifacts, infer links from
   based_on, or make compatibility mode silently widen selection.

#### Scope

- Files: the lineage projection/CLI seam and the two producing skills listed above
- New files: one focused round-follow-up module and one focused test module if
  extracting from active_planning.py would otherwise create unrelated churn
- Dependencies: stdlib only; no event-schema or case-lifecycle relaxation
- Must not change: active-planning-set/v1, ordinary start-impl / impl-verify
  behavior, closure authority, or sealed historical reports

#### Definition of Done

- [ ] The opt-in start path emits a seed only after implementation findings are
      registered and admitted; the opt-in verify path emits a final set only
      after its own findings ingress
- [ ] Every final-set artifact/run/digest/ref/head/attempt/ingress reference is
      re-resolved exactly; a report from another guide or an inferred link is refused
- [ ] The final set contains every qualifying active case exactly once and
      preserves all round observations for a case corroborated in both reports
- [ ] No graph event, case state, attempt, integration, or verification outcome
      changes while a seed or final set is produced
- [ ] A new finding remains open after the original verify; only a later,
      independent verify can record verified_resolved or verified_delivered
- [ ] Legacy ambiguity yields a named handoff, never a retrofit or guessed match
- [ ] **(orchestrator-confirms)** PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-round-followup-pycache python3 references/lineage-v4.py lint --root . returns complete

#### Edge cases

- The same canonical case is admitted from both round reports: preserve both
  observations but route it once from the deterministic source tuple
- A case closes between seed creation and final-set revalidation: the set is
  stale/blocked rather than quietly omitting it
- A verify has no new rows: create a complete zero-row final set, not a missing
  artifact that looks like an interrupted run
- Parallel graph heads, a reverted carry-forward path, changed report bytes,
  missing findings ingress, or a moved current ref set: fail closed

#### Test scenarios

- **Unit:** implementation and verification ingress receipts with two new
  findings yield a stable, read-only set; a shared canonical case yields one
  row and both observation receipts
- **Negative:** wrong digest/run/ref/head, forged ingress receipt, foreign guide,
  unlinked implementation report, duplicate row, stale current tree, and
  parallel heads all return no usable set and append nothing
- **Integration:** guide → opt-in start finding → opt-in verify finding → final
  set proves that original guide cases may close while newly opened cases remain open

#### Dependencies

- Blocked by: none
- Blocks: IMPL-2, IMPL-5

---

## Workstream B — Convert the set into lawful next actions

**Attempt:** attempt_round_followup_b_plan_set
**Hypothesis ID:** hyp_1c96c0a6b5529094 — sha256:1c96c0a6b55290947cacbf05e176e4822d5ac878980fdc8ae365fbddaf4f5312
**Approach digest:** sha256:dafda56931ff78bed8640dccb9d1a5fdec937db00326cbe2481d83ac27f681b3

**Hypothesis:** Reusing the active-backlog disposition validator to turn one validated round-follow-up set into source-tuple partitions and handoffs gives one operational entry point without weakening guide provenance or verification authority.

**Approach:** Add an impl-guide follow-findings mode and resumable coverage index that preflights every source partition before registering any guide and emits exact next commands for non-guide rows.

**Files this workstream owns exclusively:** impl-guide/SKILL.md, the smallest
planner helper needed beside lineage/round_followup.py, and the new consumer-mode
sections of tests/test_lineage_v4_round_followup.py and
tests/test_lineage_v4_planner_contract.py.

### IMPL-2: Plan fresh round findings without a mixed-source guide

**Source:** docs/impl-guides/round-followup-art_round_followup_proposal_20260730.md#item PROP-1c74e1abea1a
**Case ID:** case_de3df24e05b74b1a85f51bd1
**Source artifact:** art_round_followup_proposal_20260730 at sha256:8680f5f5b7886e08bb0ba13a908131c86b12cf44692d0d894fa7c716365907d2
**Severity/Priority:** capability — no severity
**Workstream:** B — Convert the set into lawful next actions
**Model:** opus

#### Context

Normal impl-guide correctly accepts one source artifact and one source ref set.
A round can contain findings from an implementation report and a verification
report, so a convenient one-command entry point must aggregate only the operator
experience — never the guide source. Merge-reviews is not an escape hatch because
it is review-only presentation and does not cover these artifact types.

#### What to do

1. Add an exclusive /impl-guide --follow-findings
   docs/impl-guides/round-followup-set-{verification_artifact_id}.json mode.
   It must re-run the round-set validator before writing anything and refuse a
   stale, partial, forged, or mismatched sidecar.
2. Write a non-authoritative, atomically resumable index
   docs/impl-guides/round-followup-coverage-{coverage_id}.json with schema
   lineage-round-followup-coverage-index/v1, statuses ready, partial, complete,
   and blocked, the exact input set digest/frontier, all rows, partition
   preflights, and generated guide/handoff receipts.
3. Require one of the existing five dispositions for every row. Partition
   new_local_guide rows by the complete source tuple artifact ID, content digest,
   run ID, and ref set. Run every ordinary impl-guide resolver preflight before
   registering the first guide. A failed partition blocks the index and leaves no
   partially registered plan set.
4. Keep existing_guide rows as a guide receipt, not duplicate cards. Emit exact
   impl-verify inputs for verification_handoff, a target-scoped review brief for
   scoped_target_review, and owner/evidence/return-trigger handoffs for owner_carry.
5. Print one concrete next command for every result and an explicit coverage
   count. “Complete” means every selected row has a legal guide receipt or
   executable handoff, not that any case is solved.
6. Preserve ordinary source/report/proposal/merged-review planning and
   --active-backlog behavior byte-for-byte except for shared validator extraction.
   Never use the sidecar itself as an artifact source.

#### Scope

- Files: impl-guide/SKILL.md, small planner support, focused tests
- Dependencies: IMPL-1
- Must preserve: one-source resolver rules, explicit merged-review projection,
  immutable guide artifacts, and no guide-created cases

#### Definition of Done

- [ ] One final round set enters the planner once and yields complete,
      source-bound guide partitions and/or concrete handoffs
- [ ] Two round sources with different refs yield two resolver preflights and
      two guides where lawful; a proposed mixed guide still fails
      MISSING_REF:source_observation
- [ ] Existing-guide and implemented/unverified cases become receipts/handoffs,
      not duplicate cards or blind retries
- [ ] A zero-row final set produces a complete, explicit no-work result
- [ ] Any invalid row, missing disposition, stale frontier, unmeasured target,
      or failing partition leaves no new guide registered
- [ ] The coverage index never becomes a source artifact, attempt, evidence
      artifact, or closure record

#### Test scenarios

- **Contract:** two local source tuples, one existing guide, one implemented
  attempt, one foreign target, and one external target produce total coverage
  with the correct guide/handoff split
- **Negative:** use the sidecar as source, omit a qualifying case, duplicate a
  case, supply an illegal disposition, or change the head after validation
- **End-to-end:** execute a generated partition through a new start-impl and
  fresh impl-verify; only that later verify changes the new case outcome

#### Dependencies

- Blocked by: IMPL-1
- Blocks: IMPL-5

---

## Workstream C — Make total backlog coverage explicit after review

**Attempt:** attempt_round_followup_c_active_backlog
**Hypothesis ID:** hyp_9a812ddb502e05ee — sha256:9a812ddb502e05eeadbf7a61ba9e5aaadc9313d691a29081cf1d6ae6409a184c
**Approach digest:** sha256:75f72c2b8a8dd4b86c6e1504eb36f0bf2f86c3e01b24b3f9842dd8d66696ffb1

**Hypothesis:** Making review-active-backlog output and its relationship to implementation and verification cases explicit prevents an operator from mistaking the source-only review guide for total backlog coverage.

**Approach:** Keep the review-only total census unchanged in scope, verify that it includes every active case regardless of origin, and expose distinct opt-in output and workflow commands in both code-review entry points.

**Files this workstream owns exclusively:** extended-code-review/SKILL.md,
redo-code-review/SKILL.md, and active-backlog-specific assertions in
tests/test_review_open_graph_contract.py and tests/test_lineage_v4_active_planning.py.

### IMPL-3: Show when a review does and does not route open graph work

**Source:** docs/impl-guides/round-followup-art_round_followup_proposal_20260730.md#item PROP-40a69c0d6d22
**Case ID:** case_350f8f5cbff40d9fa741eeb4
**Source artifact:** art_round_followup_proposal_20260730 at sha256:8680f5f5b7886e08bb0ba13a908131c86b12cf44692d0d894fa7c716365907d2
**Severity/Priority:** capability — no severity
**Workstream:** C — Make total backlog coverage explicit after review
**Model:** sonnet

#### Context

Both code-review entry points can make an active-planning companion, and that
companion re-derives every non-inactive case from the graph. A normal review
only displays Open on the graph and plans its own source findings. The missing
contract is visibility, not permission: an operator must be told which mode
includes implementation/verification-originated cases and why it emits a plan
set rather than one guide.

#### What to do

1. In both code-review skills, state beside Open on the graph that it is
   read-only and that ordinary review remains source-only.
2. Define --active-backlog as the explicit all-active-case path after a
   completed review ingress and postflight lint. Its census must include active
   cases from reviews, proposals, implementation reports, and verification
   reports; origin changes a row's source tuple, not whether it is counted.
3. Surface the exact next command /impl-guide --active-backlog companion and
   state that its output is a coverage index with several guides/handoffs when
   provenance differs.
4. Keep redo review's optional carry of explicitly selected verification findings
   distinct from total routing: it supplements the new review's observations but
   does not substitute for an active backlog census.
5. Add tests that create active cases from implementation and verification
   reports and prove that both code-review producers include them only in
   opted-in active-backlog mode.

#### Scope

- Files: the two code-review skills and their contract tests
- Dependencies: none in code, but terminology must match IMPL-1 and IMPL-2
- Must not change: review ingress, case state, target measurement rules, or
  ordinary report behavior

#### Definition of Done

- [ ] Ordinary code review visibly distinguishes graph display from planning
- [ ] Opted-in full and delta reviews produce a total active census that includes
      implementation/verification-originated cases
- [ ] The output tells the operator that the next planner invocation may create
      several guides/handoffs and never promises a mega-guide
- [ ] Active-backlog remains review-only, all-active, and read-only; it does not
      become a shortcut for a just-finished round
- [ ] Focused tests preserve all existing five-disposition and source-tuple guarantees

#### Test scenarios

- **Integration:** a graph with one review case, one implementation-report case,
  and one verification-report case yields all three only with --active-backlog
- **Negative:** an ordinary review and a stale companion do not claim total
  routing or permit planning

#### Dependencies

- Blocked by: none
- Blocks: IMPL-5

---

## Workstream D — Make open-threads a reconciliation tool, not a hidden planner

**Attempt:** attempt_round_followup_d_open_threads
**Hypothesis ID:** hyp_4bcb8bff7c972bb6 — sha256:4bcb8bff7c972bb6bed80df1c3649956f7879865fcb9343bc3030519b1b66891
**Approach digest:** sha256:0e15a7dc329349e4e5b8f9b3730c0e32ac74069a34becf2e54f79c889dc22144

**Hypothesis:** Giving open-threads a bounded reconciliation output with explicit handoffs prevents it from being mistaken for a planner or closure path while preserving recovery of stranded findings.

**Approach:** Make open-threads report its admission, measurement, and no-closure boundary consistently, then route each outcome to scoped review, active backlog, or the new round follow-up flow when its prerequisites exist.

**Files this workstream owns exclusively:** open-threads/SKILL.md and its focused
contract/report tests.

### IMPL-4: State the lawful next route after an open-threads sweep

**Source:** docs/impl-guides/round-followup-art_round_followup_proposal_20260730.md#item PROP-2d175b0fbfb4
**Case ID:** case_139969ebb07d016bc63aa644
**Source artifact:** art_round_followup_proposal_20260730 at sha256:8680f5f5b7886e08bb0ba13a908131c86b12cf44692d0d894fa7c716365907d2
**Severity/Priority:** capability — no severity
**Workstream:** D — Make open-threads a reconciliation tool, not a hidden planner
**Model:** sonnet

#### Context

Open-threads is the operational sweep for orphaned findings, cases with no
attempt, unverified attempts, and unreadable findings tables across explicitly
named repositories. It can mechanically admit a row already present in a
registered artifact and measure what can be measured. It cannot turn historic
prose into current repair work or replace the source-bound planner.

#### What to do

1. Add a short, explicit “what this command is for / is not for” contract at
   the input, procedure, report, and final handoff points: reconcile, admit,
   measure, and hand off; never plan, merge, start, or close.
2. Make the sweep report a named next lawful route for each group:
   - a fresh bounded implementation/verification round with a valid seed →
     round follow-up;
   - all active work needing a project-wide current measurement → a fresh
     full/delta review with --active-backlog;
   - stale, foreign, unavailable, or unreadable source → a scoped target review
     or explicit owner/evidence handoff.
3. Preserve the mechanical admission boundary: only read rows from immutable,
   registered artifact bytes using the existing parser/producer contract. A
   report paragraph, unreadable table, or missing source stays visible as a
   handoff rather than a new case invented by the sweep.
4. Ensure output does not present the sweep's list as a guide, coverage index,
   merged review, or completion state. It must name any case that remains
   unmeasurable and why.

#### Scope

- Files: open-threads/SKILL.md and its focused report/contract tests
- Dependencies: terminology from IMPL-1 through IMPL-3
- Must not change: no manual lifecycle writes beyond existing mechanical
  ingest-findings, no guide generation, no closure authority

#### Definition of Done

- [ ] An operator can tell from the command output why open-threads exists and
      which of the three next routes applies
- [ ] The sweep never promises that admitted, measured, or listed means planned,
      implemented, verified, or closed
- [ ] Unreadable/unavailable material stays visible with its reason and next
      measurement requirement
- [ ] Tests prove that the sweep performs no planning/attempt/closure write and
      does not treat prose as an admissible finding

#### Test scenarios

- **Integration:** one unadmitted registered row, one no-attempt case, one
  unverified attempt, and one unreadable table yield explicit reconciliation
  routes without a new guide or lifecycle transition
- **Negative:** a prose-only historical report and a foreign target cannot be
  converted into a local plan or closure

#### Dependencies

- Blocked by: IMPL-1, IMPL-2, IMPL-3 terminology
- Blocks: IMPL-5

---

## Workstream E — Keep the four routes unambiguous and regression-proof

**Attempt:** attempt_round_followup_e_decision_contract
**Hypothesis ID:** hyp_b50a2cc9868d24e2 — sha256:b50a2cc9868d24e2ca2d1ff731f6cedf792975c1effd634e7f8e38f6c5c312d8
**Approach digest:** sha256:00e3a466908ef27afebf9a4c3e56398dbad32a5cb5e7531c6ea30662488d2eb4

**Hypothesis:** A single tested decision contract for round follow-up, active backlog, open threads, and presentation-only merge will stop accidental synthetic source aggregation and make the intended route discoverable.

**Approach:** Document the four command roles in the shared contract and skills, retain review-merge restrictions, and add end-to-end and negative tests for source, closure, and selection boundaries.

**Files this workstream owns exclusively:** references/lineage-v4.md,
merge-reviews/SKILL.md, CLAUDE.md, AGENTS.md, and cross-flow test files not owned
by earlier workstreams: tests/test_lineage_v4_cli_flags.py,
tests/test_lineage_v4_e2e.py, tests/test_lineage_v4_findings_ingress.py,
tests/test_lineage_v4_attempt_verify_reconcile.py,
tests/test_lineage_v4_routing_contract.py, and
tests/test_lineage_v4_validation.py.

### IMPL-5: Make source, planner, and closure boundaries executable

**Source:** docs/impl-guides/round-followup-art_round_followup_proposal_20260730.md#item PROP-3d7ceb3a06ed
**Case ID:** case_8817cce15efa0e6f30a33a41
**Source artifact:** art_round_followup_proposal_20260730 at sha256:8680f5f5b7886e08bb0ba13a908131c86b12cf44692d0d894fa7c716365907d2
**Severity/Priority:** capability — no severity
**Workstream:** E — Keep the four routes unambiguous and regression-proof
**Model:** opus

#### Context

The technical boundaries already have different authority: a review merge is
presentation-only; an active-planning set is full-review-total; a round set is
one verification-bound slice; open threads is reconciliation; only impl-verify
records case closure. These distinctions must appear where an operator chooses a
command and where a future maintainer can make a wrong extension.

#### What to do

1. Add the round-follow-up schema, receipt selection rule, shared disposition
   boundary, and no-closure statement to references/lineage-v4.md; update the
   CLI surface and routing/preflight tables without restating stale copies of
   closed code enumerations.
2. Add one concise decision matrix to the repository operational documentation
   and relevant skills. It must answer: new findings from this round, all active
   work after review, historic/orphaned reconciliation, and presentation of
   selected reviews.
3. Keep merge-reviews explicitly limited to selected review receipts at one
   compatible ref set and prove that it neither accepts implementation/
   verification reports nor makes a synthetic common guide source.
4. Add focused end-to-end coverage for seed → final set → source partitions →
   later independent verify. Add negative coverage for wrong source receipt,
   illegal mixed guide, stale sidecar, blind retry, and automatic closure.
5. Keep all document/test text repository-facing English. Do not alter sealed
   proposal, implementation, or verification reports to retrofit the new contract.

#### Scope

- Files: shared contract/documentation and cross-flow tests listed above
- Dependencies: IMPL-1 through IMPL-4
- Must preserve: the existing explicit merged-review projection,
  CASE_OPENING_ARTIFACT_TYPES, GUIDE_SOURCE_ARTIFACT_TYPES, and
  impl-verify-record as the sole closure writer

#### Definition of Done

- [ ] Every command choice has one documented role and a test that rejects the
      nearest authority-confusing substitution
- [ ] Merge-reviews remains unable to combine implementation/verification reports
      or mutate cases, attempts, integrations, or verification state
- [ ] The e2e flow proves newly admitted round cases are routed quickly yet stay
      open until a later, independent verification
- [ ] Capability closure is asserted as verified_delivered; defect closure is
      asserted as verified_resolved
- [ ] PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-round-followup-pycache python3 -m unittest discover -s tests -t . passes
- [ ] **(orchestrator-confirms)** the references symlink check runs only in the
      main checkout and confirms every skill's references target is ../references
- [ ] **(orchestrator-confirms)** PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-round-followup-pycache python3 references/lineage-v4.py lint --root . returns complete

#### Test scenarios

- **E2E:** proposal/source guide → opt-in implementation finding → opt-in
  verification finding → one follow-up set → multiple lawful source partitions
  → later fresh verification with correct capability/defect outcomes
- **Negative:** merge-reviews given a verification report, a guide given two
  sources, a round set with a foreign observation, and a same-verify closure of
  a newly opened case are each refused
- **Regression:** active backlog stays all-active/review-only and open-threads
  stays admission/measurement-only after the new path exists

#### Dependencies

- Blocked by: IMPL-1, IMPL-2, IMPL-3, IMPL-4
- Blocks: nothing

---

## Execution plan

### Round 1 (sequential foundation)

- **Agent 1 — Workstream A: Bind a follow-up set to one real round** — IMPL-1 — files: lineage projection/CLI plus start-impl and impl-verify contracts — complexity: XL — model: opus

### Round 2 (parallel after Round 1)

- **Agent 2 — Workstream B: Convert the set into lawful next actions** — IMPL-2 — files: impl-guide and planner support — complexity: L — model: opus
- **Agent 3 — Workstream C: Make total backlog coverage explicit after review** — IMPL-3 — files: code-review skills and focused active-backlog tests — complexity: M — model: sonnet
- **Agent 4 — Workstream D: Make open-threads a reconciliation tool** — IMPL-4 — files: open-threads and focused tests — complexity: M — model: sonnet

### Round 3 (sequential integration)

- **Agent 5 — Workstream E: Keep the four routes unambiguous and regression-proof** — IMPL-5 — requires: Workstreams A–D — complexity: L — model: opus

| Round | Agents | Cards | Complexity | Model | Dependencies |
|---|---:|---|---|---|---|
| 1 | 1 sequential | IMPL-1 | XL | opus | none |
| 2 | 3 parallel | IMPL-2, IMPL-3, IMPL-4 | L / M / M | opus, sonnet, sonnet | IMPL-1 |
| 3 | 1 sequential | IMPL-5, integration | L | opus | Rounds 1–2 |

## Quality gates

Run all Python quality gates with redirected bytecode cache, including focused
tests during each workstream and the full suite at integration:

~~~
PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-round-followup-pycache python3 -m unittest tests.test_lineage_v4_round_followup
PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-round-followup-pycache python3 -m unittest tests.test_lineage_v4_active_planning tests.test_lineage_v4_findings_ingress tests.test_lineage_v4_planner_contract tests.test_lineage_v4_cli_flags
PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-round-followup-pycache python3 -m unittest discover -s tests -t .
PYTHONPYCACHEPREFIX=/private/tmp/claude-skills-round-followup-pycache python3 references/lineage-v4.py lint --root .
~~~

Run the references-symlink assertion only in the main checkout, never in an
implementation worktree. Re-run the final graph lint after all registered
artifacts are finalized; report every remaining open case as an explicit
follow-up, never as an implicit failure of an otherwise verified original guide.
