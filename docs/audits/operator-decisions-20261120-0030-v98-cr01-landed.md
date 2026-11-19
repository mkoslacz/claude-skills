# Operator decisions — v98 CR-01 admitted into 16.12.23 and closed landed

**Generated:** 2026-11-20 00:30:21
**Source:** Mateusz's answer in this session's chat on 2026-11-20 to a /guide-me walkthrough, quoted verbatim: "D1-A" (v98 CR-01 through the P1 targeted-gate route, into 16.12.23), under the standing G-162 and G-175
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `077c409949cf969abe64957b4ad4b0d711bfc99f`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-269 | Route for `docs/audits/pragmatic-review-report-v98.md#CR-01`, outside the inline bound (two test files change existing assertions) | an operator-confirmed `landed` fix through `--commit-index --targeted-gate` (the P1 clause of `references/inline-repair.md`), in 16.12.23 with v97 (D1-A) | the commit below and its `landed` row | Mateusz ("D1-A", 2026-11-20) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v98.md#CR-01` | landed | Mateusz (G-269, "D1-A") | landed (G-269): `resume`'s target-IV replan `next_action` names the route (commit the guide, then prepare its first wave) and says `package-preflight` is new-package intake only; the pinned assertions read the whole string | the replan next_action again omits the route | `077c409949cf969abe64957b4ad4b0d711bfc99f` | `python3 -m unittest tests.test_round_close_2.RoundCloseReplanResumeTests.test_a_measured_regression_keeps_its_real_outcome_and_its_iv` from the repository root; the observable is unittest's own result line, an exact structural reading | At `077c409949cf969abe64957b4ad4b0d711bfc99f^`: `FAILED (failures=1)` (the old string). At `077c409949cf969abe64957b4ad4b0d711bfc99f`: `OK` (the commit's targeted gate, `Ran 3696 tests in 3790.5s across 69 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v98.md`
- Scope: `docs/audits/pragmatic-review-report-v98.md#CR-01`
- State: `reviewed`
- Evidence: `077c409949cf969abe64957b4ad4b0d711bfc99f`
- Next: `none`
