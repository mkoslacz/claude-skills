# Operator decisions — pragmatic review v114: the impl-verify Cost vector template row

**Generated:** 2026-11-27 03:34:43
**Source:** the standing G-162 and G-175 and Mateusz's continuous mode; coordinator default, for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `24b4aee1a717f457ac523607da7cf302d8ff4359`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-325 | Route for `docs/audits/pragmatic-review-report-v114.md#CR-01` (`impl-verify/SKILL.md` +1/−1, 0 B net, plus an added-only test; `inline_repair_bound` returns `None`) | admitted into 16.12.29 as an inline repair (G-64 admission taken by default); the report's open operator questions (a dispatcher dry run on the verifier's publication step; the same wording in `start-impl` and `outcome-review`) stay for Mateusz | the commit below and its `landed` row | coordinator under G-162 in continuous mode; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v114.md#CR-01` | landed | coordinator under G-162 (G-325) | landed (G-325): the impl-verify Cost vector row shows `prompt/context bytes: N B` | a verifier following the row again writes a Cost vector the staged gate refuses | `24b4aee1a717f457ac523607da7cf302d8ff4359` | From the repository root run `python3 -m unittest tests.test_report_content_contract_2.CostVectorPredicateTests.test_the_impl_verify_template_row_filled_with_a_number_is_clean` — an exact structural reading: unittest's own result line | At `24b4aee1a717f457ac523607da7cf302d8ff4359^`: `FAILED (errors=1)` (the test is absent). At `24b4aee1a717f457ac523607da7cf302d8ff4359`: `OK` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v114.md`
- Scope: `docs/audits/pragmatic-review-report-v114.md#CR-01`
- State: `reviewed`
- Evidence: `24b4aee1a717f457ac523607da7cf302d8ff4359`
- Next: `none`
