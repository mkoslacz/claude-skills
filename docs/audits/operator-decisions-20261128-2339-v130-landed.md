# Operator decisions — v130 admitted into the 16.12.38 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-28 23:39:03
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the consumer session 'Software factory workflow' for Mateusz, who approved deleting the blocked report to continue (D1-A).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `54daee0eea85dcfa3502230c00a248baa6187576`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-379 | Route for `docs/audits/pragmatic-review-report-v130.md#CR-01` | admitted into the 16.12.38 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 3671 tests in 242.7s across 64 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v130.md#CR-01` | landed | coordinator under G-162 (G-379) | landed (G-379): observe, the chain-head preflight and progress no longer count a pre-admission block a later report of the same attempt retries from the same head as a chain tip; two verdict-bearing heads still fork | a blocked verification and its protected retry again fork the chain | `54daee0eea85dcfa3502230c00a248baa6187576` | `python3 -m unittest tests.test_round_close_2.RetriedPreAdmissionBlockTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `54daee0eea85dcfa3502230c00a248baa6187576^`: `FAILED (errors=1)` (tests absent). At `54daee0eea85dcfa3502230c00a248baa6187576`: `OK` (the P1 commit's targeted gate, `Ran 3671 tests in 242.7s across 64 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v130.md`
- Scope: `docs/audits/pragmatic-review-report-v130.md#CR-01`
- State: `reviewed`
- Evidence: `54daee0eea85dcfa3502230c00a248baa6187576`
- Next: `none`
