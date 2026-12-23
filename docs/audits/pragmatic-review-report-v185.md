# Pragmatic Review — v185

## Review moment
- **Date:** 2026-12-23 11:59:09
- **Branch:** claude/severity-scale-20261223 (isolated worktree)
- **Commit:** a1eac66da94016304e8255268abfdaa81a876983 — Release 16.13.10: gate-run takes the class of its own command (v184 CR-01, v182 CR-02)
- **Scope:** one question: what `extended-code-review`, `redo-code-review` and `latest-changes-review` mean by critical, medium and low
- **Number:** v182 to v184 are taken; the coordinating session assigned v185
- **Reviewer:** Claude (pragmatic-review skill), the delivery session as judgment owner, `claude-opus-5-6`
- **Toolkit version:** 16.13.10

## Summary

The three code reviews sort, filter and stop by severity, and none of them says what a severity is. Two checks in the shared checklist state private grades instead. Each reviewer therefore picks, and a false medium becomes a card and often a round. One scale in the shared checklist replaces those two private rules in the same number of bytes.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 1 | ⚠️ med. | `references/review-areas.md`, the introduction and the two versioning checks of area 11 | wrong grades in committed reports of 2026-12-22 (R-1), and 849 B for two checks that carry their own grades (R-2) | nothing: the level names and marks stay, both checks stay, and only their private grades go. First found by: review. Class: singular — `references/review-areas.md` is the one checklist all three code reviews read | the two grades came with the versioning policy in `3b8df6a8`, which records no failure behind them. The operator accepted a written scale as topic 16 of `docs/specs/source-repair-program-20261222-2140.md` on branch `claude/p1-unblock-and-repair-rules-20261222` | replace both lines with one line without grades, and state one scale in the introduction: harm × whether it is reachable today |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v185.md#CR-01` | lines of the shared checklist that define a finding's severity | `git grep -cF -e 'Severity of a finding' -e 'A latent case, or one of unknown frequency, is low' -- references/review-areas.md` from the toolkit root — proxy: a line holding one of the scale's two opening phrases; negative control: a planted line `- Sort findings by severity; latent cases come last.` in that file -> not printed | nothing, exit 1; target: `references/review-areas.md:2` |

## Readings

- **R-1 (grades given).** `allegro_search` v2 `CR-01`, a wrong unit-price rank whose live frequency was not measured, is critical. `agentic-book-parser` v5 `CR-01`, a gate that already let a book out with 125 claims unread, is medium. `book-library` v5 `CR-05`, a 4 MiB limit, is medium, while the live state file holds 517 bytes. The repositories were only read.
- **R-2 (size).** The two area 11 lines take 849 B. The scale and the merged check take the same 849 B, so the file keeps its size. That matters because this file is on the mandatory path of all three reviews: any other size would move recorded context figures.
- **R-3 (definitions).** Eight lines of the three skills and the checklist use the word severity; none defines a level.
- **R-4 (behaviour).** Fresh agents that saw only the new text and the evidence re-graded findings of 2026-12-22. The table is in the decision register that closes this finding.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `pragmatic-review`'s own reading of critical | one sentence | it grades cost paid now, not harm to a user; one sentence cannot serve both | `pragmatic-review/SKILL.md`, "Report format" |
| Fixed grades in area 17 and `references/quality-feedback-loop.md` | six lines | tests pin them, and changing them is another decision | `tests/test_quality_feedback_loop_contract.py` |

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `a1eac66da94016304e8255268abfdaa81a876983`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v185.md`, then the fix through `references/inline-repair.md` P1
