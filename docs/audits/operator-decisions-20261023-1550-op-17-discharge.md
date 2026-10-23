# Operator decisions — 16.6.0: OP-17 after repair attempt 2

**Generated:** 2026-10-23 15:50:35
**Source:** operator instructions in session, 2026-10-22 (Mateusz): standing instruction "nie pytaj tylko działaj" and the 16.6.0 mandate "zrob wszystko czego potrzebuje asystent, spa, litoralul, dix"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `fbe65937dc959d971cdafe1c56d5da74512dd1cd`

## Context

The protected verification `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md` (committed `10b202d8`) verified 31 of 32 cards cumulatively. `IMPL-8` stays `partial`: its per-run close record is verified, but OP-17's acceptance reads the repair waves' close-round runs, and `c16-r2-w2` took three runs and `c16-r2-w3` three plus the `c16-r2-w3r` repair run. Each extra run was a refusal on a pipeline defect this version then repaired (G-58/G-60 collect adoption, G-62, G-63, v9 `CR-01`/G-64). The verifier states that no attempt can close `IMPL-8`, because the recorded runs cannot be undone, and that the operator decides.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-66 | How does OP-17 close when its only planning card can never reach `verified`? | `discharged`, sole planning card | OP-17's planned work landed: close-round records each run with its argv and run count and keeps earlier records (verified twice, `9819413a` and `10b202d8`), and the non-exempt waves closed without a defect read one run and no `--skip` (`c16-w4`, `c16-w2v`). `IMPL-8` cannot converge: its DoD reads run counts that are recorded history. OP-17's production effect — one close-round run per wave — is re-read on the next delivery cycle's waves, which run this version's repaired close. | Mateusz (standing instruction; recommended option) | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Convergence evidence |
|---|---|---|---|---|---|
| `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-17` | discharged | Mateusz Koślacz | G-66: the per-run close record OP-17 asked for landed and is verified; its only planning card cannot reach `verified` because its DoD 5 counts close-round runs of this cycle's repair waves, recorded history that each refused on a pipeline defect 16.6.0 then repaired. | a wave of the next delivery cycle, closed with 16.6.0 or later and hitting no newly found pipeline defect, reads more than one close-round run or a `--skip` flag | `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956.md#IMPL-8` is the sole planning card and is `partial` in `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md` |

## Handoff
- Source: `operator instructions in session, 2026-10-22`
- Scope: `docs/audits/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts.md#OP-17`
- State: `reviewed`
- Evidence: `fbe65937dc959d971cdafe1c56d5da74512dd1cd`; `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`
- Next: closing `/outcome-review` of the cycle's roots
