# Implementation Guide — target IV replan from verify report 20260817-0106

**Toolkit version:** 8.1.1
**Source:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md`
**Generated:** 2026-08-17 01:18:00
**Severity filter:** medium
**Start profile:** default
**Goal doc:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-goal.md`
**First guide:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154.md`
**Parent cycle:** `docs/impl-guides/review-cycle-delivery-20260816-2154.md`

## Triage notes

One target `IV-nn` cleared the `medium` filter and became one card. Subject-recurrence count
(Step 1.7) for its subject — *a fact in `CLAUDE.md` that its own tooling contradicts*:

| Prior cycle | What it changed | What it emitted afterwards |
|---|---|---|
| `…-2154.md#IMPL-17` (this cycle, round 1) | `CLAUDE.md`, `README.md`, `outcome-review/SKILL.md` — removed the stale exemption count and byte figures and the false `vault-review` gotcha | `verified`; the independent verification then found a *second* instance of the same class in the same file, which is this `IV-01` |

One prior cycle, which changed product files rather than only this lineage's own artifacts. No arm
of the recurrence gate fires. The recurrence is nonetheless the reason this card's scope is the
**class** rather than the one line: `IMPL-17` fixed the instances `CR-06` happened to enumerate, and
the next instance surfaced within the same round. A guard is what stops a third.

## Cards

### IMPL-01: Make a `CLAUDE.md` test name that resolves to nothing a red suite

**Source:** `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md#IV-01`
**Severity/Priority:** ⚠️ medium
**Workstream:** A — instruction-file facts
**Reasoning tier:** standard

#### Context
`CLAUDE.md:483` states that `test_quality_gate_blocks_agree` requires the three published gate blocks
byte-identical. No test of that name exists anywhere in the repository; the real guard is
`tests.test_version_consistency.VersionConsistencyTests.test_every_documented_gate_block_copy_is_identical`,
and it passes. `CLAUDE.md` is injected as the binding instruction file for every session, so an agent
told to reason about that guard greps, finds nothing, and may conclude the guard is absent.

This is the same class `CR-06`/`IMPL-17` was carded for, in the same file, in the same round — missed
because `CR-06` scoped itself to byte figures. That is what makes the guard, not just the correction,
the point of this card. The repository already has the shape to copy: `tools/skill_payload_budget.py`
fails when a recorded exemption figure drifts, on the stated principle that "a reviewed exemption
whose number nobody checks is a guard that cannot fail".

#### What to do
1. Replace the stale name at `CLAUDE.md:483` with the real one.
2. Add a contract assertion — `tests/test_version_consistency.py` is where the sibling gate-block
   guard already lives — that **every** `test_[a-z0-9_]+` identifier named in a code span in
   `CLAUDE.md`, `AGENTS.md` and `README.md` resolves to a test defined under `tests/`. Derive both
   sides: the named set from the documents, the defined set from `tests/`. Do not hardcode either,
   and do not assert a count — CLAUDE.md forbids a literal count over a computed subject set.
3. Two committed lifecycle artifacts also carry the stale name — the v13 code-review report's
   coverage-floor row and the round-1 guide it produced. Both are immutable: **leave them exactly as
   they are.** If the derived subject set would reach them, scope it to the three instruction files
   by name.

#### Scope
- Files: `CLAUDE.md`, `tests/test_version_consistency.py`

#### Definition of Done
- [ ] The `IV-01` expected-effect command prints `[]`
- [ ] A new test in `tests/test_version_consistency.py` fails when a nonexistent `test_*` name is
      introduced into any of the three instruction files, and passes on the corrected tree
- [ ] The new test's subject set is derived from the files, never listed
- [ ] No committed report or guide is edited
- [ ] Full Python suite, full quality-gate block, and the Node block all pass

#### Edge cases
- A code span naming a test that lives in `design-prototype/tools/test/` rather than `tests/` — decide
  and record whether the assertion covers it or is scoped to the Python suite by construction.
- A prose mention of a test name outside a code span; the observable's own command reads code spans
  only, so keep the two consistent.

#### Test scenarios
- **Unit:** inject `test_this_does_not_exist` into a fixture copy of an instruction file, assert the
  guard reddens; remove it, assert green.
- **Integration:** full suite green with the corrected `CLAUDE.md`.

#### Dependencies
- Blocked by: none. Blocks: nothing.

## Execution plan

Runtime and workspace mode: resolved at execution time per `references/runtime-execution.md`. One
guide execution wave, one agent, one card. This guide's first `/start-impl` and its fresh independent
verification form delivery round 2 of the parent cycle.

### Guide execution wave 1 — `standard`
- **Agent 1 — Workstream A: instruction-file facts** — IMPL-01 — files: `CLAUDE.md`, `tests/test_version_consistency.py` — complexity: S — reasoning: standard

### Guide execution wave 2 (sequential) — Integration
- Full Python suite and the full Node block, both whole; the two suites read each other's files.

| Guide execution wave | Agents | Cards | Complexity | Reasoning | Start profile | Dependencies |
|-------|--------|-------|------------|-----------|---------------|--------------|
| 1 | 1 | 1 | S | standard | default | none |
| 2 | 1 sequential | integration | S | standard | default | wave 1 |

Every wave is single-tier; no mixed bundle is kept.

## Handoff
- Source: `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md`
- Scope: `docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106.md#IV-01`
- State: `planned`
- Evidence: `38ff318` — the verification emitting this IV is committed
- Next: `/start-impl docs/impl-guides/merged-review-v3-impl-guide-20260816-2154-verify-report-20260817-0106-impl-guide-20260817-0118.md`
