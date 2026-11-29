# Operator decisions — v149 admitted into the 16.12.51 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 21:12:22
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the travelio-creative security-cycle session at 16.12.50 and reproduced by v149 on a synthetic layout-new repository; v149 question 1 (route) is answered by G-162.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `2403c9e98ad2a0bb8a148686436723bc17bf31b1`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-401 | Route for `docs/audits/pragmatic-review-report-v149.md#CR-01` | admitted into the 16.12.51 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 4666 tests in 234.3s across 77 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-401-Q2 | v149 open question 2: collapse the four remaining duplicate resolvers onto artifact_file/_blob_at, or keep them? | keep for now — coordinator default in continuous mode, recorded for Mateusz's review; each is correct today (v149 Priced and kept), and a collapse is a separate subtraction candidate, not part of this repair | no change to the four resolvers | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v149.md#CR-01` | landed | coordinator under G-162 (G-401) | landed (G-401): all six sites resolve the physical artifact through its root; a census refuses a new site opening a lifecycle identity as a path, and layout-new regressions pin each gate route | a reader again opens a folded or other-root lifecycle ref as a physical path, or a layout-new repository fails a staged gate the legacy layout passes | `2403c9e98ad2a0bb8a148686436723bc17bf31b1` | `python3 -m unittest tests.test_falsifiable_card_contract.StagedFindingClassTests.test_a_new_layout_target_opens_every_cited_artifact_under_its_root tests.test_falsifiable_card_contract.StagedFindingClassTests.test_a_new_layout_target_still_refuses_a_cited_artifact_it_lacks tests.test_source_field_census.PhysicalOpenCensusTests tests.test_source_field_census.TargetIVReplanFirstPassTests.test_an_alias_source_resolves_the_physical_first_pass_feedback tests.test_measurement_corrections.MeasurementCorrectionTests.test_a_moved_artifact_root_still_reads_every_cited_artifact` from the repository root; the observable is unittest's own result line, an exact structural reading | At `2403c9e98ad2a0bb8a148686436723bc17bf31b1^`: `FAILED (errors=5)` (tests absent). At `2403c9e98ad2a0bb8a148686436723bc17bf31b1`: `OK` (the P1 commit's targeted gate, `Ran 4666 tests in 234.3s across 77 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v149.md`
- Scope: `docs/audits/pragmatic-review-report-v149.md#CR-01`
- State: `reviewed`
- Evidence: `2403c9e98ad2a0bb8a148686436723bc17bf31b1`
- Next: `none`
