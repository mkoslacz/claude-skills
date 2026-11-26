# Operator decisions — v110 CR-01 and CR-02 repaired inline and closed landed

**Generated:** 2026-11-26 20:43:07
**Source:** the standing operator instructions G-162 and G-175, applied by the coordinator on the consumer session cr-v4-cycle's report on 16.12.28; for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `15b73e1249673218b0ac193aff70d427c44df584`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-308 | Route for `docs/audits/pragmatic-review-report-v110.md#CR-01` and `docs/audits/pragmatic-review-report-v110.md#CR-02` | two inline repairs (each one source file within 3/3 lines plus adds-only test methods in `tests/test_round_close.py`) into the next release | the two commits below and their `landed` rows | coordinator under G-162; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v110.md#CR-01` | landed | coordinator under G-162 (G-308) | landed (G-308): `round_close._python()` returns `sys.executable` unresolved | a toolkit child again starts outside the caller's venv | `bafda534ebe7323fd3fa393d066119ef38dce9a9` | From the repository root run `python3 -m unittest tests.test_round_close.VirtualEnvironmentChildTests.test_integrate_captures_through_the_venv_interpreter` — an exact structural reading: unittest's own result line | At `bafda534ebe7323fd3fa393d066119ef38dce9a9^`: `FAILED (errors=1)`. At `bafda534ebe7323fd3fa393d066119ef38dce9a9`: `OK` |
| `docs/audits/pragmatic-review-report-v110.md#CR-02` | landed | coordinator under G-162 (G-308) | landed (G-308): `codex_wave`'s client argv and `_run_tool` pass `sys.executable` unresolved | a toolkit child again starts outside the caller's venv | `15b73e1249673218b0ac193aff70d427c44df584` | From the repository root run `python3 -m unittest tests.test_round_close.VirtualEnvironmentChildTests.test_a_codex_wave_gate_runs_in_the_venv_interpreter` — an exact structural reading: unittest's own result line | At `15b73e1249673218b0ac193aff70d427c44df584^`: `FAILED (errors=1)`. At `15b73e1249673218b0ac193aff70d427c44df584`: `OK` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v110.md`
- Scope: `docs/audits/pragmatic-review-report-v110.md#CR-01`, `docs/audits/pragmatic-review-report-v110.md#CR-02`
- State: `reviewed`
- Evidence: `15b73e1249673218b0ac193aff70d427c44df584`
- Next: `none`
