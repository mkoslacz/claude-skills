# Operator decisions — v128 admitted into the 16.12.38 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-28 23:20:28
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the consumer session 'Software factory workflow' for Mateusz ("niech nie uruchamia dla każdej z kart bo powinno to iść raz dla całości").
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `f8b876bb767a12ea07101c39097ee08e5208a4b8`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-377 | Route for `docs/audits/pragmatic-review-report-v128.md#CR-01` | admitted into the 16.12.38 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 208 tests in 2.154s`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v128.md#CR-01` | landed | coordinator under G-162 (G-377) | landed (G-377): a Probe results row may cite one spec of a probe batch declared once, read by the same reader in draft preflight and the staged gate, and the template forbids re-running probes to shorten a row | a verifier again re-runs managed probes to fit the Command cell, or a fabricated batch row is admitted | `f8b876bb767a12ea07101c39097ee08e5208a4b8` | `python3 -m unittest tests.test_report_preflight.ProbeBatchReferenceTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `f8b876bb767a12ea07101c39097ee08e5208a4b8^`: `FAILED (errors=1)` (tests absent). At `f8b876bb767a12ea07101c39097ee08e5208a4b8`: `OK` (the P1 commit's targeted gate, `Ran 208 tests in 2.154s`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v128.md`
- Scope: `docs/audits/pragmatic-review-report-v128.md#CR-01`
- State: `reviewed`
- Evidence: `f8b876bb767a12ea07101c39097ee08e5208a4b8`
- Next: `none`
