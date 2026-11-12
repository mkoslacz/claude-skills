# Operator decisions — guide-me after 16.12.11

**Generated:** 2026-11-12 07:34:00
**Source:** Mateusz's answer in this session's chat on 2026-11-12, "All recommended", confirmed through AskUserQuestion as "D1-A, D2-A, D3-A, D4-A (Recommended)"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `252c57bd2c624cf5d2563b24e7952556cbac3c79`

## Context

16.12.11 was released at `7847edd3` and its cycle completed (`resume` cycle_complete true). The guide-me walkthrough that followed put four questions left open overnight: `docs/audits/pragmatic-review-report-v80.md` questions 2 and 3, `docs/audits/pragmatic-review-report-v79.md` question 1, and whether v80's inline `landed` row owes a closing outcome (`references/inline-repair.md`: "An inline repair committed after the last closing outcome owes one closing-outcome pass over its row before the cycle completes"; v47 had one, v69, v70 and v74 had none).

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-222 | Make preflight and the staged gate agree on a `direct-protected-admission-v1` payload (v80 Q2, guide-me D1) | D1-A: no card; the staged gate's refusal is enough once v80 CR-01 holds | No change | Mateusz ("D1-A, D2-A, D3-A, D4-A (Recommended)", 2026-11-12) | approved |
| G-223 | A non-object `protected_dispatch` raises `AttributeError` (v80 Q3, guide-me D2) | D2-A: accept; no producer writes that shape and the CLI still emits no record | No change | Mateusz ("D1-A, D2-A, D3-A, D4-A (Recommended)", 2026-11-12) | approved |
| G-224 | Live AST derivation vs literal tuple for `context_rerecord_targets` (v79 Q1, guide-me D3) | D3-A: keep the shipped live derivation | No change | Mateusz ("D1-A, D2-A, D3-A, D4-A (Recommended)", 2026-11-12) | approved |
| G-225 | A closing outcome over v80's inline `landed` row (guide-me D4) | D4-A: one protected closing outcome of `docs/audits/pragmatic-review-report-v80.md` against the 16.12.11 verification, then `evidence_retention close` of run `c26-161211-20261111` | One outcome-owner launch; no product change | Mateusz ("D1-A, D2-A, D3-A, D4-A (Recommended)", 2026-11-12) | approved |

## Handoff
- Source: `Mateusz's answer of 2026-11-12 in this session's chat`
- Scope: none — this register decides no finding; it settles v79 Q1 and v80 Q2, Q3 and schedules v80's closing outcome
- State: `reviewed`
- Evidence: `252c57bd2c624cf5d2563b24e7952556cbac3c79`
- Next: `/outcome-review docs/audits/pragmatic-review-report-v80.md docs/impl-guides/pragmatic-review-report-v78-impl-guide-20261111-2010-verify-report-20261111-2323.md`
