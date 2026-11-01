# Operator decisions — 16.11.0: pragmatic review v39 repaired inline

**Generated:** 2026-11-02 00:50:00
**Source:** `docs/audits/pragmatic-review-report-v39.md` (`CR-01`, admitted by `docs/audits/operator-decisions-20261101-2349-c21-v39-v40-admission-and-budget.md#G-147`), under the inline repair rule `references/inline-repair.md` and Mateusz's standing instruction "nie pytaj tylko działaj"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `ce00701a2644a679376d856d8f85bf7eacb65154`

## Context

The finding's fix is one hunk of `tools/wave_driver.py` `launch_outcome` (the code-span-only `re.findall` becomes the sibling readers' `.strip("` ")`, +1/−3) plus one regression test in `tests/test_wave_driver.py` (+29 lines, nothing removed). The orchestrator committed it through `lifecycle_gate_dispatch.py --commit-index --inline-repair` after the round-1 verification report and outside every no-commit window; the targeted gate ran `4407 tests in 3490.7s across 71 modules (0 failed)`. With only the test half applied the new test fails (`FAILED (failures=1)`: `(2, None)` instead of `(0, 'ok')`, the consumer's refusal on stderr; `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/v39/readings.txt`). No card of this cycle's guide owns the hunk, and the orchestrator marks no card `verified`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-150 | Route for v39 `CR-01` | repaired inline under G-147 and closed `landed` | The one fix commit below and the `landed` row; this cycle's closing outcome re-reads it | Mateusz (standing instruction; admission `docs/audits/operator-decisions-20261101-2349-c21-v39-v40-admission-and-budget.md#G-147`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v39.md#CR-01` | landed | Mateusz (standing instruction; admission `docs/audits/operator-decisions-20261101-2349-c21-v39-v40-admission-and-budget.md#G-147`) | landed (G-150): `tests.test_wave_driver.LaunchOutcomeTests.test_launch_outcome_binds_a_bare_impl_guide_field` pins that `launch-outcome` binds a verification report whose `Impl guide` field is a bare path and still refuses a bare field naming another guide; restoring the code-span-only reader fails it | `launch-outcome` refuses a bare `Impl guide` field again | `ce00701a2644a679376d856d8f85bf7eacb65154` | `python3 -m unittest tests.test_wave_driver.LaunchOutcomeTests.test_launch_outcome_binds_a_bare_impl_guide_field` — from the repository root; revert probe: the test half alone at `d37dc559` → `FAILED (failures=1)` | `FAILED (errors=1)`, exit 1 at `2919c92c` (test absent); `OK`, exit 0 at `ce00701a2644a679376d856d8f85bf7eacb65154` (2026-11-02) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v39.md`
- Scope: `docs/audits/pragmatic-review-report-v39.md#CR-01`
- State: `reviewed`
- Evidence: `ce00701a2644a679376d856d8f85bf7eacb65154`; `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/evidence/c21-20261101/v39/`
- Next: the round-2 repair of IMPL-6; the closing outcome re-reads this row
