# Implementation Report — restore the reference-backed `capability` contract

## Summary

- **Source guide:** `docs/impl-guides/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702.md`
- **Source report:** `docs/audits/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657.md`
- **Result commit:** uncommitted — the operator explicitly requested no commit.
- **Toolkit version:** 7.1.1
- **Runtime and workspace mode:** Codex collaboration exposed `spawn_agent` with per-agent model and reasoning-effort selectors, but the guide has one workstream and the operator authorized only this bounded card. Round 1 therefore ran single-agent sequentially; no launch call was used.
- **Reasoning tier applied:** Workstream A / `IMPL-01`: `high` → `gpt-5.6-sol` at `xhigh`, in the orchestrating session. No tier degraded, no mixed bundle, and no off-table resolution.
- **Agent bases:** the single implementing agent confirmed `82d8b021e1449717be16d49514a66e020c32975e` before work; it matched the required base.
- **Baseline tests:** 12 focused contract tests; 101 behavioural tests; 592 Python tests discoverable.
- **Final tests:** 13 focused contract tests; 101 behavioural tests; 592 Python tests discoverable (+1 focused test).
- **Branch coverage (changed files):** N/A — the changed runtime artifacts are Markdown and the changed Python test file has no module-level coverage target.
- **Mutation score (changed files):** N/A — no mutation framework is configured. The focused contract suite performs two named in-process documentation mutations.
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none.

## Card results

| Card | Outcome | Evidence |
|---|---|---|
| `docs/impl-guides/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702.md#IMPL-01` | implemented | `python3 -m unittest tests.test_review_cycle_change_brief_contract` — 13 passing tests, including the two discriminating mutations |

Fix level: inline (one entry boundary shared by the skill and its authoring reference).

The repaired contract makes `capability` require exact target + concrete reference evidence + checkable outcome(s); a missing reference asks only for that evidence. `direct-change` remains target + outcome(s) without reference evidence. Both entries emit the same canonical `OP-nn` source report as the first `/impl-guide` source and retain the same lifecycle, lineage, global-open-set, scope-gate, and no-auto-invoke rules.

## Architectural changes

One explicit ingress distinction, no new executor or state model: reference-backed `capability` and reference-free `direct-change` converge on the existing canonical operator-findings report and standard lifecycle.

## Warnings

`npm run test` and `npm run test:coverage` in `design-prototype/tools` fail outside this card's scope: `COVERAGE_REGRESSION: proto-comments.js branches 74.86% < 75.14%`. Evidence: the command output identified the unchanged `proto-comments.js` threshold after this card modified only `review-cycle/SKILL.md`, `references/review-cycle-change-entry.md`, and `tests/test_review_cycle_change_brief_contract.py`; `npm run format:check` and `npm run lint` passed. No repair was made because the guide excludes that subsystem.

## CLAUDE.md Changes Made

None. The guide and operator explicitly restrict edits to the card-owned files; no new project-wide convention or mechanism was introduced.

## Deviations from plan

No scope deviation. The guide's generic mandatory `CLAUDE.md` update was not applied because it would violate the card's explicit file scope and the operator's no-outside-files instruction.

## Failed / skipped cards

None.

## Follow-up

Independent verification has not been run or claimed in this implementation round.

## Handoff

- Source: `docs/impl-guides/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702.md`
- Scope: `docs/impl-guides/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702.md#IMPL-01`
- State: `implemented`
- Evidence: `uncommitted`; `python3 -m unittest tests.test_review_cycle_change_brief_contract`
- Next: independent verification of `docs/impl-guides/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702.md`
