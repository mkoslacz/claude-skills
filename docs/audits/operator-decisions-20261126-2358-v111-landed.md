# Operator decisions — v111 CR-01 and CR-02 repaired inline and closed landed

**Generated:** 2026-11-26 23:58:58
**Source:** Mateusz's answer "D1-B" in this session on 2026-11-26 (fix the toolkit, then recover wave c30-gu-w1 with the fixed rebind), under the standing G-162 and G-175; continuous mode from "ide spac wiec pracuj w trybie ciaglym"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `e239e0e5b4a72cdf42d72f082b06b2651d0eb956`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-319 | How is the delivered but wrapper-failed wave c30-gu-w1 recovered, and how does its fix land? | "D1-B": the reviewed `rebind` ran from the v111 review clone before close (a fix commit inside the wave would fail collect's ownership check); after the round's verification, two inline repairs (each one source file within 3/3 lines plus adds-only tests) | the two commits below and their `landed` rows | Mateusz ("D1-B"); placement by the coordinator per the report | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v111.md#CR-01` | landed | Mateusz (G-319, "D1-B") | landed (G-319): `rebind` admits a binding-stage `ModuleNotFoundError`; other classes stay refused | a delivered executor is again lost to a refused rebind | `edca15cc3adb22024db8d12f7c4b84fcb5e954d9` | From the repository root run `python3 -m unittest tests.test_workflow_codex.WorkflowCodexTests.test_rebind_admits_a_binding_stage_missing_module` — an exact structural reading: unittest's own result line | At `edca15cc3adb22024db8d12f7c4b84fcb5e954d9^`: `FAILED (errors=1)`. At `edca15cc3adb22024db8d12f7c4b84fcb5e954d9`: `OK` |
| `docs/audits/pragmatic-review-report-v111.md#CR-02` | landed | Mateusz (G-319, "D1-B") | landed (G-319): `run()` imports the binding dependency before the exec | a missing binding dependency again surfaces only after a paid exec | `e239e0e5b4a72cdf42d72f082b06b2651d0eb956` | From the repository root run `python3 -m unittest tests.test_workflow_codex.WorkflowCodexTests.test_a_missing_binding_dependency_refuses_before_the_exec` — an exact structural reading: unittest's own result line | At `e239e0e5b4a72cdf42d72f082b06b2651d0eb956^`: `FAILED (errors=1)`. At `e239e0e5b4a72cdf42d72f082b06b2651d0eb956`: `OK` |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v111.md`
- Scope: `docs/audits/pragmatic-review-report-v111.md#CR-01`, `docs/audits/pragmatic-review-report-v111.md#CR-02`
- State: `reviewed`
- Evidence: `e239e0e5b4a72cdf42d72f082b06b2651d0eb956`
- Next: `none`
