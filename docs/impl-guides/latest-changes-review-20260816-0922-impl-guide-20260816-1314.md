# Implementation Guide — close the autonomous-cycle contract gaps (package migration)

**Toolkit version:** 8.1.1
**Source:** `docs/audits/latest-changes-review-20260816-0922.md`, `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1155.md`
**Generated:** 2026-08-16 13:14 +0200
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314-goal.md`
**First guide:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-1314.md`
**Migration predecessor:** `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1155.md`, `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1155-goal.md`, `docs/impl-guides/review-cycle-delivery-20260816-1155.md`
**Migration state:** active successor; predecessor is unattempted and never executable
**Baseline commit:** `c145b3ec9f17bfb739e5b2b90824d17d18b50935` — docs: record review cycle latest changes audit

## Legacy package migration

The committed 11:55 package is unattempted but predates the five-field Goal identity: its guide has
no First guide/Parent cycle rows, its Goal doc lacks Goal doc, and its parent plan lacks all three
root rows. It remains immutable evidence. This 13:14 guide is its explicit successor and the only
authorized `/start-impl` entry; it copies the source refs, severity floor, profile, target scope,
and acceptance criteria without reinterpretation. No implementation or verification report names
the predecessor, so no card outcome is discarded or duplicated.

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
- Requires: orchestrator-owned sequential execution; in a shared working directory, `AGENTS.md`
  and `CLAUDE.md` stay reserved to the orchestrator.
- Dependencies: IMPL-03 owns `tests/test_runtime_execution_contract.py` in Wave 1 and
  prepares its shared runtime-contract coverage before this workstream starts.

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
only after each wave reports its starting commit. Every launched agent owns exactly the paths listed
for its workstream and must not modify a path outside that list. Concurrent launched workstreams
have disjoint lists.
`tests/test_runtime_execution_contract.py` is the one deliberate serial handoff: Workstream C owns
it in Wave 1, then Workstream B may reconcile it only after Wave 2 is committed. `AGENTS.md` and
`CLAUDE.md` are reserved to the orchestrator in a shared directory, so Workstream B is explicitly
orchestrator-owned and sequential, never a launched agent. It is never owned by two live agents.
Every wave stays within this guide's one delivery attempt; fresh verification, not a planner or
scheduler, determines whether a repair round is needed.

### Guide execution wave 1 — `standard` / `default` (2 agents, parallel)

- **Agent 1 — Workstream C: execution-evidence vocabulary** — IMPL-03 — files:
  `tests/contract_support.py`, `tests/test_report_content_contract.py`,
  `tests/test_runtime_execution_contract.py` — complexity: S — reasoning: standard
- **Agent 2 — Workstream D: fixture measurement integrity** — IMPL-04 — files:
  `tests/fixtures/skill-behaviour/context-budget.json`,
  `tests/fixtures/skill-behaviour/families.json`,
  `tests/fixtures/skill-behaviour/routing-briefs.json`, `tests/test_skill_behaviour.py`,
  `tests/test_skill_payload_budget.py`, `tools/skill_payload_budget.py` — complexity: S —
  reasoning: standard

### Guide execution wave 2 — `high` / `default` (1 agent; after wave 1)

- **Agent 3 — Workstream A: executable full-cycle oracle** — IMPL-01 — files:
  `references/review-cycle-phase-contract.py`,
  `references/prototype-delivery-phase-machine.md`,
  `tests/test_review_cycle_phase_contract.py` — complexity: M — reasoning: high

### Guide execution wave 3 — `high` / `default` (orchestrator-owned, sequential; after wave 2)

- **Orchestrator — Workstream B: runtime and resume contract** — IMPL-02 — files:
  `AGENTS.md`, `CLAUDE.md`, `impl-guide/SKILL.md`, `impl-verify/SKILL.md`,
  `references/goal-loop.md`, `references/review-cycle-change-entry.md`,
  `references/runtime-execution.md`, `review-cycle/SKILL.md`, `start-impl/SKILL.md`,
  `tests/test_goal_loop_contract.py`, `tests/test_review_cycle_change_brief_contract.py`,
  `tests/test_runtime_execution_contract.py` — complexity: M — reasoning: high — execution:
  orchestrator-owned sequential

### Guide execution wave 4 — `high` / `default` (sequential integration; after wave 3)

- **Integrator — cross-workstream integration** — no implementation card and no owned writable
  path; run the integrated checks read-only. A detected conflict or extra write creates an explicit
  repair wave rather than silently taking an agent-owned file.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|---|---|---|---|---|---|---|
| 1 | 2 parallel | IMPL-03, IMPL-04 | S | standard | default | none |
| 2 | 1 launched agent | IMPL-01 | M | high | default | Wave 1 |
| 3 | orchestrator sequential | IMPL-02 | M | high | default | Wave 2; IMPL-02 consumes IMPL-03's test-owned runtime-contract surface and retains reserved orchestrator files |
| 4 | 1 sequential integrator | integration | S | high | default | Wave 3 |

## Handoff

- Source: `docs/audits/latest-changes-review-20260816-0922.md`, `docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1155.md`
- Scope: `docs/audits/latest-changes-review-20260816-0922.md#{LCR-01,LCR-02,LCR-03,LCR-04,LCR-05,LCR-06,LCR-07,LCR-08,LCR-09,LCR-10,LCR-11}`
- State: planned
- Evidence: predecessor `4b446a4f5b4cfde3659894067f4c9e663336f371`; `finding_guard.py open` records all 11 target refs as not attempted
- Next: `/start-impl docs/impl-guides/latest-changes-review-20260816-0922-impl-guide-20260816-1314.md`
