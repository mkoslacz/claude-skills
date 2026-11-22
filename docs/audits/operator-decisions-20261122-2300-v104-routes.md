# Operator decisions — v104 routes: CR-02 and the impl-verify sentence through the delegation guide; no new closure route

**Generated:** 2026-11-22 23:00:13
**Source:** Mateusz's answer in this session's chat on 2026-11-22 to a /guide-me walkthrough, quoted verbatim: "D1-A, D2-A, D3-A"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `4074576df29b599b4c904fd5be6a8f796954ebcb`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-275 | Route for `docs/audits/pragmatic-review-report-v104.md#CR-02` (close-round's `context` step stages and commits its re-record), outside the inline bound | one card in the delegation guide over `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md` (D1-A), verified and measured with it, released in 16.12.26 | that finding only | Mateusz ("D1-A", 2026-11-22) | approved |
| G-276 | v104 Q1: should `impl-verify/SKILL.md` name `wave_driver.py launch-verify` and say a bare `Agent(prompt)` ends `missing_admission_coordinate: accepted_model`? | yes (D2-A), as a card of the same guide; carded through `docs/audits/operator-findings-20261122-1953-delegation-claude-cost.md#OP-05` | that sentence and its one context re-record | Mateusz ("D2-A", 2026-11-22) | approved |
| G-277 | v104 Q2: build a closure route for a committed pre-admission-blocked verification whose cards' bytes reached `main` before it? | no (D3-A): after v104 CR-01 that state is reachable only by bypassing the route; the existing routes are a re-run close from retained records and `capture --unadmitted` under an operator act before any verification | the question only; no toolkit work | Mateusz ("D3-A", 2026-11-22) | approved |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v104.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `4074576df29b599b4c904fd5be6a8f796954ebcb`
- Next: `none`
