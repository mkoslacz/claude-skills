# Operator decisions — G-423 defaults, the consumer-defect route, the IMPL-5 placeholder criterion and the G-423 stall

**Generated:** 2026-12-02 20:20:50
**Source:** Mateusz's answers in this session on 2026-12-02 ("D1-A / D2-A / D3-A" with "mozna czytac, ale chodzi o to aby tam nie zmieniac" and the request for a dedicated skill; then "D1-A / D2-A" after the G-423 stall), and the coordinator's continuous-mode defaults recorded for his review.
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `abfc9beef50fad0bbd9b5e57c23c04589bd4d0e6`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-429-Q1 | IMPL-1: how does `review-cycle/SKILL.md`'s step table claim `tools/critical_paths.py`? | A: append it to the `worker packets` row and change no other byte | `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md` and its cycle | coordinator under continuous mode, for Mateusz's review | approved |
| G-429-Q2 | IMPL-1: learn-project invocation budget | A: re-record `LEARN_PROJECT_INVOCATION_BUDGET` 68000 → 75000 | `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md` and its cycle | coordinator under continuous mode, for Mateusz's review | approved |
| G-435-Q1 | Consumer-defect fixes: how far does the end-to-end cell run? | D1-A: every consumer-defect fix carries an e2e cell running the consumer's real shape to `cycle_complete` in both layouts; no `NO_CHAIN_SHAPE` exemption | future consumer-defect fixes | Mateusz | approved |
| G-435-Q2 | May a hotfix be replayed on the blocked consumer's state before release? | D2-A: consumer repositories may be read and their blocked state copied under `.plumbrule/tmp.noindex/` for a pre-release replay; nothing in them is ever changed; no test reads another repository | future consumer-defect hotfixes | Mateusz | approved |
| G-435-Q3 | Fix "same attempt" defects one point at a time? | D3-A: one attempt-identity module and a sweep of every point that re-derives it, before the rest of the queue | the next toolkit cycle after G-423 and the agy adapter | Mateusz | approved |
| G-435-Q4 | Where do these rules live? | in a dedicated toolkit skill for addressing defects reported by consumer sessions, which also investigates why consumers walk rare paths | a new skill cycle | Mateusz | approved |
| G-437 | IMPL-5 repair 3: what is a summary placeholder? | a token the summary skeleton itself emits, never any angle-bracket substring; real shell, XML and SQL values pass; amended once (a URL query value is also a token, as the OP-05 reading requires) | IMPL-5's third repair attempt | coordinator under continuous mode, for Mateusz's review | approved |
| G-438-Q1 | G-423 stalled (K=2) with IMPL-5 partial after three attempts: route for OP-05? | D1-A: a new one-card cycle on OP-05 whose criterion is exactly the tokens `summary_skeleton` emitted, recorded by the skeleton and refused while still present | a new cycle on `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md#OP-05` | Mateusz | approved |
| G-438-Q2 | Release while G-423 is blocked? | D2-A: merge `main` (16.12.58..16.12.64) into the branch and release 16.12.65 with the six verified G-423 cards and IMPL-5 as delivered | release 16.12.65 | Mateusz | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261201-2131-critical-paths-pr-summary-ci-lane.md`
- Scope: none
- State: `reviewed`
- Evidence: `abfc9beef50fad0bbd9b5e57c23c04589bd4d0e6`
- Next: `none`
