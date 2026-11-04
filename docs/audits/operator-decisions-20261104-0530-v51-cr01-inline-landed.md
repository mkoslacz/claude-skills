# Operator decisions — 16.12.1: pragmatic review v51 CR-01 repaired inline

**Generated:** 2026-11-04 05:30:00
**Source:** `docs/audits/pragmatic-review-report-v51.md` (`CR-01`, admitted by `docs/audits/operator-decisions-20261104-0130-v50-v51-admission.md#G-164`) under the inline repair rule `references/inline-repair.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `9e889f6a50295e06353060c4faee6d99177b0c10`

## Context

The fix is three lines of the writer brief's `## Untrusted content` section in `tools/wave_driver.py` `render_brief` (+3/−1) plus one new test class in `tests/test_wave_driver.py` (+41 lines, nothing removed). The orchestrator committed it through `lifecycle_gate_dispatch.py --commit-index --inline-repair docs/audits/pragmatic-review-report-v51.md#CR-01` after G-164 and before the 16.12.1 release; the targeted gate ran `Ran 4464 tests in 2221.2s across 71 modules (0 failed)`. In a disposable clone at the fix commit with `tools/wave_driver.py` restored from its parent, the new test fails (`FAILED (failures=1)`). The guide `docs/impl-guides/pragmatic-review-report-v50-impl-guide-20261104-0130.md` names G-164's register for this row; G-164's register was committed before the fix existed, as the inline rule's admission-first order requires, so the row is recorded here instead.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-165 | Route for v51 `CR-01` | repaired inline under G-164 and closed `landed` | The one fix commit below and the `landed` row; the 16.12.2 package's closing outcome of v51 re-reads it | Mateusz (standing instructions G-162 and G-64; admission `docs/audits/operator-decisions-20261104-0130-v50-v51-admission.md#G-164`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v51.md#CR-01` | landed | Mateusz (standing instructions G-162 and G-64; admission `docs/audits/operator-decisions-20261104-0130-v50-v51-admission.md#G-164`) | landed (G-165): `tests.test_wave_driver.WriterWaitBoundaryTests.test_a_writer_brief_continues_past_a_reports_handoff_instead_of_waiting` pins that a launched writer brief's `## Untrusted content` section tells the writer to quote ask-and-wait text under `Deviations` and continue, and names a report's Handoff `Next` line as the orchestrator's route; restoring the section's old text fails it | a delegated writer again ends `DELEGATED_NO_DELIVERY` asking whether to continue after reading its feedback report | `9e889f6a50295e06353060c4faee6d99177b0c10` | `python3 -m unittest tests.test_wave_driver.WriterWaitBoundaryTests.test_a_writer_brief_continues_past_a_reports_handoff_instead_of_waiting` — from the repository root; revert probe: `tools/wave_driver.py` restored from `9e889f6a50295e06353060c4faee6d99177b0c10^` → `FAILED (failures=1)` | `FAILED (errors=1)`, exit 1 at `9e889f6a50295e06353060c4faee6d99177b0c10^` (test absent); `OK`, exit 0 at `9e889f6a50295e06353060c4faee6d99177b0c10` (2026-11-04) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v51.md`
- Scope: `docs/audits/pragmatic-review-report-v51.md#CR-01`
- State: `reviewed`
- Evidence: `9e889f6a50295e06353060c4faee6d99177b0c10`
- Next: the 16.12.1 release; the 16.12.2 package's closing outcome of v51 re-reads this row
