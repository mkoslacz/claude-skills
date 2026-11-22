# Operator decisions — v103 CR-01 and v104 CR-01 admitted into 16.12.26, repaired inline and closed landed

**Generated:** 2026-11-23 00:15:43
**Source:** the standing operator instructions G-162 and G-175, applied by the coordinator on the Szallas review-fixes session's report (v103) and on the cpto_playbook report Mateusz relayed in this session's chat on 2026-11-22 (v104); for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `170e96493ff2170c76bf7aa15ce635452657b7fa`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-278 | Route for `docs/audits/pragmatic-review-report-v103.md#CR-01` | admitted into 16.12.26, repaired inline (inside the bound: `outcome-review/SKILL.md` +3/−3 byte-neutral plus one adds-only test) and closed `landed` | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |
| G-279 | Route for `docs/audits/pragmatic-review-report-v104.md#CR-01` | admitted into 16.12.26, repaired inline (inside the bound: `tools/round_evidence.py` +3/−0 plus one adds-only test) and closed `landed` | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v103.md#CR-01` | landed | coordinator under G-162 (G-278) | landed (G-278): at closing, `outcome-review` re-reads only the `landed` row of a target-lineage finding or of the root's own inline repair and excludes any other as outside the cycle's lineage; the reader is unchanged; `tests.test_round_close_outcome_resume.LandedOutsideLineageClosingTests.test_the_skill_excludes_that_row_at_closing` pins the sentence | a closing outcome again re-reads a landed row outside the target lineage | `b3e8ccba2b94be849d45bd4b8e4db2ec980b467f` | `python3 -m unittest tests.test_round_close_outcome_resume.LandedOutsideLineageClosingTests.test_the_skill_excludes_that_row_at_closing` from the repository root; the observable is unittest's own result line, an exact structural reading | At `b3e8ccba2b94be849d45bd4b8e4db2ec980b467f^`: `FAILED (errors=1)` (the test is absent). At `b3e8ccba2b94be849d45bd4b8e4db2ec980b467f`: `OK` (the inline commit's targeted gate, `Ran 222 tests in 26.372s`) |
| `docs/audits/pragmatic-review-report-v104.md#CR-01` | landed | coordinator under G-162 (G-279) | landed (G-279): capture counts a native Codex writer with child rollouts as one terminal writer, the root's row found through `launch_coordinates`' `no_history_run_id`, the children kept as provenance; `tests.test_round_evidence.RoundEvidenceTests.test_a_delegating_codex_writer_is_one_terminal_writer_with_child_provenance` captures records with 0, 3 and 2 children | capture again refuses a completed writer that spawned sub-agents | `170e96493ff2170c76bf7aa15ce635452657b7fa` | `python3 -m unittest tests.test_round_evidence.RoundEvidenceTests.test_a_delegating_codex_writer_is_one_terminal_writer_with_child_provenance` from the repository root; the observable is unittest's own result line, an exact structural reading | At `170e96493ff2170c76bf7aa15ce635452657b7fa^`: `FAILED (errors=1)` (the test is absent). At `170e96493ff2170c76bf7aa15ce635452657b7fa`: `OK` (the inline commit's targeted gate, `Ran 4470 tests in 2753.5s across 74 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v103.md`, `docs/audits/pragmatic-review-report-v104.md`
- Scope: `docs/audits/pragmatic-review-report-v103.md#CR-01`, `docs/audits/pragmatic-review-report-v104.md#CR-01`
- State: `reviewed`
- Evidence: `b3e8ccba2b94be849d45bd4b8e4db2ec980b467f`, `170e96493ff2170c76bf7aa15ce635452657b7fa`
- Next: `none`
