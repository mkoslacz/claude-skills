# Operator decisions — v102 routes: CR-01 and CR-02 through one guide; no supersession route

**Generated:** 2026-11-21 11:57:59
**Source:** Mateusz's answer in this session's chat on 2026-11-21 to a /guide-me walkthrough, quoted verbatim: "D1-A / D2-A" (one code per line)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `fc765571a2dfd4c8014c0b5dc78e56fb407600bc`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-273 | Route for `docs/audits/pragmatic-review-report-v102.md#CR-01` (staged-gate target-IV replan coverage, +51 in `tools/round_close.py`) and `#CR-02` (Step 1.6 and continuous-mode text, mandatory-path bytes) | the full route (D1-A): one implementation guide carding both, independent verification and a closing outcome, released as 16.12.26 | those two findings only | Mateusz ("D1-A", 2026-11-21) | approved |
| G-274 | v102 Q1: build a route that supersedes a committed, attempted target-IV replan? | no (D2-A): after CR-01 the state is reachable only from guides committed before it; the one instance (Flutter NOP cycle `review-cycle-delivery-20261120-2200`) closes by an operator decision row in that repository | the question only; no toolkit work | Mateusz ("D2-A", 2026-11-21) | approved |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v102.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `fc765571a2dfd4c8014c0b5dc78e56fb407600bc`
- Next: `none`
