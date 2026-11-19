# Operator decisions — v96 CR-01 admitted into 16.12.22, repaired inline and closed landed

**Generated:** 2026-11-19 17:56:22
**Source:** the standing operator instructions G-162 (every consumer-session report is judged by pragmatic review and admitted to the next version) and G-175, applied by the coordinator on the Spa.cz mobile API session's MR2 completion note (16.12.21); for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `7836bd78caad02343a0b25177b80c6addfc51508`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-266 | Route for `docs/audits/pragmatic-review-report-v96.md#CR-01` | admitted into 16.12.22, repaired inline (inside the bound: +3 in one file plus one adds-only test) and closed `landed`; until it is installed, the workaround is passing the committed outcome with `--outcome` | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v96.md#CR-01` | landed | coordinator under G-162 (G-266) | landed (G-266): with no `--outcome`, `resume`'s `next_action` names the committed closing outcomes `_committed_closing_outcomes` finds and the `--outcome` rerun instead of the launch instruction; identity still comes only from explicit `--outcome` paths; `tests.test_round_close_outcome_resume.ClosingOutcomeCommitOrderTests.test_resume_without_outcome_names_the_committed_closing_outcomes` drives the real resume | resume again tells the operator to launch an already committed closing outcome | `7836bd78caad02343a0b25177b80c6addfc51508` | `python3 -m unittest tests.test_round_close_outcome_resume.ClosingOutcomeCommitOrderTests.test_resume_without_outcome_names_the_committed_closing_outcomes` from the repository root; the observable is unittest's own result line, an exact structural reading | At `7836bd78caad02343a0b25177b80c6addfc51508^`: `FAILED (errors=1)` (the test is absent). At `7836bd78caad02343a0b25177b80c6addfc51508`: `OK` (the inline commit's targeted gate, `Ran 3695 tests in 3459.2s across 69 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v96.md`
- Scope: `docs/audits/pragmatic-review-report-v96.md#CR-01`
- State: `reviewed`
- Evidence: `7836bd78caad02343a0b25177b80c6addfc51508`
- Next: `none`
