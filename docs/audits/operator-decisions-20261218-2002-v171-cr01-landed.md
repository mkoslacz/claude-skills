# Operator decisions — v171 CR-01 admitted into 16.12.94, repaired by direct commit and closed landed

**Generated:** 2026-12-18 20:02:12
**Source:** Mateusz's answer in the plumbrule guardian session on 2026-12-18 to the route question for consumer defect R15: "P1 + landed (Recommended)" — "Same as v170: commit through --commit-index --targeted-gate, close CR-01 with an operator-confirmed `landed` row, add a NO_CHAIN_SHAPE reason (option A deletion: a unit test suffices, no CHAIN_MATRIX cell). Then whole suite, replay, patch release 16.12.94 under G-287, ./install.sh, hand-back to the consumer."
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/stage-row-preverify-20261218`, branch `guardian/stage-row-preverify-20261218`, head `953cd0415ea69b8da571eef32c66242839ec90e4`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-457 | Route and closure for `docs/audits/pragmatic-review-report-v171.md#CR-01` | admitted into the 16.12.94 hotfix; repaired by the P1 route of `references/inline-repair.md` (`--commit-index --targeted-gate`, outside the inline bound: `tools/round_close.py` +4/−5, `references/continuous-mode.md` +2/−2 byte-neutral, `tests/test_round_close.py` +26/−5); closed `landed`; a `NO_CHAIN_SHAPE` reason in `tests/test_consumer_chain_e2e.py` instead of a `CHAIN_MATRIX` cell | the delivery commit below, its `landed` row and the v171 `NO_CHAIN_SHAPE` entry | Mateusz, in the guardian session | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v171.md#CR-01` | landed | Mateusz (G-457) | landed (G-457): `stage-row` opens a guide's next delivery round for any `done` implementation report no earlier row of the guide named, verified or not; report reuse and in-round backward moves still refuse | a lawful new implementation report of a guide is again refused by `stage-row` | `953cd0415ea69b8da571eef32c66242839ec90e4` | the `## Expected effects` `Read how` of `docs/audits/pragmatic-review-report-v171.md#CR-01`, unchanged: its `python3 -c "import subprocess,sys,tempfile,pathlib as P;…"` exit-status reading of `stage-row` on a synthetic register, from the toolkit root | At `953cd0415ea69b8da571eef32c66242839ec90e4^`: `1`. At `953cd0415ea69b8da571eef32c66242839ec90e4`: `0` (target `0`). |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v171.md`
- Scope: `docs/audits/pragmatic-review-report-v171.md#CR-01`
- State: `reviewed`
- Evidence: `953cd0415ea69b8da571eef32c66242839ec90e4`
- Next: `none`
