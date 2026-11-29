# Operator decisions — v132 admitted into the 16.12.38 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 02:13:56
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Reported by the NOP consumer session `szallas-cr-v5-cycle` on 16.12.38 (v127's repair, G-376, followed up).
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `640856f5c8ac04c7355e6e867eaf6032779f237d`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-381 | Route for `docs/audits/pragmatic-review-report-v132.md#CR-01`, `docs/audits/pragmatic-review-report-v132.md#CR-02` | admitted into the 16.12.38 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 4440 tests in 209.8s across 71 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v132.md#CR-01` | landed | coordinator under G-162 (G-381) | landed (G-381): the terminal derives inter-round gaps without reading its own guide at older commits, so a range before a target-IV replan guide existed is derived; a gap that names a guide still reads it | a multi-guide terminal again refuses a range before its replan guide existed | `640856f5c8ac04c7355e6e867eaf6032779f237d` | `python3 -m unittest tests.test_terminal_owner_2.ReplanChainTerminalGapTests.test_a_range_before_the_replan_guide_exists_is_derived tests.test_round_evidence.RoundEvidenceTests.test_a_gap_collection_naming_no_guide_reads_no_plan` from the repository root; the observable is unittest's own result line, an exact structural reading | At `640856f5c8ac04c7355e6e867eaf6032779f237d^`: `FAILED (errors=2)` (tests absent). At `640856f5c8ac04c7355e6e867eaf6032779f237d`: `OK` (the P1 commit's targeted gate, `Ran 4440 tests in 209.8s across 71 modules (0 failed)`) |
| `docs/audits/pragmatic-review-report-v132.md#CR-02` | landed | coordinator under G-162 (G-381) | landed (G-381): a refused terminal launch or gap capture leaves no gap directory or capture file, so a rerun of the same context or gap command does not trip on residue | a refused run again leaves residue a rerun trips on | `640856f5c8ac04c7355e6e867eaf6032779f237d` | `python3 -m unittest tests.test_terminal_owner_2.MultiRoundTerminalCollectionTests.test_a_gap_refused_after_its_capture_leaves_no_residue tests.test_round_evidence.RoundEvidenceTests.test_gap_cli_refusal_leaves_nothing_its_rerun_trips_on` from the repository root; the observable is unittest's own result line, an exact structural reading | At `640856f5c8ac04c7355e6e867eaf6032779f237d^`: `FAILED (errors=2)` (tests absent). At `640856f5c8ac04c7355e6e867eaf6032779f237d`: `OK` (the P1 commit's targeted gate, `Ran 4440 tests in 209.8s across 71 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v132.md`
- Scope: `docs/audits/pragmatic-review-report-v132.md#CR-01`, `docs/audits/pragmatic-review-report-v132.md#CR-02`
- State: `reviewed`
- Evidence: `640856f5c8ac04c7355e6e867eaf6032779f237d`
- Next: `none`
