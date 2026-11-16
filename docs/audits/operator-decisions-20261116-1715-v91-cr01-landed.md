# Operator decisions — v91 CR-01 admitted into 16.12.17, repaired inline and closed landed

**Generated:** 2026-11-16 17:15:00
**Source:** the standing operator instructions G-162 (every consumer-session report is judged by pragmatic review and admitted to the next version) and G-175, applied by the coordinator on the Flutter NOP parity orchestrator's 16.12.16 report; for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `0b6930f30f4094cfc02d7543234fbec4fc100ff4`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-256 | Route for `docs/audits/pragmatic-review-report-v91.md#CR-01`, which blocks a consumer's wave (run fu2-w1) with no recovery on 16.12.16 | admitted into 16.12.17, repaired inline (inside the bound: +3/-1 in one file plus one adds-only test) and closed `landed`; released at once so the consumer can run the v91 recovery | the commit below and its `landed` row | coordinator under G-162 and G-175; for Mateusz's review | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v91.md#CR-01` | landed | coordinator under G-162 (G-256) | landed (G-256): `round_evidence.py` collect skips the (writer, path) pairs the integration owner adopted when counting claims, so an adopted path another agent owns closes the wave; owned-path overlaps still refuse; `DeliveryFlowE2ETests.test_an_adopted_path_another_agent_owns_closes_the_wave` drives the real prepare and close-round | collect again refuses an adopted path as an ownership overlap | `0b6930f30f4094cfc02d7543234fbec4fc100ff4` | `python3 -m unittest tests.test_delivery_flow_e2e.DeliveryFlowE2ETests.test_an_adopted_path_another_agent_owns_closes_the_wave` from the repository root; the observable is unittest's own result line, an exact structural reading | At `0b6930f30f4094cfc02d7543234fbec4fc100ff4^`: `FAILED (errors=1)` (the test is absent). At `0b6930f30f4094cfc02d7543234fbec4fc100ff4`: `OK` (the inline commit's targeted gate, `Ran 4475 tests in 3009.3s across 77 modules (0 failed)`) |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v91.md`
- Scope: `docs/audits/pragmatic-review-report-v91.md#CR-01`
- State: `reviewed`
- Evidence: `0b6930f30f4094cfc02d7543234fbec4fc100ff4`
- Next: `none`
