# Operator findings — current immutable named-model carry-forward

**Generated:** 2026-08-08 23:10:21 +0200
**Source:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`
**Target:** `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-impl-report-20260808-2233.md`

## Findings

| ID | Severity | Area | Finding |
|---|---|---|---|
| OP-01 | medium | lifecycle report-content guard | The target is a committed post-rule implementation report. Its complete `Reasoning tier applied` field resolves the workstream tier but names no runtime model. The report is immutable and must not be rewritten. Carry this one byte-exact field forward through a distinct, canonical field exception, while preserving the prospective guard that rejects every other unrecorded unnamed-model field. This OP is the canonical provenance required by the exact exception; it is transitive evidence for its parent `IV-01`, not an independent review root. |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/operator-findings-20260808-2310-current-immutable-named-model-carry-forward.md#OP-01` | The post-rule named-model contract accepts only the exact immutable field in the target when its exception names this canonical OP, while a shortened, broadened, stale, foreign, or unrecorded unnamed-model field remains a failure. | `python3 -m unittest tests.test_report_content_contract.NamedModelInReportsTests` | 2 failures: the exact target field names no model and no exact `TIER_FIELD_EXCEPTIONS` entry carries it forward. |

## Handoff

- Source: `docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md#IV-01`
- Scope: OP-01
- State: reviewed
- Evidence: exact immutable target field; `python3 -m unittest tests.test_report_content_contract.NamedModelInReportsTests` — 2 failures at admission
- Next: `/impl-guide docs/impl-guides/operator-findings-20260808-2137-delivery-round-attempt-semantics-impl-guide-20260808-2137-verify-report-20260808-2200-impl-guide-20260808-2208-verify-report-20260808-2247.md low`
