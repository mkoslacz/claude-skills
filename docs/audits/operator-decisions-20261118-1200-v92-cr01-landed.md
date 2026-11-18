# Operator decisions — v92 CR-01 admitted into 16.12.18, repaired inline and closed landed

**Generated:** 2026-11-18 12:00:00
**Source:** the standing operator instructions G-162 (every consumer-session report is judged by pragmatic review and admitted to the next version) and G-175, applied by the coordinator on the Flutter NOP orchestrator's 16.12.17 report; for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `429b405bd2cf5b9011bd2342b634e4c443a3f09c`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-257 | Route for `docs/audits/pragmatic-review-report-v92.md#CR-01` | admitted into 16.12.18, repaired inline (inside the bound: +3 in one file plus one adds-only test) and closed `landed`; the consumer's recovery does not wait for it (it runs on 16.12.17 through `wave_driver.py close`) | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v92.md#CR-01` | landed | coordinator under G-162 (G-257) | landed (G-257): `close_round` drops the agents named by `--capture` from its writer-step plan, so a prepared agent that was never launched, whose card the caller captured through the unadmitted-writer act, closes through `close-round --final`; `DeliveryFlowE2ETests.test_an_agent_the_caller_captured_runs_no_writer_step_in_close_round` drives the real prepare, capture and close-round | close-round again plans a writer step for an agent the caller captured | `429b405bd2cf5b9011bd2342b634e4c443a3f09c` | `python3 -m unittest tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_an_agent_the_caller_captured_runs_no_writer_step_in_close_round` from the repository root; the observable is unittest's own result line, an exact structural reading | At `429b405bd2cf5b9011bd2342b634e4c443a3f09c^`: `FAILED (errors=1)` (the test is absent). At `429b405bd2cf5b9011bd2342b634e4c443a3f09c`: `OK` (the inline commit's targeted gate, `Ran 4573 tests in 3503.8s across 78 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v92.md`
- Scope: `docs/audits/pragmatic-review-report-v92.md#CR-01`
- State: `reviewed`
- Evidence: `429b405bd2cf5b9011bd2342b634e4c443a3f09c`
- Next: `none`
