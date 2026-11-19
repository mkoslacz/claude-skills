# Operator decisions — v95 CR-01 admitted into 16.12.21, repaired inline and closed landed

**Generated:** 2026-11-19 14:25:12
**Source:** the standing operator instructions G-162 (every consumer-session report is judged by pragmatic review and admitted to the next version) and G-175, applied by the coordinator on the Spa.cz mobile API session's MR2 recovery report (step 6, 16.12.20); for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `8cf3e9d93964b558cad6f1887cb9f98c004e3717`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-265 | Route for `docs/audits/pragmatic-review-report-v95.md#CR-01` | admitted into 16.12.21, repaired inline (one test-reader file, +3 logic lines plus one adds-only test) and closed `landed`; it is the consumer's only route to commit its unchanged protected MR2 outcome draft (v95 `recovery.md`) | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v95.md#CR-01` | landed | coordinator under G-162 (G-265) | landed (G-265): `expected_effect_rows` skips a table with a `Value now` column, so a closing outcome's re-reading of its source's `Read how` is not charged as a new emission, while the outcome's own expected-effect rows stay read; `tests.test_falsifiable_card_contract.ProxyReadingDeclaresItselfTests.test_an_outcome_measurement_of_a_source_reading_is_not_an_emission` asserts both halves | a closing outcome is again charged for its source's undeclared readings | `8cf3e9d93964b558cad6f1887cb9f98c004e3717` | `python3 -m unittest tests.test_falsifiable_card_contract.ProxyReadingDeclaresItselfTests.test_an_outcome_measurement_of_a_source_reading_is_not_an_emission` from the repository root; the observable is unittest's own result line, an exact structural reading | At `8cf3e9d93964b558cad6f1887cb9f98c004e3717^`: `FAILED (errors=1)` (the test is absent). At `8cf3e9d93964b558cad6f1887cb9f98c004e3717`: `OK` (the inline commit's targeted gate, `Ran 349 tests in 40.4s across 2 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v95.md`
- Scope: `docs/audits/pragmatic-review-report-v95.md#CR-01`
- State: `reviewed`
- Evidence: `8cf3e9d93964b558cad6f1887cb9f98c004e3717`
- Next: `none`
