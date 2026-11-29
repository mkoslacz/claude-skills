# Operator decisions — v144 admitted into the 16.12.49 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 19:07:20
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the consumer session `abdiag-readout-fixes` (ab-test-diagnosis, new docs/plumbrule layout) on 16.12.47, plus the wrapped-card-Source reading of the first, uncommitted 16.12.48 finding-class verification.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `d38ed9b16cc55342b4063dda6545a3de59cc9f81`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-396 | Route for `docs/audits/pragmatic-review-report-v144.md#CR-01` | admitted into the 16.12.49 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 4711 tests in 213.4s across 80 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v144.md#CR-01` | landed | coordinator under G-162 (G-396) | landed (G-396): every Source reader goes through one shared reader that accepts backticked, bare, comma-separated, soft-wrapped and grouped forms, and an AST census refuses a new divergent read | a lifecycle Source field written in a form the toolkit's own templates emit is again read as empty or partial | `d38ed9b16cc55342b4063dda6545a3de59cc9f81` | `python3 -m unittest tests.test_source_field_census` from the repository root; the observable is unittest's own result line, an exact structural reading | At `d38ed9b16cc55342b4063dda6545a3de59cc9f81^`: `FAILED (errors=1)` (tests absent). At `d38ed9b16cc55342b4063dda6545a3de59cc9f81`: `OK` (the P1 commit's targeted gate, `Ran 4711 tests in 213.4s across 80 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v144.md`
- Scope: `docs/audits/pragmatic-review-report-v144.md#CR-01`
- State: `reviewed`
- Evidence: `d38ed9b16cc55342b4063dda6545a3de59cc9f81`
- Next: `none`
