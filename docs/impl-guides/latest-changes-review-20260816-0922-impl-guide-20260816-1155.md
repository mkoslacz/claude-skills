# Implementation Guide — close the autonomous-cycle contract gaps

**Toolkit version:** 8.1.1
**Source:** `docs/audits/latest-changes-review-20260816-0922.md`
**Generated:** 2026-08-16 11:55 +0200
**Severity filter:** low
**Start profile:** default
**Baseline commit:** `c145b3ec9f17bfb739e5b2b90824d17d18b50935` — docs: record review cycle latest changes audit
**Goal doc:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1155-goal.md`

## Scope and triage

This guide closes exactly `LCR-01` through `LCR-11` from the named latest-changes review. It does
not adopt the repository-wide historical finding backlog, alter historical review artifacts, or
lower the review's `low` severity floor. All changes remain Markdown/Git-authoritative; no registry,
sidecar, or second workflow state store may be introduced.

## What will be done

- Make full re-audit admission bind to the machine's own global open set and exhaustively account for
  same-subject recurrences.
- Make the runtime profile deterministic and durable across a guide, Goal package, replans, and the
  full re-audit route.
- Close the model-name, routing-language, and context-measurement test gaps with executable evidence.

### IMPL-01: Make full re-audit lineage authoritative and atomic

**Source:** `docs/audits/latest-changes-review-20260816-0922.md#LCR-01`
**Source:** `docs/audits/latest-changes-review-20260816-0922.md#LCR-02`
**Source:** `docs/audits/latest-changes-review-20260816-0922.md#LCR-08`
**Source:** `docs/audits/latest-changes-review-20260816-0922.md#LCR-09`
**Severity/Priority:** critical
**Workstream:** A — executable full-cycle oracle
**Reasoning tier:** high

#### What to do

1. Validate every full re-audit snapshot against the stored preceding global open set before any
   branch, gate, counter, or pointer mutation. The supplied `left` and `entered` sets must be the
   exact stored-state deltas.
2. Derive an authoritative set of same-subject prior open refs from typed accounting, require
   exhaustive recurrence-link coverage, and require every replacement card to retain its linked fresh
   target source. An omitted, wrong, duplicate, non-open, mismatched, or legacy-only link must fail
   without consuming the snapshot.
3. Preserve the existing immutable next-version rule and prove that a skipped version is rejected,
   independently of a repeated report path. Preserve terminal recurrence/stall snapshots and their
   immutable blocked handovers.
4. Add adversarial and retry tests for every new guard: rejection leaves the machine unchanged and a
   corrected retry with the same legal observation succeeds.

#### Scope

- Files: `references/review-cycle-phase-contract.py`, `references/prototype-delivery-phase-machine.md`, `tests/test_review_cycle_phase_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] A forged predecessor snapshot cannot hide an outside ref or alter global pointers.
- [ ] A re-audit with an unlinked same-subject open predecessor cannot reach `implement` or `success`.
- [ ] A v8 → v10 closing report is rejected atomically; all required terminal and invalid-link paths have direct tests.
- [ ] `python3 -m unittest tests.test_review_cycle_phase_contract` passes without weakening prior coverage.

### IMPL-02: Preserve one deterministic runtime profile and Goal package

**Source:** `docs/audits/latest-changes-review-20260816-0922.md#LCR-03`
**Source:** `docs/audits/latest-changes-review-20260816-0922.md#LCR-04`
**Source:** `docs/audits/latest-changes-review-20260816-0922.md#LCR-05`
**Source:** `docs/audits/latest-changes-review-20260816-0922.md#LCR-06`
**Severity/Priority:** critical
**Workstream:** B — runtime and resume contract
**Reasoning tier:** high

#### What to do

1. Specify an ordered default → promoted → sole-retry calibration for every runtime that accepts a
   standard card. Keep the established default behavior explicit and make a promoted request
   deterministic rather than an unordered alternative.
2. Emit and validate one guide-level `Start profile: default|promoted`, including a promoted guide
   that contains no standard card. Propagate the same identity to the stable Goal package.
3. Carry the stable Goal-doc, first-guide, and parent-cycle identity through every IV, EFF, and full
   replan without minting a second Goal package; make a second-generation verification resume resolve
   that original package fail-closed when identities disagree.
4. Make every normative full re-audit `/impl-guide` invocation carry the resolved severity floor and
   profile suffix. Cover all executable invocation surfaces, not only one table row.

#### Scope

- Files: `AGENTS.md`, `CLAUDE.md`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`, `references/goal-loop.md`, `references/review-cycle-change-entry.md`, `references/runtime-execution.md`, `review-cycle/SKILL.md`, `start-impl/SKILL.md`, `tests/test_goal_loop_contract.py`, `tests/test_review_cycle_change_brief_contract.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] The runtime table and failure narrative define a single ordered calibration for each supported runtime.
- [ ] Every guide records a global start profile; zero-standard-card and replan/resume cases preserve it.
- [ ] A second-generation IV/EFF/full verification can resolve exactly one original Goal package.
- [ ] Every full re-audit replan preserves both floor and profile, and focused runtime/Goal/cycle tests pass.

### IMPL-03: Make model-name evidence use one token-safe matcher

**Source:** `docs/audits/latest-changes-review-20260816-0922.md#LCR-07`
**Severity/Priority:** medium
**Workstream:** C — execution-evidence vocabulary
**Reasoning tier:** standard

#### What to do

1. Replace substring-based vendor-name detection with one shared boundary-safe matcher that recognizes
   every calibrated execution model while not matching ordinary words that merely contain a token.
2. Use it consistently for planner neutrality and implementation-report evidence, then add both
   directions of regression coverage.

#### Scope

- Files: `tests/contract_support.py`, `tests/test_report_content_contract.py`, `tests/test_runtime_execution_contract.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Planner/card text containing a calibrated model token is rejected.
- [ ] Valid execution evidence containing that token is accepted.
- [ ] A non-model word containing the same substring remains accepted.

### IMPL-04: Make routing language and context deltas auditable

**Source:** `docs/audits/latest-changes-review-20260816-0922.md#LCR-10`
**Source:** `docs/audits/latest-changes-review-20260816-0922.md#LCR-11`
**Severity/Priority:** low
**Workstream:** D — fixture measurement integrity
**Reasoning tier:** standard

#### What to do

1. Give every routing brief explicit language metadata and derive language counts and family coverage
   from it, including an English typographic-punctuation negative case.
2. Store enough structured context-budget history to prove the stated delivery delta and correct the
   rationale to the recorded component arithmetic.

#### Scope

- Files: `tests/fixtures/skill-behaviour/context-budget.json`, `tests/fixtures/skill-behaviour/families.json`, `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/test_skill_behaviour.py`, `tests/test_skill_payload_budget.py`, `tools/skill_payload_budget.py`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Language metrics use explicit fixture identity, not character encoding heuristics.
- [ ] The delivery rationale's structured delta equals the recorded maximum change and component split.
- [ ] Relevant routing, payload, and context tests pass.

## Execution plan

Runtime and workspace mode: resolve per `references/runtime-execution.md`; use the shared directory
only after each wave reports its starting commit. The workstreams touch disjoint implementation
surfaces and may run in parallel. Every wave stays within this guide's one delivery attempt; fresh
verification, not a planner or scheduler, determines whether a repair round is needed.

| Wave | Workstream | Cards | Reasoning | Dependencies |
|---|---|---|---|---|
| 1 | A — executable full-cycle oracle | IMPL-01 | high | none |
| 1 | B — runtime and resume contract | IMPL-02 | high | none |
| 1 | C/D — evidence and fixture integrity | IMPL-03, IMPL-04 | standard | none |
| 2 | integration | all | high | Wave 1 |

## Handoff

- Source: `docs/audits/latest-changes-review-20260816-0922.md`
- Scope: `docs/audits/latest-changes-review-20260816-0922.md#{LCR-01,LCR-02,LCR-03,LCR-04,LCR-05,LCR-06,LCR-07,LCR-08,LCR-09,LCR-10,LCR-11}`
- State: planned
- Evidence: baseline `c145b3ec9f17bfb739e5b2b90824d17d18b50935`; the source's 11 expected-effect readings
- Next: `/start-impl docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1155.md`
