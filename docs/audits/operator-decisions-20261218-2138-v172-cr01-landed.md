# Operator decisions — v172 CR-01 admitted into 16.12.95, repaired by direct commit and closed landed

**Generated:** 2026-12-18 21:38:50
**Source:** Mateusz's answer in the plumbrule guardian session on 2026-12-18 to the route question for consumer defect R16: "P1 + landed (Recommended)" — "Same as R15/v170: --commit-index --targeted-gate, operator-confirmed `landed` row, NO_CHAIN_SHAPE reason. Then release gate, patch release 16.12.95 under G-287, ./install.sh, and a hand-back telling the consumer to re-run its exact collect with no evidence change."
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/native-late-item-20261218`, branch `guardian/native-late-item-20261218`, head `55589c296df974fa0022d8cda64fa526e762a4d7`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-458 | Route and closure for `docs/audits/pragmatic-review-report-v172.md#CR-01` | admitted into the 16.12.95 hotfix; repaired by the P1 route of `references/inline-repair.md` (`--commit-index --targeted-gate`, outside the inline bound: `tools/codex_native.py` +3/−5 plus an adds-only test); closed `landed`; a `NO_CHAIN_SHAPE` reason in `tests/test_consumer_chain_e2e.py` instead of a `CHAIN_MATRIX` cell | the delivery commit below, its `landed` row and the v172 `NO_CHAIN_SHAPE` entry | Mateusz, in the guardian session | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v172.md#CR-01` | landed | Mateusz (G-458) | landed (G-458): native writer collection reads completion from the accepted turn's own terminal event, so a same-turn item after `task_complete` no longer refuses; a missing terminal and a second turn still refuse | a native rollout reader again decides completion from the stream's last row | `55589c296df974fa0022d8cda64fa526e762a4d7` | the `## Expected effects` `Read how` of `docs/audits/pragmatic-review-report-v172.md#CR-01`, unchanged: its `python3 -c "import ast,pathlib as P;…"` sweep of `<expr>[-1].get(...)` comparisons against `task_complete`, from the toolkit root | At `55589c296df974fa0022d8cda64fa526e762a4d7^`: `tools/codex_native.py:570`, `tools/terminal_owner.py:779` (2 instances). At `55589c296df974fa0022d8cda64fa526e762a4d7`: `tools/terminal_owner.py:779` (1 instance; target 1, the review's named exception). |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v172.md`
- Scope: `docs/audits/pragmatic-review-report-v172.md#CR-01`
- State: `reviewed`
- Evidence: `55589c296df974fa0022d8cda64fa526e762a4d7`
- Next: `none`
