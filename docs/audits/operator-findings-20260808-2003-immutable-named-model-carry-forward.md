# Operator findings — immutable named-model report carry-forward

**Generated:** 2026-08-08 20:03:00 +0200
**Source:** operator authorization to repair the global named-model quality-gate blocker without
rewriting immutable lifecycle artifacts
**Target:** `docs/impl-guides/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702-verify-report-20260807-1722.md`

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | lifecycle report-content guard | The post-rule verification report at the target path was committed with `Reasoning tier applied: high (implementing tier: high)`. It resolves a tier yet names no model, so the content contract correctly fails. The report is immutable; editing it would falsify its 2026-08-07 verification evidence. Carry the defect forward through one exact whole-field exception tied to this finding, and retain the prospective test so every new post-rule report without a named model still fails. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260808-2003-immutable-named-model-carry-forward.md#OP-01` | the post-rule named-model contract accepts only the one exact immutable whole-field exception linked to this OP row, while an unrecorded whole-field or row-level unnamed-model defect remains a test failure | `python3 -m unittest tests.test_report_content_contract.NamedModelInReportsTests` | the target field is `high (implementing tier: high)`, names no model, has no exact whole-field carry-forward exception, and the focused suite fails both the named-model corpus check and the stale-exception bijection |

## Handoff

- Source: operator authorization 2026-08-08; `docs/impl-guides/outcome-review-operator-findings-20260807-1235-review-cycle-capability-entry-20260807-1657-impl-guide-20260807-1702-verify-report-20260807-1722.md`
- Scope: `OP-01`
- State: reviewed
- Evidence: the immutable target's `Reasoning tier applied` field; `python3 -m unittest tests.test_report_content_contract.NamedModelInReportsTests` fails on the target before the carry-forward exception exists
- Next: `/impl-guide docs/audits/operator-findings-20260808-2003-immutable-named-model-carry-forward.md low`
