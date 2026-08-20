# Implementation guide — make the card-walk contract singular and enforceable

**Toolkit version:** 10.0.0
**Source:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md`
**Generated:** 2026-08-20 09:54:00
**Severity filter:** low
**Start profile:** default
**Goal doc:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-goal.md`
**First guide:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526.md`
**Parent cycle:** none — standalone goal

## Triage notes

The source verification report emitted three `IV` findings. `IV-01` is already closed by the
operator-confirmed `landed` row in
`docs/audits/operator-decisions-20260820-0046-residue-and-repairs.md`; it is not a target and
gets no card. `IV-02` and `IV-03` remain the complete target set at the `low` filter.

This is the first repair cycle for the card-walk subject. The preceding operator-experience
delivery changed `start-impl/SKILL.md` and its verification emitted these two findings after the
first real walk exposed the contradiction. It changed executable instruction/test surfaces rather
than only lineage artifacts, so the subject-recurrence gate is not met.

### IMPL-01: Define one card-walk disposal contract

**Source:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md#IV-02`, `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md#IV-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — card-walk contract
**Wave:** guide execution wave 1
**Reasoning tier:** high

#### Context

Step 9 and the implementation-report format currently give incompatible disposals for a bullet
whose falsifying change cannot be named. The same format also makes `green-control` mean two
different things: the probe runner's measured empty-redness result and a distinct case where two
independent mechanisms hold a point. The first actual walk followed Step 9, then had to invent a
sixth label that erased whether a mutation had been measured.

#### What to do

1. Make Step 9, the progress example, and the fenced `## Card walk` report format describe the
   same complete set of mutually distinguishable outcomes. Preserve the one-row-per-bullet rule:
   an unnameable falsifying change has a visibly non-satisfied row as well as its explanation in
   `## Deviations from plan`.
2. Keep `cited, not covered` as the separate disposition for a point held by two named independent
   mechanisms. It must not redefine, replace, or be implied by a probe-runner verdict.
3. Reserve `green-control` for the runner's measured result: a named mutation ran, its baseline
   was collected, and no test reddened. Make the report say that this is an assertion gap for
   verifier follow-up, not evidence that the point passed.
4. Name the runner-derived verdict vocabulary as such, and remove the invented ambiguous wording
   from the example/procedure. Reuse or replace prose so the mandatory-path payload remains within
   its recorded budget rather than expanding the same rule in several locations.

Follow the pattern in: `tools/probe_runner.py`'s measured verdict handling and
`impl-verify/SKILL.md` section `#### 2c. Tests`, which already treats an inert sampled mutation as
a finding about the assertion rather than a passing verification step.

#### Scope

- Files: `start-impl/SKILL.md`
- New files: none
- Dependencies: none

#### Definition of Done

- [ ] Step 9, the progress example, and `## Card walk` make the same row-presence rule for every
  attempted bullet.
- [ ] An unnameable falsifying change, `cited, not covered`, and a measured `green-control` are
  visibly distinct and cannot be read as satisfied work.
- [ ] `green-control` retains the runner's meaning and routes the assertion gap to independent
  verification rather than redefining it in report prose.
- [ ] `python3 tools/skill_payload_budget.py` accepts the revised mandatory path.

#### Edge cases

- An attempted bullet with no nameable falsifying change still produces a non-satisfied card-walk
  row and a matching deviation reason.
- A point held by two independent mechanisms names both mechanisms under `cited, not covered` and
  does not claim a probe-runner verdict.
- A named mutation with a measured empty reddened set records `green-control` and does not collapse
  into either unnameable or dual-mechanism coverage.

#### Test scenarios

- **Unit:** parsing the documented Step-9 and report-format wording can distinguish all three
  dispositions and the one-row rule.
- **Integration:** a newly produced implementation report can map each card-walk result to the
  probe runner or the explicitly named non-runner disposal without inventing a sixth outcome.

#### Dependencies

- Blocked by: none
- Blocks: IMPL-02

---

### IMPL-02: Guard the two documented card-walk surfaces against drift

**Source:** `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md#IV-02`, `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md#IV-03`
**Severity/Priority:** ⚠️ med.
**Workstream:** A — card-walk contract
**Wave:** guide execution wave 1
**Reasoning tier:** high

#### Context

The existing falsifiable-card contract tests read the procedure and the report template separately.
They prove each contains some desired words, but never prove both prescribe the same behavior.
Consequently an implementation report could follow one and violate the other without a test
noticing. The separate low-severity `IV-02` from the falsifiable-card-contract delivery owns the
future produced-report corpus sweep; this card must guard the two authoring surfaces only.

#### What to do

1. Extend `tests/test_falsifiable_card_contract.py` with a derived cross-section contract that
   reads Step 9 and the fenced `## Card walk` report block, rather than duplicating a hand-maintained
   vocabulary list.
2. Assert the shared one-row rule and the same unnameable disposal in both places. Assert that
   `green-control` and `cited, not covered` have non-overlapping meanings and that the former
   remains a measured runner result.
3. Add focused revert probes for the two independent halves: reintroducing the row/no-row conflict,
   and overloading `green-control` with the dual-mechanism case. Record the exact reddened test set
   in the implementation report.
4. Do not add a produced-report corpus reader here. Leave that distinct obligation to
   `docs/impl-guides/operator-findings-20260819-2009-falsifiable-card-contract-impl-guide-20260819-2017-verify-report-20260819-2230.md#IV-02`.

#### Scope

- Files: `tests/test_falsifiable_card_contract.py`
- New files: none
- Dependencies: IMPL-01

#### Definition of Done

- [ ] A mutation that restores either contradictory disposal is detected by the derived contract
  test.
- [ ] A mutation that gives `green-control` the `cited, not covered` meaning is detected by a
  separate assertion.
- [ ] The test derives the authored surfaces and vocabulary from the current contract, so its
  subject set does not depend on a growing literal list.
- [ ] The targeted test module and the complete documented quality gates pass.

#### Edge cases

- Deleting the row rule from either Step 9 or the report format causes the derived cross-section
  test to fail.
- Keeping both words while swapping their meanings causes the semantic-separation assertion to
  fail.

#### Test scenarios

- **Unit:** mutate the Step-9 unnameable disposal and confirm the cross-section contract reddens.
- **Integration:** mutate the report-format `green-control` gloss and confirm a different
  cross-section assertion reddens while the first remains attributable.

#### Dependencies

- Blocked by: IMPL-01
- Blocks: nothing

## New Patterns This Guide Introduces

| Pattern | Created by | Location | Used by |
|---------|------------|----------|---------|
| Cross-section semantic contract for an authored report workflow | IMPL-02 | `tests/test_falsifiable_card_contract.py` | IMPL-02 and future card-walk edits |

**Note:** IMPL-01 defines the single vocabulary before IMPL-02 derives and locks it.

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`.
Guide execution waves are composed by tier and start profile — one combination per wave, cheapest
first — then split by file ownership inside each wave. All waves remain inside this guide's initial
`/start-impl` attempt; no wave alone consumes or increments `delivery_round`. That attempt's fresh
verify completes one round; a dirty exact repair starts the next one, while outcome consumes none.
Each agent below owns exactly the files listed for it; no path is owned by two agents, and no agent
line carries a tier range.

### Guide execution wave 1 — `high` (sequential)

- **Agent 1 — Workstream A: card-walk contract** — IMPL-01, IMPL-02 — files:
  `start-impl/SKILL.md`, `tests/test_falsifiable_card_contract.py` — complexity: M — reasoning:
  high

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1 | 1 sequential | 2 | M | high | default | none |

## Handoff

- Source: `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md`
- Scope: `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md#IV-02`, `docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025.md#IV-03`
- State: `planned`
- Evidence: `uncommitted`
- Next: `/start-impl docs/impl-guides/operator-findings-20260819-1515-operator-experience-impl-guide-20260819-1526-verify-report-20260820-0025-impl-guide-20260820-0954.md`
