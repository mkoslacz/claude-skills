# Operator decisions — morning review of the overnight decisions, and the 16.12.10 scope

**Generated:** 2026-11-11 07:52:00
**Source:** Mateusz's answers in this session's chat on 2026-11-11 through AskUserQuestion, quoted verbatim: "Narrow the rule (Recommended)", "v75 + D2 + D6 together (Recommended)", "Yes, scratch toolkit (Recommended)" and "all-recommended" (for the guide-me walkthrough codes D1-A, D2-A, D3-A, D4-A, D5-A, D6-A)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `41174bdcdcd735a3b131033e823ad3bd959e5bb9`

## Context

The guide-me walkthrough of 2026-11-10 put six decisions to the operator: D1 ratify the decisions the orchestrator took overnight on reviewers' proposals (G-195, G-196, G-197, G-199, G-200, G-204, G-205); D2 the protected verifier's Evidence cell that the staged report readers refuse, which cost a transport edit in 16.12.7 (`f3d23aca`) and two in 16.12.8 (`aa619915`); D3 the four data-only "separate review" questions (v65 Q3, v68 Q2, v69 Q3, v70 Q3); D4 `docs/audits/pragmatic-review-report-v73.md` Q2; D5 v73 Q3; D6 closing the 16.12.8 cycle, whose `round_close.py resume` refuses because the orchestrator committed the v72 closing outcome (`28d436ff`) before the v71 one (`83187366`), so a committed closing report can be neither omitted from nor named in the replay. `docs/audits/pragmatic-review-report-v75.md` (consumer `Flutter app UI finalization`) then asked Q1 to Q3.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-207 | Ratify the overnight decisions G-195, G-196, G-197, G-199, G-200, G-204 and G-205 (guide-me D1) | D1-A: ratified as recorded | No change to any released behaviour | Mateusz ("all-recommended", 2026-11-11) | approved |
| G-208 | The protected verifier's Evidence cell the staged readers refuse (guide-me D2, v70 Q2) | D2-A: a scoped pragmatic review of the cause, delivered in 16.12.10 | Transport edits stay disclosed until then | Mateusz ("all-recommended", 2026-11-11) | approved |
| G-209 | Queue the data-only reviews of v65 Q3, v68 Q2, v69 Q3 and v70 Q3 (guide-me D3) | D3-A: none until a measured failure | Q-05 holds | Mateusz ("all-recommended", 2026-11-11) | approved |
| G-210 | Split `TerminalOwnerTests` (v73 Q2, guide-me D4) | D4-A: leave it one class until a recorded `full`-depth run exceeds 1,440 s | — | Mateusz ("all-recommended", 2026-11-11) | approved |
| G-211 | `tests.test_codex_wave` load flake (v73 Q3, guide-me D5) | D5-A: to `/tests-review` only if it recurs while the rest of the gate passes | — | Mateusz ("all-recommended", 2026-11-11) | approved |
| G-212 | Closing the 16.12.8 cycle after its out-of-root-order closing outcomes (guide-me D6) | D6-A: a scoped pragmatic review of the replay rule, delivered in 16.12.10, then `resume` and `evidence_retention close` of run `c24-16128-20261109` | — | Mateusz ("all-recommended", 2026-11-11) | approved |
| G-213 | v75 CR-02: own-reader correction check for a card the verification leaves dirty (v75 Q1) | narrow the rule: owed only by the verification that marks the card `verified`; dependency and historical corrections stay owed immediately | `docs/audits/pragmatic-review-report-v75.md#CR-02` as proposed | Mateusz ("Narrow the rule (Recommended)", 2026-11-11) | approved |
| G-214 | Admission and route of v75 (v75 Q2) and the 16.12.10 scope | one 16.12.10 guide over v75 and the two reviews of G-208 and G-212 | `/add-to-cycle` admission of v75 CR-01 and CR-02 into that guide; delivered, verified and released under G-162 | Mateusz ("v75 + D2 + D6 together (Recommended)", 2026-11-11) | approved |
| G-215 | The consumer's route before 16.12.10 is installed (v75 Q3) | a scratch toolkit at `41174bdc` with v75's `fix.patch` applied, read-only for the consumer | Only the consumer cycle `review-cycle-delivery-20261109-2330`; relayed to its session | Mateusz ("Yes, scratch toolkit (Recommended)", 2026-11-11) | approved |

## Handoff
- Source: `Mateusz's answers of 2026-11-11 in this session's chat`
- Scope: none — this register decides no finding; it ratifies, defers and scopes 16.12.10
- State: `reviewed`
- Evidence: `41174bdcdcd735a3b131033e823ad3bd959e5bb9`
- Next: `/pragmatic-review` for G-208 and G-212, then `/impl-guide docs/audits/pragmatic-review-report-v75.md … low --goal`
