# Operator decisions — the OP-05 card question and the Antigravity delivery route

**Generated:** 2026-12-02 22:01:08
**Source:** the coordinator's continuous-mode defaults for Mateusz's review and his answer "D1-A" of 2026-12-02 on the permission mode of the live agy acceptance run.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `8c1a89a6683e936369fb729ed4eb0886d7acb9bb`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-439 | OP-05 card: what is a summary without a skeleton record checked against? | A: one fixed list, the two default slot texts plus `<id>` (the token the OP-05 reading plants); a skeleton-produced summary is checked only against its own recorded `placeholders`; accepted cost: a hand-built XML body with an `<id>` element is refused | `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05` and its one-card package | coordinator under continuous mode, for Mateusz's review | approved |
| G-440-Q1 | agy delivery: launch route for protected roles | A: the agy coordinator executes a generated swarm launch plan (every proof was measured on it); headless `agy -p` children and ACP stay unmeasured alternatives | `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md` and its cycle | coordinator under continuous mode, for Mateusz's review | approved |
| G-440-Q2 | agy delivery: how a writer's work lands | A: collect the `share` worktree branch head before `kill` and land it through the orchestrator's existing commit route (kill deletes the worktree and branch) | `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md` and its cycle | coordinator under continuous mode, for Mateusz's review | approved |
| G-440-Q3 | agy delivery: `gemini-4-neon-xhigh` out of quota or not listed | A: refuse the judgment role by name; never step below the floor | `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md` and its cycle | coordinator under continuous mode, for Mateusz's review | approved |
| G-440-Q4 | agy delivery: which lines may own planning, review and verdicts | only `gemini-4-neon-xhigh`; Neon high, Carbon, Hydrogen and the `claude-*` IDs agy lists are refused (Google models only) | `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md` and its cycle | coordinator under continuous mode, for Mateusz's review | approved |
| G-441 | agy delivery: permission mode of the live acceptance run | D1-A: unattended `--dangerously-skip-permissions`, only on a sample repository under `.plumbrule/tmp.noindex/` | the live acceptance runs of `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md` | Mateusz | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261202-2109-antigravity-delivery.md`
- Scope: none
- State: `reviewed`
- Evidence: `8c1a89a6683e936369fb729ed4eb0886d7acb9bb`
- Next: `none`
