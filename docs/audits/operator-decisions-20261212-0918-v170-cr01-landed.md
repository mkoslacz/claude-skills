# Operator decisions — v170 CR-01 admitted into 16.12.86, repaired by direct commit and closed landed

**Generated:** 2026-12-12 09:18:06
**Source:** Mateusz's answers in the plumbrule guardian session on 2026-12-12: "Fix R14 through the route … release 16.12.86 (including ./install.sh), and send the hand-back to cheatboard-btt-hint-inline"; then, to the route question, "P1: confirm `landed` (Recommended)"; and, to the chain-cell question, "Record a reason, no cell (Recommended)".
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/r14-cycle-membership-20261212`, branch `guardian/r14-cycle-membership-20261212`, head `8dc4a0855e49a2f4af1572cb6fbcb119cfd17b0f`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-456 | Route and closure for `docs/audits/pragmatic-review-report-v170.md#CR-01` | admitted into the 16.12.86 hotfix; repaired by the P1 route of `references/inline-repair.md` (`--commit-index --targeted-gate`, outside the inline bound: `tools/round_close.py` +29/−5 plus an adds-only test); closed `landed`; a `NO_CHAIN_SHAPE` reason in `tests/test_consumer_chain_e2e.py` instead of a `CHAIN_MATRIX` cell | the delivery commit below, its `landed` row and the v170 `NO_CHAIN_SHAPE` entry | Mateusz, in the guardian session | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v170.md#CR-01` | landed | Mateusz (G-456) | landed (G-456): `resume` and `progress` read cycle membership from the guide cards' `**Source:**` refs plus the cycle's roots through `cited_source_reports`, never from report paths a guide's prose names; a cycle-own entering EFF still refuses | a cycle again counts a ref as its own only because a guide's prose names its report | `8dc4a0855e49a2f4af1572cb6fbcb119cfd17b0f` | the `## Expected effects` `Read how` of `docs/audits/pragmatic-review-report-v170.md#CR-01`, unchanged: its `python3 -c "import ast,pathlib as P;…"` sweep of `cycle_membership` calls whose sources argument holds a `findall`, from the toolkit root | At `8dc4a0855e49a2f4af1572cb6fbcb119cfd17b0f^`: `tools/round_close.py:7315`, `tools/round_close.py:9575` (2 instances). At `8dc4a0855e49a2f4af1572cb6fbcb119cfd17b0f`: no output, exit 0 (0 instances; target 0). |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v170.md`
- Scope: `docs/audits/pragmatic-review-report-v170.md#CR-01`
- State: `reviewed`
- Evidence: `8dc4a0855e49a2f4af1572cb6fbcb119cfd17b0f`
- Next: `none`
