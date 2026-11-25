# Operator decisions — v105 open questions: the Unreviewed range in redo-code-review and code-review staleness in the review-cycle terminator

**Generated:** 2026-11-25 14:42:10
**Source:** Mateusz's answer in this session's chat on 2026-11-25 to a /guide-me walkthrough, quoted verbatim: "D1-B / D2-B / podnieś limit jeśli trzeba"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `74a86ce5e87162936d7693ceaaa8724849d241c8`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-283 | v105 open question 1: should `redo-code-review` carry CR-01's **Unreviewed range** sentence too, with the two-pass context re-record it owes? | yes (D1-B), carded through `docs/audits/operator-findings-20261125-1405-review-staleness.md#OP-01` and released in 16.12.27 | that sentence and its context re-record | Mateusz ("D1-B", 2026-11-25) | approved |
| G-284 | v105 open question 2: should the `review-cycle` terminator report print the last code review's audited commit and the source shortstat since it? | yes (D2-B), carded through `docs/audits/operator-findings-20261125-1405-review-staleness.md#OP-02` and released in 16.12.27; the `SKILL.md` target may be raised if needed ("podnieś limit jeśli trzeba"), never past the 50,000 B hard cap | that sentence and, only if it does not fit, the target raise | Mateusz ("D2-B", 2026-11-25) | approved |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v105.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `74a86ce5e87162936d7693ceaaa8724849d241c8`
- Next: `none`
