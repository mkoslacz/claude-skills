# Operator decisions — v148 admitted into the 16.12.52 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 21:30:20
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Mateusz answered D1-B to v148's D11; v148 question 2 (route) follows G-162. The option-A patch was not used; the coordinator adapted it to the docs/ exclusion v148 priced (report line 82, test.log R7b).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `91bc3bc6390875dccf36a5a66e38448ea9b361e6`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-402 | Route for `docs/audits/pragmatic-review-report-v148.md#CR-01` | admitted into the 16.12.52 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 6164 tests in 255.1s across 125 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-402-D1 | v148 D11: which targeted-gate selection — A every module, B every module only for a non-.py path (outside docs/, as priced) or a package __init__.py, C keep and rely on the release gate? | "D1-B" (Mateusz, this coordinator session, 2026-11-29, to a /guide-me block that showed B at +19 s per P1 commit catching all three measured misses) | `fix-CR-01-B.patch` and its `landed` row; replaces G-137's selection sentence in `references/inline-repair.md` | Mateusz | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v148.md#CR-01` | landed | coordinator under G-162 (G-402) | landed (G-402): Mateusz chose option B (D1-B): every module runs for a staged non-.py path outside docs/ or a package __init__.py, which covers all three measured misses; the .py-by-path and tool-import channels stay with the release gate by that decision | a P1 commit passes its targeted gate and a module reading one of its staged files fails the release gate, whatever the channel; or the +19 s per commit is measured materially higher | `91bc3bc6390875dccf36a5a66e38448ea9b361e6` | `python3 -m unittest tests.test_lifecycle_gate_dispatch.TargetedGateModuleSelectionTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `91bc3bc6390875dccf36a5a66e38448ea9b361e6^`: `FAILED (errors=1)` (tests absent). At `91bc3bc6390875dccf36a5a66e38448ea9b361e6`: `OK` (the P1 commit's targeted gate, `Ran 6164 tests in 255.1s across 125 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v148.md`
- Scope: `docs/audits/pragmatic-review-report-v148.md#CR-01`
- State: `reviewed`
- Evidence: `91bc3bc6390875dccf36a5a66e38448ea9b361e6`
- Next: `none`
