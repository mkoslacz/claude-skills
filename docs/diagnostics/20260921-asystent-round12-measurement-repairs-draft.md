# Asystent round-12 measurement repair supplement — draft

This is a toolkit diagnostic draft, not an active Asystent artifact or permission to execute there.
Before round 13, copy this table into a new minute-stamped supplement in Asystent, review it against
the exact independent IVs below and commit that new file. Do not modify the existing guide or report.

- Guide: `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md`
- Independent feedback: `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md`
- Retained case HEAD: `cb1323550716cba573fb4378d4649e4c8cdec057`
- Original source: `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md`
- Product acceptance, closed IMPL-113, the other five dirty cards and spent cost 12/14 remain unchanged.
- The adopted reading is derived from each complete IV Recommendation, including OP-54's separate
  `recalc=same_source_id` product requirement. This document has no verified outcomes.

## Repair measurement corrections

| Source | Card | Adjudication | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-50` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-112` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md#IV-01` | `acceptance/probes/op_50_work_durability.py::_work_tables` and the `work_tables=1` conjunct of `at_target` | source requirement; at_target; all other acceptance conjuncts |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-54` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-109` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md#IV-02` | `acceptance/probes/op_54_source_text_inert.py::_census` and the `work=+0` conjunct of `at_target` | source requirement; at_target; all other acceptance conjuncts |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-10` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-108` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md#IV-03` | `acceptance/probes/op_10_occurrence_shape.py`, the `resolved_title` branch (`if run.exit_code != 0 or not isinstance(title, str) or not title.strip()`) | source requirement; at_target; all other acceptance conjuncts |
