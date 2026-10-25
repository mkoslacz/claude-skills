# Operator decisions — 16.7.0: the effect finding root 1 OP-03's lost reading emitted

**Generated:** 2026-10-25 20:10:00
**Source:** G-68 (`docs/audits/operator-decisions-20261023-1905-c17-cycle-delegation-and-lost-readings.md`), approved under Mateusz's standing instruction "nie pytaj tylko działaj"; `docs/audits/outcome-review-operator-findings-20261023-1707-e2e-delivery-flow-gate-20261025-1958.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `cdaac682d9dd846f2169744f9664e8fc867c1207`

## Context

The closing outcome of root 1 (`docs/audits/operator-findings-20261023-1707-e2e-delivery-flow-gate.md`) measured OP-01, OP-02 and OP-04 `achieved` and emitted `EFF-01` (`not read`) for OP-03: its published reading reads 16.6.0 close-round captures the evidence-root deletion destroyed, exactly as G-68 recorded before planning. G-68 fixed the route: IMPL-7 carries a fixture regression of both arms and the coordinator proposes the decision row that closes the effect finding, citing it. IMPL-7 is independently verified (`docs/impl-guides/operator-findings-20261023-1707-e2e-delivery-flow-gate-impl-guide-20261023-2135-verify-report-20261024-2150.md`), and this cycle's own closing `wave_driver.py launch-outcome` for root 1, with `--ledger` and no `--capture`, completed all ten steps (`/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/launch-outcome-r1.json`). Readings: `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/c17-e2e-20261023/landed-out/eff01-*.txt`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-96 | Close `EFF-01` of root 1's closing outcome under G-68? | yes, `landed` | The row below; root 1 is not edited and no 16.6.0 record is restored or fabricated. | Mateusz (G-68; standing instruction) | approved |

## Finding decisions
| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/outcome-review-operator-findings-20261023-1707-e2e-delivery-flow-gate-20261025-1958.md#EFF-01` | landed | Mateusz (G-68) | landed (G-68): OP-03's published reading lost its 16.6.0 inputs to the 2026-10-23 evidence-root deletion, so no implementation could print its after-value; the effect is read by IMPL-7's fixture regression of both arms (a multi-wave, multi-run round whose writers were cherry-picked after a later wave's integration, against the real `round_evidence.py collect`), and this cycle's own closing `launch-outcome --ledger` with no `--capture` reached `status=ok` on all ten steps (BC-2) | the reading fails again, or this cycle's next closing `launch-outcome` with no `--capture` refuses at `collect` | `f4e3dd2b59a9946e907f5d1a768ace2f08df2533` | `python3 -m unittest tests.test_launch_outcome_routes.LaunchOutcomeRouteTests.test_launch_outcome_derives_multirun_wave_captures_after_replayed_writers` | `Ran 1 test … OK` at `f4e3dd2b59a9946e907f5d1a768ace2f08df2533` and at `cdaac682d9dd846f2169744f9664e8fc867c1207`; control at the guide base `50686448`: `FAILED (errors=1)`; production: `launch-outcome-r1.json` `status=ok failed_step=None` |

## Handoff
- Source: `operator instruction in session, 2026-10-23`
- Scope: `docs/audits/outcome-review-operator-findings-20261023-1707-e2e-delivery-flow-gate-20261025-1958.md#EFF-01`
- State: `reviewed`
- Evidence: `f4e3dd2b59a9946e907f5d1a768ace2f08df2533`; `cdaac682d9dd846f2169744f9664e8fc867c1207`
- Next: `round_close.py observe` for the closing observation, then `round_close.py resume --outcome`
