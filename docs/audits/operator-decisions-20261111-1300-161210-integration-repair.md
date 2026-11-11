# Operator decisions — 16.12.10: an integration repair of IMPL-2's test file after the repair budget was spent

**Generated:** 2026-11-11 13:00:00
**Source:** Mateusz's answer in this session's chat on 2026-11-11 through AskUserQuestion, quoted verbatim: "Integration repair (Recommended)" — "I fix the 2 lines myself as an integration repair of the round (like the v73 shards), declared via --integration-path and disclosed in the report. No production code changes. Then the full gate again (~80 min)."
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `1e2927be99863a84928b05c6958cebc49292c9d1`

## Context

Round 1 of `docs/impl-guides/pragmatic-review-report-v75-impl-guide-20261111-0838.md` failed its first final close (run `c25-161210-w1`) on `tests.test_round_close.MechanicalReportDraftTests.test_dry_correction_runs_zero_publish_or_semantic_launch_steps`. The repair run `c25-161210-w1b` (IMPL-2, repair cycle 1) fixed it, and its final close then failed on `tests.test_round_evidence.ReceiptRoleCensusTests.test_every_live_report_reader_runs_staged_or_names_why_it_cannot_move`: two tests that repair writer added to `tests/test_measurement_corrections.py` passed `Path(".")` to `round_close.verification_measurement_errors`. A second repair run was refused: "INNER_REDISPATCH BLOCKED: extra cycle 2 exceeds 1/1 spent". The integration owner replaced `Path(".")` with a temporary root in those two tests (commit `1e2927be99863a84928b05c6958cebc49292c9d1`, targeted gate `Ran 215 tests in 64.2s across 4 modules (0 failed)`); no assertion and no production line changed.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-216 | Route for the census failure in IMPL-2's test file after the inner redispatch budget was spent | an integration repair by the orchestrator, declared to the rerun `close-round 1 c25-161210-w1b --final` with `--integration-path tests/test_measurement_corrections.py` and its `--integration-repair` reason, and disclosed in the implementation report | The one commit named above; no budget amendment | Mateusz ("Integration repair (Recommended)", 2026-11-11) | approved |

## Handoff
- Source: `Mateusz's answer of 2026-11-11 in this session's chat`
- Scope: none — this register decides no finding
- State: `reviewed`
- Evidence: `1e2927be99863a84928b05c6958cebc49292c9d1`
- Next: `python3 tools/wave_driver.py close-round 1 c25-161210-w1b --final` with the integration path
