# Operator decisions — v146 admitted into the 16.12.49 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 19:14:16
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Measured by the coordinator from the first, uncommitted 16.12.48 finding-class verification.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `a475c736209ef91a3036a1a2e6211e3377e25fff`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-398 | Route for `docs/audits/pragmatic-review-report-v146.md#CR-02` | admitted into the 16.12.49 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 208 tests in 1.199s`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v146.md#CR-02` | landed | coordinator under G-162 (G-398) | landed (G-398): the three template instances are fixed and a reader refuses any shipped template row off its header or worked sweep off its value form | a shipped template table again carries a row whose cell count differs from its header, or a worked sweep printing a form its value does not list | `a475c736209ef91a3036a1a2e6211e3377e25fff` | `python3 -m unittest tests.test_falsifiable_card_contract.TemplateTableShapeTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `a475c736209ef91a3036a1a2e6211e3377e25fff^`: `FAILED (errors=1)` (tests absent). At `a475c736209ef91a3036a1a2e6211e3377e25fff`: `OK` (the P1 commit's targeted gate, `Ran 208 tests in 1.199s`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v146.md`
- Scope: `docs/audits/pragmatic-review-report-v146.md#CR-02`
- State: `reviewed`
- Evidence: `a475c736209ef91a3036a1a2e6211e3377e25fff`
- Next: `none`
