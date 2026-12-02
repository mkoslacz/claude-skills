# Operator decisions — v161 admitted into the 16.12.61 release, repaired through the P1 route and closed landed

**Generated:** 2026-12-02 01:39:57
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the consumer session abdiag-readout-fixes (toolkit 16.12.60), whose measurement-repair round cannot finish; reproduced by v161 on synthetic repositories in both layouts.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-hotfix-16161`, branch `claude/hotfix-16161-v161` (hotfix from main 89ea8e6f, 16.12.60), head `30fc1b97feff7a02771d1038b68fad97eda72a1a`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-430 | Route for `docs/audits/pragmatic-review-report-v161.md#CR-01` | admitted into the 16.12.61 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 6327 tests in 621.8s across 157 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |
| G-430-Q1 | v161: route? | P1 under G-162 and G-426 blocker mode, as the 16.12.61 hotfix from main 89ea8e6f, because abdiag's repair round cannot finish; the delivery branch's G-423 cycle moves to 16.12.62 | this hotfix | coordinator under continuous mode, for Mateusz's review | approved |
| G-430-Q2 | v161 open question: inner_redispatch.admit accepts a free planned/0 dispatch of the same wave and owner after a spent repair/1, against execution-cost-controls.md ('A repeated planned wave/owner is a repair, never another free planned wave') | queued with G-425 (admission-parity family), not in this hotfix; the consumer is told not to use it | none | coordinator under continuous mode, for Mateusz's review | approved |
| G-430-Q3 | the consumer keeps its writer's code change across the reset only through a decisions line in the new prepare | that is the consumer operator's gate answer (Mateusz for abdiag); the toolkit only names the route | none | coordinator under continuous mode, for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v161.md#CR-01` | landed | coordinator under G-162 (G-430) | landed (G-430): every point a measurement-repair scope passes names a reader inside a lifecycle artifact and admits it to no writer; the IV's adopted Recommendation is the correction the verifier applies | a writer scope again contains a committed lifecycle artifact, or a repair round with an in-artifact reader cannot finish | `30fc1b97feff7a02771d1038b68fad97eda72a1a` | `python3 -m unittest tests.test_measurement_corrections.InArtifactReaderRepairTests tests.test_in_artifact_reader_e2e` from the repository root; the observable is unittest's own result line, an exact structural reading | At `30fc1b97feff7a02771d1038b68fad97eda72a1a^`: `FAILED (errors=2)` (tests absent). At `30fc1b97feff7a02771d1038b68fad97eda72a1a`: `OK` (the P1 commit's targeted gate, `Ran 6327 tests in 621.8s across 157 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v161.md`
- Scope: `docs/audits/pragmatic-review-report-v161.md#CR-01`
- State: `reviewed`
- Evidence: `30fc1b97feff7a02771d1038b68fad97eda72a1a`
- Next: `none`
