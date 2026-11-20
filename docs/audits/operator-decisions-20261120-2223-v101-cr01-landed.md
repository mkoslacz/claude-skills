# Operator decisions — v101 CR-01 admitted into 16.12.25, repaired inline and closed landed

**Generated:** 2026-11-20 22:23:11
**Source:** the standing operator instructions G-162 (every consumer-session report is judged by pragmatic review and admitted to the next version) and G-175, applied by the coordinator on the Spa.cz mobile API session's MR4 third-review reports (16.12.22 and 16.12.23); for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `4d2b01843ceb11e4be6f13e9e16bbbb14712f7b8`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-272 | Route for `docs/audits/pragmatic-review-report-v101.md#CR-01` | admitted into 16.12.25, repaired inline (inside the bound: +3/−3 in one file plus one adds-only test) and closed `landed`; until it is installed, pass the rendered draft Markdown as `--draft` | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v101.md#CR-01` | landed | coordinator under G-162 (G-272) | landed (G-272): `report_author` refuses a `--draft` with no readable card outcomes by naming the draft and its preflight error instead of falling back to the strict floor; `tests.test_implementation_authorship.SingleAuthorReportTests.test_report_author_names_a_facts_file_passed_as_the_signer_draft` asserts the exit code and the whole stderr line | report-author again names an unrelated cause for a wrong --draft input | `4d2b01843ceb11e4be6f13e9e16bbbb14712f7b8` | `python3 -m unittest tests.test_implementation_authorship.SingleAuthorReportTests.test_report_author_names_a_facts_file_passed_as_the_signer_draft` from the repository root; the observable is unittest's own result line, an exact structural reading | At `4d2b01843ceb11e4be6f13e9e16bbbb14712f7b8^`: `FAILED (errors=1)` (the test is absent). At `4d2b01843ceb11e4be6f13e9e16bbbb14712f7b8`: `OK` (the inline commit's targeted gate, `Ran 3699 tests in 3406.7s across 69 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v101.md`
- Scope: `docs/audits/pragmatic-review-report-v101.md#CR-01`
- State: `reviewed`
- Evidence: `4d2b01843ceb11e4be6f13e9e16bbbb14712f7b8`
- Next: `none`
