# Measurement repair supplement — pragmatic review v166, repair attempt 2

**Guide:** `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310.md`
**Feedback:** `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310-verify-report-20261205-0820.md`

The protected independent verification of round 1 adjudicated IMPL-12's host-reader Definition-of-Done reading as a probe defect (`IV-01`). The reading runs `tests.test_wave_driver_2` before `tests.test_launch_outcome_routes` in one process, where `LaunchOutcomeTests` binds to `None`; the same pair fails identically at `99ecffea`, before any card of this guide, so no product change can pass the reading as written. This supplement admits only that reader change, on the same card, in the next ordinary delivery round. The full IV-01 Recommendation is the adopted reading, and the source requirement, at_target and every other acceptance conjunct stay unchanged.

## Repair measurement corrections

| Source | Card | Adjudication | Reader scope | Preserved acceptance |
|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v166.md#CR-11` | `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310.md#IMPL-12` | `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310-verify-report-20261205-0820.md#IV-01` | `docs/impl-guides/pragmatic-review-report-v166-impl-guide-20261204-2310.md` IMPL-12 Definition of Done bullet The host reader | source requirement; at_target; all other acceptance conjuncts |
