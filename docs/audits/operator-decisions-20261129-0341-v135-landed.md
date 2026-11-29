# Operator decisions — v135 admitted into the 16.12.41 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 03:41:02
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the NOP consumer session `szallas-cr-v5-cycle` on 16.12.40.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `d076c0ca7e80b2f1241ec90a993622d1310e9764`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-384 | Route for `docs/audits/pragmatic-review-report-v135.md#CR-01` | admitted into the 16.12.41 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 2101 tests in 182.1s across 47 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v135.md#CR-01` | landed | coordinator under G-162 (G-384) | landed (G-384): the terminal owner's instruction states each ref resume closed after the stop with its decision, the decision report is a bound source, and the terminal ledger records it, with no observation written | a terminal owner again cannot see or read a decision resume admits after a stop | `d076c0ca7e80b2f1241ec90a993622d1310e9764` | `python3 -m unittest tests.test_terminal_owner_3.ReplanSourceDecisionTerminalTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `d076c0ca7e80b2f1241ec90a993622d1310e9764^`: `FAILED (errors=1)` (tests absent). At `d076c0ca7e80b2f1241ec90a993622d1310e9764`: `OK` (the P1 commit's targeted gate, `Ran 2101 tests in 182.1s across 47 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v135.md`
- Scope: `docs/audits/pragmatic-review-report-v135.md#CR-01`
- State: `reviewed`
- Evidence: `d076c0ca7e80b2f1241ec90a993622d1310e9764`
- Next: `none`
