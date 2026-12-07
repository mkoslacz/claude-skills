# Measurement repair supplement — debloat rare mechanisms, repair attempt 2

**Guide:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md`
**Feedback:** `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261207-2249.md`

The protected independent verification of round 1 adjudicated IMPL-2's Definition-of-Done reading "Pre-write validation tests unchanged" as a probe defect (`IV-01`). The reading byte-compares fifteen tests of `tests/test_observation_targets.py` with `95affcb3`, but `test_four_kinds_at_once_are_refused_with_one_route` asserts the `NEXT_CORRECT_OBSERVATION … --restore` route that the same card's What to do step 3 removes and step 2 deletes the constant of, so no implementation of the card can print `15 True`. This supplement admits only that reader change, on the same card, in the next ordinary delivery round. The full IV-01 Recommendation is the adopted reading, and the source requirement, `at_target` and every other acceptance conjunct stay unchanged.

## Repair measurement corrections

| Source | Card | Adjudication | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| `docs/audits/operator-findings-20261207-1741-debloat-rare-mechanisms.md#OP-02` | `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815.md#IMPL-2` | `docs/impl-guides/operator-findings-20261207-1741-debloat-rare-mechanisms-impl-guide-20261207-1815-verify-report-20261207-2249.md#IV-01` | `docs/readings/impl2_prewrite_tests.py`, a committed copy of IMPL-2's pre-write-tests-bytes reading that also masks the one committed-route assertion What to do step 3 removes | source requirement; at_target; all other acceptance conjuncts |
