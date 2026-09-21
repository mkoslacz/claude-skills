# Measurement repair supplement — I1-alpha delivery round 14

This supplement admits only the two independently adjudicated reader repairs below, for the
same-guide dirty repair of attempt 14. It is not a guide, a card, a verdict or a scope change.
The guide and both verification reports stay byte-unchanged. Each row carries the exact IV
Location cell as its reader scope, and its adopted reading is that IV's entire Recommendation.

- Guide: `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md`
- Independent feedback: `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-1759.md`
- Verified head of that feedback: `e7e85b13734ca8a60fbcfa0068afe2611978aa43`
- Original source: `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md`

1759 also adjudicates `Probe defect` IV-07 (OP-27), IV-08 (OP-31), IV-09 (OP-33), IV-10 (OP-35),
IV-11 (OP-76) and IV-12 (OP-50). None of them is admitted here. `round_evidence.py
measurement-repair` refuses each one with "measurement repair source is not the adjudicated
requirement", because none of their Problem cells names its finding first. This supplement does
not work around that refusal. Those probes stay unchanged, and their findings stay open.
IV-01..IV-03 were checked in 1759 and need no further reader change. IV-04 and IV-13 are ordinary
test work on IMPL-112. Every other acceptance conjunct, including `at_target`, stays
byte-identical. IMPL-113 stays verified. Spent cost is 13 of the approved bound 14.

## Repair measurement corrections

| Source | Card | Adjudication | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-20` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-109` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-1759.md#IV-05` | `acceptance/probes/op_20_evidence_offsets.py::measure` and `::_parts` | source requirement; at_target; all other acceptance conjuncts |
| `docs/plumbrule/audits/operator-findings-20260916-2205-i1-alpha.md#OP-56` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531.md#IMPL-109` | `docs/plumbrule/impl-guides/i1-alpha-recovery-impl-guide-20260920-1531-verify-report-20260921-1759.md#IV-06` | `acceptance/probes/op_56_context_knowledge.py::measure` (the captured note) and the `time` conjunct of `at_target` | source requirement; at_target; all other acceptance conjuncts |
