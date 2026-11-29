# Operator decisions — v137 admitted into the 16.12.43 release, repaired through the P1 route and closed landed

**Generated:** 2026-11-29 06:54:11
**Source:** the standing G-162 (a toolkit defect gets a pragmatic review, admission and a release) and Mateusz's continuous mode; coordinator defaults for Mateusz's review (route P1). Found by the v136 reviewer's PATH tripwire, which logged 'claude called -p --model claude-haiku-5-5 --max-turns 1 Reply with OK.' from a stub-toolkit close-round test.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `9280ecea48eaeb18a3a66c5ec71c1cdfbb52554b`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-386 | Route for `docs/audits/pragmatic-review-report-v137.md#CR-01` | admitted into the 16.12.43 release; outside `inline_repair_bound`, so the findings land through the P1 clause of `references/inline-repair.md` in one commit (`--commit-index --targeted-gate`, `Ran 5352 tests in 231.4s across 96 modules (0 failed)`) and close `landed` | the commit below and its `landed` rows | coordinator under G-162 and G-175 | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v137.md#CR-01` | landed | coordinator under G-162 (G-386) | landed (G-386): no test process can start a host claude or codex outside a declared native probe, and a model refresh in the suite reads no host catalogue and never waits for it | a test again reaches a real claude or codex, or reads the host model catalogue | `9280ecea48eaeb18a3a66c5ec71c1cdfbb52554b` | `python3 -m unittest tests.test_suite_entrypoint_contract.SuiteAgentCLIGuardTests` from the repository root; the observable is unittest's own result line, an exact structural reading | At `9280ecea48eaeb18a3a66c5ec71c1cdfbb52554b^`: `FAILED (errors=1)` (tests absent). At `9280ecea48eaeb18a3a66c5ec71c1cdfbb52554b`: `OK` (the P1 commit's targeted gate, `Ran 5352 tests in 231.4s across 96 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v137.md`
- Scope: `docs/audits/pragmatic-review-report-v137.md#CR-01`
- State: `reviewed`
- Evidence: `9280ecea48eaeb18a3a66c5ec71c1cdfbb52554b`
- Next: `none`
