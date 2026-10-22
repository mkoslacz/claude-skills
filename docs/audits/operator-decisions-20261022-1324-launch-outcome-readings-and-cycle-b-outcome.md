# Operator decisions — 16.6.0 wave 1: the launch-outcome readings and cycle B's closing outcome

**Generated:** 2026-10-22 13:24:30
**Source:** operator instruction in session, 2026-10-22 — Mateusz's standing instruction "nie pytaj tylko działaj" (take the recommended option at every gate and record it) and "Bez efektu produkcyjnego nie ma zmiany", with the mandate quoted in `docs/audits/operator-decisions-20261022-0817-cycle-delegation-and-pipeline-findings.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `d1d1f2bd50a86a4c8389d74aad6cf63628a96baf`

## Context

Wave 1 of `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md` (run `c16-w1`) delivered `IMPL-1` and `IMPL-2`, but the executor declared both failed and the close refused admission (`DELEGATED_CARD_COMMIT`). The integrator and the fix stage traced three of the failures to the guide-time reading `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/draft/readings/launch_outcome_cases.py`, not to the delivered code. The repair dispatch `c16-w1r` (ledger row `attempt1-wave1-repair1`) ran against the corrected reading below, and its close integrated `b4614dee` (IMPL-1) and `d1d1f2bd` (IMPL-2) with exit 0.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-40 | Which reading accepts `IMPL-1` and `IMPL-2`, given that the guide-time reading is defective? | the corrected copy `/Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/readings/launch_outcome_cases_v2.py` | The guide-time reading passes `--effort high`, below the protected judgment floor (`claude-opus-5-5` at `max`), so its writer-capture arm stops at `preflight`. Its no-capture arm supplies no card receipts, so `admitted-state` refuses by construction. Its SPA arm supplies no outcome accounting, which `resume` requires for scoped EFF refs. v2 changes only those three arguments: `--effort max`; the no-capture arm passes `--collection /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/records.noindex/b4-w1/collect.json`, which is scope item 21's own "collect --integration-only when --collection covers the wave"; the SPA arm passes `--outcome-accounting /Users/botmateusz/.local/share/plumbrule/delivery-evidence/speed-quality-20261015/c16/w1/spa-outcome-accounting.json`, which is the `outcome_accounting` SPA's own `resume` retained at O(4). At `d1d1f2bd` v2 prints `status=ok failed_step=None observation=ok collect=ok` for both cycle B arms and `observation=ok` for SPA. The verifier reads both readings and reports each one. | Mateusz (standing instruction; recommended option) | approved |
| G-41 | How does `launch-outcome` see SPA's queued scoped EFF work? | an optional `--outcome-accounting PATH` | It takes the same `outcome-entering-ref-accounting-v1` file that `round_close.py resume --outcome-accounting` takes, and passes it unchanged to the replay of the observation check. Without the flag, behaviour is unchanged. In the SPA reading, the later `collect` step refuses for want of `--capture`, because the reading names no writer capture; SPA's own launch passes its captures (A-05), and the consumer instructions say so. | Mateusz (standing instruction; recommended option) | approved |
| G-42 | At which commit does cycle B's closing outcome (G-32, G-39) measure? | `be960ff55e2d3c3da6eebda2479dc956b76e0ee6`, with the fixed toolkit at `d1d1f2bd` | At the current head, the outcome's integration capture covers this cycle's own code, which lies outside cycle B's guide ownership, and `collect` refuses. `be960ff5` is cycle B's terminal tree plus the committed v4 and v5 audits, before any 16.6.0 code. Both launches reached `status=ok` there through the fixed `wave_driver.py launch-outcome`, with `--capture` of b4-w1's writer capture and `opus`/`max`. That launch is `IMPL-1`'s production effect. | Mateusz (standing instruction; session prompt ordering) | approved |

## Handoff
- Source: `operator instruction in session, 2026-10-22`
- Scope: none — this register decides no finding; it fixes wave 1's acceptance reading and cycle B's outcome commit
- State: `reviewed`
- Evidence: `d1d1f2bd50a86a4c8389d74aad6cf63628a96baf`
- Next: commit cycle B's two closing outcome reports, then wave 2
