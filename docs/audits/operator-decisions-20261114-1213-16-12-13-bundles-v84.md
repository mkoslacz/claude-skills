# Operator decisions — 16.12.13 waits for and bundles pragmatic review v84

**Generated:** 2026-11-14 12:13:00
**Source:** Mateusz's answers in this session's chat on 2026-11-14 through AskUserQuestion, quoted verbatim: "Hold 16.12.13 and bundle v84" and, for the stricter merge rule, "Accept (Recommended)"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `6331ef4c9b8949a867ef296a6742ea55223b8e8c`

## Context

`docs/audits/pragmatic-review-report-v84.md#CR-01` (❌ crit.) reports that `tools/worker_terminal_record.py` `committed_report_errors` reads blob contents over the whole history, so a consumer's `blob:none` partial clone lazily fetched every blob and filled its disk during `round_close.py observe`. Its prototype fix (+77/−14 in one file) is outside `references/inline-repair.md`'s bound. The operator was asked two questions from that report's `## Open operator questions`: question 1, which route and which version; question 2, whether to accept that the object-ID merge rule also counts a merge whose clean auto-merge textually produces the report's bytes on a path neither parent held, which `remerge` did not count (stricter, fails closed). Questions 3 and 4 stay open for a later answer.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-231 | Route and version for `docs/audits/pragmatic-review-report-v84.md#CR-01` | full route: one guide carding it, delivered and verified in its own cycle; the 16.12.13 release waits and ships v83 CR-01, its IV-01 repair and this card together | `docs/audits/pragmatic-review-report-v84.md#CR-01` only | Mateusz ("Hold 16.12.13 and bundle v84", 2026-11-14) | approved |
| G-232 | Accept the stricter merge rule of `docs/audits/pragmatic-review-report-v84.md#CR-01`'s proposed subtraction | accept: a merge whose clean auto-merge produces exactly the report's bytes on a path neither parent held counts as an occurrence of the blob | `docs/audits/pragmatic-review-report-v84.md#CR-01`'s copy check only | Mateusz ("Accept (Recommended)", 2026-11-14) | approved |

## Handoff
- Source: `Mateusz's answers of 2026-11-14 in this session's chat`
- Scope: none — this register decides no finding; it routes the v84 review to a guide in this release and accepts its merge rule
- State: `reviewed`
- Evidence: `6331ef4c9b8949a867ef296a6742ea55223b8e8c`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v84.md low --goal`
