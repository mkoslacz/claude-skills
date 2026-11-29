# Operator decisions — v143 admitted into the 16.12.47 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 11:11:53
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Found by the coordinator in the 16.12.46 release gate (second recorded red; code-review v16 run 1 was the first).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `c1fa0f1858b04294f5d88e7eabcf83f6b805ec3d`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-394 | Route for `docs/audits/pragmatic-review-report-v143.md#CR-01` | admitted into the 16.12.47 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 1312 tests in 146.4s across 21 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v143.md#CR-01` | landed | coordinator under G-162 (G-394) | landed (G-394): the unadmitted-recovery fixture repository starts no automatic maintenance, so its count-objects comparison measures only the capture's own writes | a count-objects comparison in that fixture again flips without the capture writing an object | `c1fa0f1858b04294f5d88e7eabcf83f6b805ec3d` | `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_the_unadmitted_fixture_repository_starts_no_automatic_maintenance` from the repository root; the observable is unittest's own result line, an exact structural reading | At `c1fa0f1858b04294f5d88e7eabcf83f6b805ec3d^`: `FAILED (errors=1)` (tests absent). At `c1fa0f1858b04294f5d88e7eabcf83f6b805ec3d`: `OK` (the P1 commit's targeted gate, `Ran 1312 tests in 146.4s across 21 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v143.md`
- Scope: `docs/audits/pragmatic-review-report-v143.md#CR-01`
- State: `reviewed`
- Evidence: `c1fa0f1858b04294f5d88e7eabcf83f6b805ec3d`
- Next: `none`
