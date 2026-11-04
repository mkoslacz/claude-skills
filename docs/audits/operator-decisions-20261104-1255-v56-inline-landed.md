# Operator decisions — 16.12.4: pragmatic review v56 CR-01 closed landed

**Generated:** 2026-11-04 12:55:00
**Source:** the standing instructions G-162, G-175 and G-64; admission `docs/audits/operator-decisions-20261104-1240-v56-inline-admission.md#G-177`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `af35c9fe10dc6d93b6c22b79a3a6aebfc4f97709`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-178 | Route for v56 `CR-01` | repaired inline under G-177 and closed `landed` | The fix commit below and its `landed` row; released with 16.12.4 after the full gate | Mateusz (standing instructions G-162, G-175 and G-64; admission `docs/audits/operator-decisions-20261104-1240-v56-inline-admission.md#G-177`) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v56.md#CR-01` | landed | Mateusz (standing instructions G-162, G-175 and G-64; admission `docs/audits/operator-decisions-20261104-1240-v56-inline-admission.md#G-177`) | landed (G-178): `tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_default_cards_drop_a_zero_padded_skipped_row` pins that `launch-verify`'s default card selection drops a `skipped` card the report spells `IMPL-01` when the receiptless set spells it `IMPL-1`, handing `collect --cards IMPL-3`; restoring the raw spelling fails it | a consumer's `launch-verify` again refuses `missing card receipts` for a zero-padded skipped, failed or blocked card | `af35c9fe10dc6d93b6c22b79a3a6aebfc4f97709` | `python3 -m unittest tests.test_wave_driver.LaunchVerifyTests.test_launch_verify_default_cards_drop_a_zero_padded_skipped_row` — from the repository root; revert probe: `tools/wave_driver.py` restored from `af35c9fe10dc6d93b6c22b79a3a6aebfc4f97709^` → `FAILED (failures=1)` | `FAILED (errors=1)`, exit 1 at `af35c9fe10dc6d93b6c22b79a3a6aebfc4f97709^` (test absent); `OK`, exit 0 at `af35c9fe10dc6d93b6c22b79a3a6aebfc4f97709`; revert probe `FAILED (failures=1)`, exit 1 (2026-11-04) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v56.md`
- Scope: `docs/audits/pragmatic-review-report-v56.md#CR-01`
- State: `reviewed`
- Evidence: `af35c9fe10dc6d93b6c22b79a3a6aebfc4f97709`
- Next: the 16.12.4 release; a closing outcome re-reads the row
