# Operator decisions — v93 CR-01 admitted into 16.12.19, repaired inline and closed landed

**Generated:** 2026-11-18 22:44:00
**Source:** the standing operator instructions G-162 (every consumer-session report is judged by pragmatic review and admitted to the next version) and G-175, applied by the coordinator on the Flutter NOP orchestrator's 16.12.18 report; for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `4d9cc89412ee611462d338078ac6326ed4bcefe1`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-260 | Route for `docs/audits/pragmatic-review-report-v93.md#CR-01` | admitted into 16.12.19, repaired inline (inside the bound: +3/−1 in one file plus one adds-only test) and closed `landed`; the 16.12.19 release gate was stopped and is rerun once over both changes (G-175); the consumer already recovered through act UW-02 and owes nothing | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v93.md#CR-01` | landed | coordinator under G-162 (G-260) | landed (G-260): `_capture_unadmitted` names the given `--expected-base` and the derived round base in its `UNADMITTED_WRITER_RANGE` refusal; the tag and the condition are unchanged; `RoundEvidenceTests.test_an_unadmitted_base_refusal_names_the_derived_round_base` asserts the whole stderr line through the real CLI | the refusal again omits either base | `4d9cc89412ee611462d338078ac6326ed4bcefe1` | `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_an_unadmitted_base_refusal_names_the_derived_round_base` from the repository root; the observable is unittest's own result line, an exact structural reading | At `4d9cc89412ee611462d338078ac6326ed4bcefe1^`: `FAILED (errors=1)` (the test is absent). At `4d9cc89412ee611462d338078ac6326ed4bcefe1`: `OK` (the inline commit's targeted gate, `Ran 4454 tests in 3803.4s across 74 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v93.md`
- Scope: `docs/audits/pragmatic-review-report-v93.md#CR-01`
- State: `reviewed`
- Evidence: `4d9cc89412ee611462d338078ac6326ed4bcefe1`
- Next: `none`
