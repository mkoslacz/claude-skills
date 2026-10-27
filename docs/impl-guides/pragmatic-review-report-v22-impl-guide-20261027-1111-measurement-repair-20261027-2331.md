# Measurement repair supplement — pragmatic review v22, repair attempt 2

**Guide:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md`
**Feedback:** `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md`

The protected independent verification of round 1 adjudicated IMPL-17's census reading as a probe defect (`IV-01`). It leaves out the one exclusion the card's own census test declares, so `disagreeing copies: 0` is unattainable. This supplement admits only that reader change, on the same card, in the next ordinary delivery round. The full IV-01 Recommendation is the adopted reading, and the source requirement, at_target and every other acceptance conjunct stay unchanged.

## Repair measurement corrections

| Source | Card | Adjudication | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v22.md#CR-17` | `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111.md#IMPL-17` | `docs/impl-guides/pragmatic-review-report-v22-impl-guide-20261027-1111-verify-report-20261027-2257.md#IV-01` | `docs/readings/cr17_census.py`, a committed copy of CR-17's census reading that leaves out the one exclusion `tests/test_finding_prefix_census.py` declares | source requirement; at_target; all other acceptance conjuncts |
