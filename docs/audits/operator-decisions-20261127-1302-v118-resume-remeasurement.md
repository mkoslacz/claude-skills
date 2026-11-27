# Operator decisions — v118 CR-01: resume replays a report-reusing re-measurement

**Generated:** 2026-11-27 13:02:25
**Source:** Mateusz's answer in this session's chat on 2026-11-27, quoted verbatim: "D4-A" (G-343 in `docs/audits/operator-decisions-20261127-1131-v117-below-floor-ivs.md`: a pragmatic review of resume's refusal and its fix into the release)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `81320ba5b5ee3dbf13b73883294bdc1878e49304`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-345 | Route for `docs/audits/pragmatic-review-report-v118.md#CR-01` (`references/review-cycle-phase-contract.py` +15/−4, `tools/round_close.py` +89/−21, an add-only test; over the inline bound) | an operator-confirmed `landed` fix through `--commit-index --targeted-gate` (P1), the fix G-343 ("D4-A") sends into the release; it ships in 16.12.30, because 16.12.29 became the v117 hotfix (G-344) | the commit below and its `landed` row | Mateusz ("D4-A", 2026-11-27) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v118.md#CR-01` | landed | Mateusz (G-345 under G-343, "D4-A") | landed (G-345): `resume` replays a verification re-measuring the implementation report its previous head verified, as a verification only, with no new attempt or delivery round | `resume` again refuses a re-measurement CLAUDE.md names | `81320ba5b5ee3dbf13b73883294bdc1878e49304` | From the repository root run `python3 -m unittest tests.test_round_close_2.RemeasurementResumeTests.test_resume_replays_a_remeasurement_without_spending_a_delivery_round` — an exact structural reading: unittest's own result line over an `assertEqual` on resume's phase, head, rounds, verified cards, target IVs and ledger iteration | At `2f1f3d23cd0383e2e02564455a6c8dbf66fbd38c`: `FAILED (errors=1)` (the test is absent). At `81320ba5b5ee3dbf13b73883294bdc1878e49304`: `OK` (the commit's targeted gate, `Ran 4053 tests in 383.6s across 72 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v118.md`
- Scope: `docs/audits/pragmatic-review-report-v118.md#CR-01`
- State: `reviewed`
- Evidence: `81320ba5b5ee3dbf13b73883294bdc1878e49304`
- Next: `none`
