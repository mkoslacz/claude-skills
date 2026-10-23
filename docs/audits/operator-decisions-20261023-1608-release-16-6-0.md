# Operator decisions — release 16.6.0 at repair attempt 2

**Generated:** 2026-10-23 16:08:09
**Source:** operator instructions in session, 2026-10-22 (Mateusz): the 16.6.0 mandate "zrob wszystko czego potrzebuje asystent, spa, litoralul, dix" with G-30 (everything ships as 16.6.0); 2026-10-23: "daj test end to end dla kolejnej wersji od razu po wydaniu"; standing instruction "nie pytaj tylko działaj"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `1533616a3e4cafbef1b7cc709c2477ba2ef3f572`

## Context

After repair attempt 2, 31 of 32 cards are verified (`docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`), OP-17 is discharged on its sole partial card `IMPL-8` (G-66), and no target ref of the cycle is open (O(3) at `1533616a`). `round_close.py resume` still reads phase `verify dirty` on `IMPL-8`, so the closing outcome is not legal and never becomes legal: `IMPL-8` cannot reach `verified`. The scoped outcome refused every request that named a finding whose card the current report records `not checked` (OP-04, OP-20, OP-23, v4 CR-03, v5 CR-03), and `wave_driver.py launch-outcome` refused this multi-wave, multi-run round (`wave 1 collect: … --capture` required; `wave 4 has no producing head matching its captures`).

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-67 | Release 16.6.0 now, without a closing outcome review? | yes | The production effects of all three roots stand on the two protected independent verifications' `## Effect readings`: `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md` read every root finding whose card it re-measured at `c60994ce`, and `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-0311.md` read OP-04, OP-20, OP-23, `docs/audits/pragmatic-review-report-v4.md#CR-03` and `docs/audits/pragmatic-review-report-v5.md#CR-03`, whose cards' declared scopes have not changed since. OP-17's effect is re-read on the next cycle's waves (G-66). The three defects that block a closing outcome here — `resume` keeps a card dirty after its sole finding is discharged, `launch-outcome` needs a capture for every wave of a multi-run round, and the scoped route's `not checked` refusal — open the 16.7.0 batch beside its end-to-end delivery-flow test (G-64's cut-off: not blocking the release). As at 16.4.0 (G-09) and 16.5.0 (G-26), the release happens with the cycle short of its success terminator, and the release notes say so. | Mateusz (quoted above) | approved |

## Handoff
- Source: `operator instructions in session, 2026-10-22`
- Scope: none — this register decides no finding; it releases 16.6.0 at its current verification head
- State: `reviewed`
- Evidence: `1533616a3e4cafbef1b7cc709c2477ba2ef3f572`; `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-0311.md`; `docs/impl-guides/operator-findings-20261022-0930-consumer-routes-and-pipeline-cuts-impl-guide-20261022-0956-verify-report-20261023-1528.md`
- Next: the 16.6.0 release steps; then the 16.7.0 source report
