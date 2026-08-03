# Implementation Report — row-only downgrade coverage

## Summary
- **Source guide:** `docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900.md`
- **Source report:** `docs/impl-guides/latest-changes-review-20260803-0822-impl-guide-20260803-0833-verify-report-20260803-0857.md`
- **Result commit:** `22d12ab` (version bump `e85b9ad`)
- **Toolkit version:** 5.3.2
- **Runtime and workspace mode:** Claude Code; shared working directory — one implementation agent
  owning `references/finding_guard.py`, `tests/test_finding_guard.py`,
  `references/review-lifecycle.md`, `CLAUDE.md`; orchestrator-only commits
- **Reasoning tier applied:** standard (Workstream A); no degradation
- **Agent bases:** agent reported `e5988b0c…`, matching expected base `e5988b0`; no mismatch
- **Baseline tests:** 98
- **Final tests:** 99 (+1 new)
- **Branch coverage (changed files):** N/A — no Python coverage tooling
- **Mutation score (changed files):** N/A tooling; revert-only-the-guard check reddened exactly the
  new test (1 red / 32 green), 99/99 with the fix restored
- **Total cards:** 1 | ✅ 1 | ❌ 0 | ⏸️ 0
- **Cards merged (shared root cause):** none

## Card results

| Card | Outcome | Evidence |
|------|---------|----------|
| `docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900.md#IMPL-1` | implemented | `22d12ab`; `test_rejects_a_downgrade_named_only_outside_finding_rows` (prose-only, malformed-row, and header/separator cases in one fixture); revert-check reddens exactly it |

Fix level: inline (1 occurrence — the parser is the single mention-collection point).

## Architectural changes
None. `_parse_findings` now feeds `finding_refs` only from identity-creating rows (first cell a
valid finding ID), whole-row; docstrings state the row-only invariant.

## Warnings
None.

## CLAUDE.md Changes Made
Downgrade gotcha now states the `IV-nn` row itself must name the card (any column) and that prose
in `## Findings` never counts. Current-state version aligned to `5.3.2` in the bump commit.

## Deviations from plan
- The guide's non-first-column accept scenario is pinned by the three pre-existing accept tests
  (full ref, bare ID, grouped — all in non-first columns) instead of a duplicate new test.
- The prose-only fixture also folds in the malformed-row and header/separator edge cases.

## Failed / skipped cards
None.

## Follow-up
- Independent `/impl-verify` for this guide (bundled with the open-work wiring round).

## Handoff
- Source: `docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900.md`
- Scope: `docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900.md#IMPL-1`
- State: `implemented`
- Evidence: `22d12ab; python3 -m unittest discover -s tests -t . → 99 OK; check --base HEAD ok`
- Next: `/impl-verify docs/impl-guides/downgrade-verify-report-0857-impl-guide-20260803-0900.md`
