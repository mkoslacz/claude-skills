# Operator decisions — v86 routes and open questions

**Generated:** 2026-11-14 19:11:00
**Source:** Mateusz's answer in this session's chat on 2026-11-14 to a /guide-me walkthrough of `docs/audits/pragmatic-review-report-v86.md`, quoted verbatim: "poza tym all-recommended" (recommended options: D1-A, D2-A, D3-A, D4-A, D5-A)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `02332602f7b971e07cb51cc4dd9cffdd875587c8`

## Context

`docs/audits/pragmatic-review-report-v86.md` traces the SPA reviewer comments "logic reinvented instead of fitting the repository" to two toolkit gaps: `docs/audits/pragmatic-review-report-v86.md#CR-01` (⚠️ med.), the impl-guide card's optional "Follow the pattern in" line that 20 of 21 cards left out, and `docs/audits/pragmatic-review-report-v86.md#CR-02` (⚠️ med.), impl-verify 3a's holistic duplication reading, which emits no `IV-nn`. Each fix is one byte-neutral line. Its open questions 1 to 4 ask about the consumer's standing rule, the verifier's conventions file, the shared CLAUDE.md template and below-floor IV visibility.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-238 | Routes for `docs/audits/pragmatic-review-report-v86.md#CR-01` and `docs/audits/pragmatic-review-report-v86.md#CR-02` | CR-01 by inline repair, closed `landed`; CR-02 as a card in a v86 package released with the v85 package as one next patch version, after its below-floor reading (G-242) is measured | `docs/audits/pragmatic-review-report-v86.md#CR-01` and `docs/audits/pragmatic-review-report-v86.md#CR-02` only | Mateusz ("all-recommended", D1-A, 2026-11-14) | approved |
| G-239 | v86 question 1: the SPA consumer's "no shared-code changes" standing rule | the consumer narrows it to the reviewer's actual scope (named unrelated edits leave the MR; a small shared-code change that enables reuse is welcome) and re-judges its register rows closed under it; the toolkit session relays only | the consumer's MR2 to MR4 only; no toolkit change | Mateusz ("all-recommended", D2-A, 2026-11-14) | approved |
| G-240 | v86 question 2: the verifier's conventions file | `impl-verify` 2d reads `CLAUDE.md` or `AGENTS.md` and the files they import, as a card in the v86 package with its context re-record | `impl-verify/SKILL.md` 2d only | Mateusz ("all-recommended", D3-A, 2026-11-14) | approved |
| G-241 | v86 question 3: the shared template's "No magic values" line | reword it to prefer the existing enum or constant before a new named one, by inline repair | that one line of `references/claude-md-template.md` | Mateusz ("all-recommended", D4-A, 2026-11-14) | approved |
| G-242 | v86 question 4: a `low` `IV-nn` under a `medium` floor | stays open and visible and does not block the floor terminator; CR-02's card measures it with the delivery-flow end-to-end test | CR-02's card only | Mateusz ("all-recommended", D5-A, 2026-11-14) | approved |

## Handoff
- Source: `Mateusz's answer of 2026-11-14 in this session's chat`
- Scope: none — this register decides no finding; it routes the v86 review and answers its open questions
- State: `reviewed`
- Evidence: `02332602f7b971e07cb51cc4dd9cffdd875587c8`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v86.md low --goal`
