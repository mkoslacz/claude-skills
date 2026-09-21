# Measurement repair supplement — I1-alpha delivery round 13

This supplement admits only the three independently adjudicated reader repairs below for the
same-guide dirty repair of attempt 13. It is not a guide, a card, a verdict or a scope change.
The guide and the verification report stay byte-unchanged; each row carries the exact IV
Location cell as its reader scope, and the adopted reading is that IV's entire Recommendation.

- Guide: `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md`
- Independent feedback: `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md`
- Verified head of that feedback: `f2fab63f7b7bb4d7c6df12c88a60ac579e281c42`
- Original source: `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md`

Every other acceptance conjunct stays byte-identical, including `at_target`. OP-54's
`recalc=exit4` remains a product failure against `recalc=same_source_id` and is repaired as
product work on IMPL-109. IV-04 is an ordinary test correction inside IMPL-112 and is not a
probe grant. IMPL-113 stays verified; spent cost 12 of the approved bound 14 is unchanged.

## Repair measurement corrections

| Source | Card | Adjudication | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-50` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-112` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md#IV-01` | `acceptance/probes/op_50_work_durability.py::_work_tables` and the `work_tables=1` conjunct of `at_target` | source requirement; at_target; all other acceptance conjuncts |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-54` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-109` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md#IV-02` | `acceptance/probes/op_54_source_text_inert.py::_census` and the `work=+0` conjunct of `at_target` | source requirement; at_target; all other acceptance conjuncts |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-10` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-108` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-0506.md#IV-03` | `acceptance/probes/op_10_occurrence_shape.py`, the `resolved_title` branch (`if run.exit_code != 0 or not isinstance(title, str) or not title.strip()`) | source requirement; at_target; all other acceptance conjuncts |
