# Implementation guide — Review Cycle direct change brief

**Toolkit version:** 7.1.1
**Generated:** 2026-08-07 13:57:45 +0200
**Source:** `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md`; `docs/audits/latest-changes-review-20260807-1305.md`; prior uncommitted source draft `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md`
**Previous attempt:** `docs/impl-guides/review-cycle-capability-20260807-1237.md` is an uncommitted, non-runnable draft and is not an execution handoff.
**Severity filter:** `medium` — includes all three operator findings and all eight LCR findings.
**Baseline:** reachable commit `40447cb824c5c50ecef20a55093ea2fa9b4504e1`; preserve and reconcile the uncommitted `review-cycle/SKILL.md` candidate instead of discarding it.

## Objective

Make Review Cycle accept an operator-authored list of application changes as a first-class entry,
materialize that list losslessly before planning, and carry it through the ordinary bounded delivery
chain. The route must not require a prior review or a separate reference contract, and it must not
adopt unrelated open findings.

## Triage and recurrence

All findings at or above the `medium` floor become cards. No rejection is proposed.

The broader subject — non-review intent entering Review Cycle — has consumed two prior cycles:

1. The 2026-08-07 12:35 capability-entry attempt created `OP-01`…`OP-03` and a candidate route, but
   the route still required a reference contract and the emitted handoff remained incomplete.
2. The 2026-08-07 13:05 independent review emitted `LCR-01`…`LCR-08`: the candidate broke template
   and routing contracts, exceeded the skill payload target, and produced a one-pass handoff.

Two prior cycles emitted fresh findings about the subject, so the recurrence gate applies. The
operator passed it explicitly in the current request by directing that the skill be fixed and that
this input and guide be created. The accumulated cost is recorded here; it is not evidence that a
third implementation attempt will converge.

## Baseline evidence

- Forward test: a direct Polish change request selects `capability` and stops on a missing
  `reference contract`.
- `python3 -m unittest tests.test_report_content_contract.IterationLedgerContractTests tests.test_report_content_contract.SubjectRecurrenceContractTests tests.test_skill_behaviour.RoutingTests.test_known_limit_briefs_stay_accurately_measured tests.test_skill_behaviour.RoutingTests.test_no_skill_outside_the_expected_set_claims_any_brief` — 9 tests, 4 failures.
- `python3 tools/skill_payload_budget.py` — `review-cycle/SKILL.md` is 30,220 B, 220 B over the target.
- `python3 references/finding_guard.py open --root .` — 209 / 479 findings open at planning time.
- The unrelated `tests.test_version_consistency` failure (`CLAUDE.md` says 7.1.0 while
  `version.txt` says 7.1.1) exists at `HEAD` and is outside this guide.

### IMPL-01: Add a first-class direct-change entry

**Source:** `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-01`
**Source:** `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-02`
**Source:** `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-01`
**Source:** `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-02`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-07`
**Severity/Priority:** medium
**Workstream:** A — entry and delivery contract
**Reasoning tier:** high

#### Context

The candidate recognizes only reference-backed capability deltas. That is narrower than the
operator contract: an explicit list of changes and additions is itself sufficient intent. The new
entry must also preserve the lifecycle identity and legacy-scope protections the candidate was
trying to add.

#### What to do

1. Generalize the candidate entry into a direct-change route selected when the operator supplies a
   target, requested changes, and a request to implement and verify them with Review Cycle.
2. Make references optional context. Do not ask for a pipeline name, prior review, or reference
   contract when the target and checkable outcomes are already derivable from the request.
3. Before emitting the cycle plan, inspect the target only as needed to make each requested outcome
   checkable, then write one stable `OP-nn` per independently verifiable outcome in a normal
   operator-findings report with `## Expected effects` and the five-field Handoff. Do not merge
   separate requested changes into one row.
4. Keep pre-existing open refs visible as integrity evidence but outside planning scope. The new
   report's exact refs become the source of the first `/impl-guide`; no nearby review is selected.
5. Preserve the boundary that Review Cycle emits artifacts but invokes no other skill. Register it
   honestly as a findings emitter in the delivery-family evidence fixture, replacing the now-false
   “mints no finding ID” gap.
6. Keep mandatory `SKILL.md` content at or below 30,000 B without a new exemption. Move route-specific
   explanation to one conditionally loaded reference if needed; retain dispatch, source identity,
   Handoff shape, and safety boundaries in `SKILL.md` itself.

#### Scope

- Files: `review-cycle/SKILL.md`, `references/review-cycle-change-entry.md` if the conditional split is needed
- New files: `references/review-cycle-change-entry.md` only if it reduces the mandatory payload without hiding binding dispatch rules
- Dependencies: none

#### Definition of Done

- [ ] A direct “change X, add Y, use Review Cycle to implement and verify” request reaches the new entry without a review or reference contract.
- [ ] Each requested outcome receives a distinct `OP-nn`, executable expected effect, and complete Handoff before planning starts.
- [ ] The first guide is rooted only in the new report's exact refs; legacy refs require the scope gate.
- [ ] Reference-backed capability upgrades remain supported as the same route with additional evidence, not a second competing executor.
- [ ] `review-cycle/SKILL.md` remains at or below the 30,000 B target with no exemption.
- [ ] Existing tests and the new contract tests pass.

#### Edge cases

- If the target is missing or an outcome cannot be made checkable, ask only the blocking question; never substitute the latest review.
- If the operator explicitly names an existing report to continue, retain `delivery` instead of reclassifying it as a new change brief.
- A supplied screenshot, specification, or design system is evidence for the requested change, not a mandatory field for all change briefs.

#### Test scenarios

- **Contract:** English and Polish direct briefs with no reference create a source report and plan.
- **Regression:** reference-backed capability and explicit existing-report delivery still choose their original scopes.
- **Lifecycle:** two requested outcomes produce two source identities; unrelated open refs produce no cards.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-02

### IMPL-02: Make the handoff fully iterative and scope-verifiable

**Source:** `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#OP-03`
**Source:** `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#OP-03`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-01`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-02`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-03`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-04`
**Severity/Priority:** critical
**Workstream:** A — entry and delivery contract
**Reasoning tier:** high

#### Context

The previous Goal handoff describes only the first pass and exposes counts rather than identities.
It therefore cannot re-plan target work or enforce the scope gate from the transcript. Its nested
fence also removes the ledger from the parsed plan template, and its recorded commit is unreachable.

#### What to do

1. Emit the standard `/impl-guide` → `/start-impl` → fresh `/impl-verify` → fresh
   `/outcome-review` chain with exact paths as soon as each artifact exists.
2. When target refs or acceptance checks remain open, run normal `/impl-guide` on the latest
   `*-verify-report-*.md`, record its output as the current guide, and continue the next iteration.
3. Surface exact `O(n)`, `left(n)`, `entered(n)`, and target-subset identities every iteration so a
   transcript-only evaluator can distinguish progress, replacement, and scope expansion.
4. Keep every unrelated entering ref visible and stop on the scope gate before it becomes a card.
5. Resolve the source-report path, first-guide path, reachable commit, and cost at explicit
   checkpoints; only values that do not exist yet may be deferred, and each is printed before the
   next step runs.
6. Repair the cycle-plan fence nesting without weakening the existing template extractors. Keep the
   outer Markdown template intact and use a different inner fence shape for the condition example.
7. Preserve the existing success floor, stall, round bound, subject recurrence, and operator gates;
   do not add a second state store or closure rule.

#### Scope

- Files: `review-cycle/SKILL.md`, `references/review-cycle-change-entry.md` if created by IMPL-01
- New files: none beyond IMPL-01's optional reference
- Dependencies: IMPL-01

#### Definition of Done

- [ ] The plan template is parsed as one block and still contains its iteration ledger and recurrence row.
- [ ] The handoff names the conditional re-plan from the latest verification report and updates the current guide.
- [ ] Every iteration prints exact `left(n)` and `entered(n)` refs plus the target subset.
- [ ] Every emitted baseline commit is reachable with `git cat-file -t`.
- [ ] Success, stall, bound, and every operator gate end in an explicit report.
- [ ] Goal conditions are measured against the bound owned by `references/goal-loop.md`, with no second literal source of truth.

#### Edge cases

- A first `/impl-verify` that leaves only convergent partial cards uses the documented re-measurement branch rather than minting a needless guide.
- A non-target `IV-nn` remains visible but pauses on the scope gate.
- A runtime without Goal receives the same complete sequence as a manual, one-step-at-a-time handoff.

#### Test scenarios

- **Template:** Markdown parsing finds exactly one plan block containing the ledger and recurrence row.
- **Loop:** an open target after verification selects the newest verification report for the next guide.
- **Scope:** equal global counts with different `entered(n)` refs still trigger the correct gate.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: nothing

### IMPL-03: Guard routing, emitter evidence, and artifact quality

**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-05`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-06`
**Source:** `docs/audits/latest-changes-review-20260807-1305.md#LCR-08`
**Severity/Priority:** medium
**Workstream:** B — executable contracts
**Reasoning tier:** high

#### Context

The current candidate has no direct-brief contract, makes the routing corpus regress, and leaves the
delivery-family fixture claiming that Review Cycle emits no lifecycle findings. The prior source
draft also demonstrates that manual-only effects and Polish repository prose can pass the lifecycle
shape check while still being unsuitable inputs.

#### What to do

1. Add `tests/test_review_cycle_change_brief_contract.py` with contract tests for direct entry,
   one-row-per-outcome materialization, optional references, legacy isolation, exact set deltas,
   next-iteration re-planning, valid commit capture, and the no-auto-invoke boundary.
2. Add realistic English and Polish routing briefs matching the operator's “change/add, then use
   Review Cycle to implement and verify” wording. Re-measure every known-limit ratio and every
   competitor claim; add a named allowance only for genuine topical overlap and never lower the
   global threshold.
3. Move `review-cycle` from the delivery family's gap into `evidence_skills`, and let the existing
   evidence tests require stable IDs, expected effects, and a complete Handoff from its own
   documented output.
4. Assert that repository-facing source reports and plans are English while the paste-ready Goal
   condition remains the sole Polish operator-output exception.
5. Prove that the new tests can fail with a revert or focused mutation. Record the exact reddened
   set during integration; do not accept a green control as proof of the positive route.

#### Scope

- Files: `tests/test_review_cycle_change_brief_contract.py`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/fixtures/skill-behaviour/families.json`
- New files: `tests/test_review_cycle_change_brief_contract.py`
- Dependencies: none; implement from this guide's contract in parallel with Workstream A

#### Definition of Done

- [ ] The three expected-effect commands from the new operator report pass.
- [ ] Existing iteration-ledger, recurrence, Goal-loop, routing, evidence, and context-cost contracts pass unchanged.
- [ ] A direct Polish brief routes to `review-cycle`; the full-code-review brief does not.
- [ ] `families.json` accurately classifies `review-cycle` as an evidence emitter.
- [ ] Generated source-report engineering prose is English and each expected effect is executable.
- [ ] Revert or mutation probes redden the intended direct-entry, re-plan, and scope-isolation tests.

#### Edge cases

- Routing measurements may move because document frequency changes even when a competitor's score does not; record the live cause rather than editing unrelated descriptions blindly.
- A contract must derive one row per requested outcome and must not pin a literal number of outcomes.

#### Test scenarios

- **Unit:** direct-entry parser/contract assertions for English and Polish briefs.
- **Integration:** the full targeted contract set plus `finding_guard`, payload, routing, and context-budget gates.

#### Dependencies

- Blocked by: none
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---|---|---|---|
| Direct-change source ingress | IMPL-01 | `review-cycle/SKILL.md` and optional conditional reference | IMPL-01, IMPL-02, IMPL-03 |

The ingress reuses the existing operator-findings lifecycle shape. It does not create a new card
type, executor, closure path, registry, or state store.

## Execution plan

Runtime and workspace mode: resolve at execution time per `references/runtime-execution.md`.
This repository's symlink behavior makes the shared working directory the expected mode; confirm it
at execution rather than assuming it. Both workstreams are `high`, own disjoint files, and can run
in parallel. Integrate only after both finish so contract-first changes and skill changes reach the
full gate together.

### Round 1 — `high` (parallel)

- **Agent 1 — Workstream A: entry and delivery contract** — IMPL-01, IMPL-02 — files: `review-cycle/SKILL.md`, optional `references/review-cycle-change-entry.md` — complexity: L — reasoning: high
- **Agent 2 — Workstream B: executable contracts** — IMPL-03 — files: `tests/test_review_cycle_change_brief_contract.py`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/fixtures/skill-behaviour/families.json` — complexity: M — reasoning: high

### Round 2 — Integration (sequential)

Reconcile the two workstreams, run the targeted tests first, then all repository quality gates.
Execute the contract mutations in a scratch clone or otherwise isolated checkout, restore it
byte-for-byte, and record the reddened set. Preserve unrelated worktree changes. Do not fold the
pre-existing version-consistency failure into this scope.

| Round | Agents | Cards | Complexity | Reasoning | Dependencies |
|---|---|---|---|---|---|
| 1 | 2 parallel | IMPL-01…IMPL-03 | L | high | IMPL-02 follows IMPL-01 inside Workstream A |
| 2 | 1 sequential | integration | M | high | Round 1 |

## Handoff

- Source: `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md; docs/audits/latest-changes-review-20260807-1305.md; previous attempt docs/impl-guides/review-cycle-capability-20260807-1237.md`
- Scope: `docs/audits/operator-findings-20260807-1357-review-cycle-direct-change-brief.md#{OP-01,OP-02,OP-03}`, `docs/audits/operator-findings-20260807-1235-review-cycle-capability-entry.md#{OP-01,OP-02,OP-03}`, `docs/audits/latest-changes-review-20260807-1305.md#{LCR-01,LCR-02,LCR-03,LCR-04,LCR-05,LCR-06,LCR-07,LCR-08}`
- State: `planned`
- Evidence: `uncommitted on 40447cb824c5c50ecef20a55093ea2fa9b4504e1; forward test reproduced the missing-reference stop; 9 targeted tests / 4 failures; finding_guard open 209/479`
- Next: `/start-impl docs/impl-guides/operator-findings-20260807-1357-review-cycle-direct-change-brief-impl-guide-20260807-1357.md`
