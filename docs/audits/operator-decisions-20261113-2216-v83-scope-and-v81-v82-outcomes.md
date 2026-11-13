# Operator decisions — v83 CR-01 delivered as 16.12.13; v81 and v82 closed without a closing outcome

**Generated:** 2026-11-13 22:16:00
**Source:** Mateusz's answers in this session's chat on 2026-11-13 through AskUserQuestion, quoted verbatim: "Build CR-01 (Recommended)" and "Close without an outcome, as v74 (Recommended)"; then, asked about the conflicting relay from consumer session spa-24 ("not building CR-01 now"), "Build CR-01 anyway"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `a344d5fe1b8b93de374d8c10f62c81cfcc3eda2d`

## Context

`docs/audits/pragmatic-review-report-v83.md` CR-01 (❌ crit.): `tier_honouring.read_plan` reads the consumer spa-24 guide's committed Agent 3 line as `cards=()`, so no 16.12.12 route (`collect`, `admitted-state`, `capture --unadmitted`, `launch-verify`, a successor guide) admits a protected verification of that round; the proposed fix is a code-owned table binding that one agent entry's SHA-256 to its cards, outside the inline bound. The v81 and v82 inline repairs (G-226, G-227) landed after the 16.12.11 release commit, so `launch-outcome` refuses their closing outcomes: the gap from the 16.12.11 verification head contains that release commit, and only inline-repair commits are admitted there. v74 (16.12.9) closed the same way without a closing outcome.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-228 | Build v83 CR-01 (v83 Q1) | build it: one guide over `docs/audits/pragmatic-review-report-v83.md`, delivered, verified and released as 16.12.13 | `docs/audits/pragmatic-review-report-v83.md#CR-01` as proposed, keyed by the agent entry's SHA-256 (v83 Q2: the digest alone); the consumer may use it later with gap collections for its newer commits | Mateusz ("Build CR-01 (Recommended)"; "Build CR-01 anyway", 2026-11-13) | approved |
| G-229 | Closing outcomes of v81 and v82, which `launch-outcome` refuses after the 16.12.11 release commit | close without a closing outcome, as v74; each `landed` row already records the before/after reading of its fix | `docs/audits/pragmatic-review-report-v81.md#CR-01` (G-226) and `docs/audits/pragmatic-review-report-v82.md#CR-01` (G-227) owe no further closing outcome | Mateusz ("Close without an outcome, as v74 (Recommended)", 2026-11-13) | approved |

## Handoff
- Source: `Mateusz's answers of 2026-11-13 in this session's chat`
- Scope: none — this register decides no finding; it scopes 16.12.13 and waives two closing outcomes
- State: `reviewed`
- Evidence: `a344d5fe1b8b93de374d8c10f62c81cfcc3eda2d`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v83.md low --goal`
