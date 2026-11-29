# Operator decisions — v138 admitted into the 16.12.44 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 09:18:18
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the NOP consumer session `szallas-cr-v5-cycle` on 16.12.43 (v136, G-385, followed up).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `243af32575db3b2f00ba613ca9e0b6d46a01918c`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-387 | Route for `docs/audits/pragmatic-review-report-v138.md#CR-01` | admitted into the 16.12.44 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 4531 tests in 214.0s across 70 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v138.md#CR-01` | landed | coordinator under G-162 (G-387) | landed (G-387): launch-verify's merge and the outcome ordering admit an overlap between collections only when every writer receipt is no-op and the overlap holds only lifecycle paths; every other overlap still refuses | a writer-free lifecycle-only overlap is again refused, or an overlap with writer bytes or product commits is admitted | `243af32575db3b2f00ba613ca9e0b6d46a01918c` | `python3 -m unittest tests.test_wave_driver_routes.WaveDriverRouteTests.test_waves_prepared_before_the_previous_close_merge_only_across_lifecycle_records tests.test_wave_driver_routes.WaveDriverRouteTests.test_launch_outcome_orders_an_overlapping_writer_free_wave_without_a_reversed_gap` from the repository root; the observable is unittest's own result line, an exact structural reading | At `243af32575db3b2f00ba613ca9e0b6d46a01918c^`: `FAILED (errors=2)` (tests absent). At `243af32575db3b2f00ba613ca9e0b6d46a01918c`: `OK` (the P1 commit's targeted gate, `Ran 4531 tests in 214.0s across 70 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v138.md`
- Scope: `docs/audits/pragmatic-review-report-v138.md#CR-01`
- State: `reviewed`
- Evidence: `243af32575db3b2f00ba613ca9e0b6d46a01918c`
- Next: `none`
