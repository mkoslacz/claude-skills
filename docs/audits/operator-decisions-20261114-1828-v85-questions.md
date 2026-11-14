# Operator decisions — v85 open questions

**Generated:** 2026-11-14 18:28:00
**Source:** Mateusz's answer in this session's chat on 2026-11-14 to a /guide-me walkthrough of `docs/audits/pragmatic-review-report-v85.md` `## Open operator questions` 1 to 3, quoted verbatim: "all-recommended" (recommended options: D1-A full route, D2-A refuse a moved path, D3-A consumer stops exporting the variable)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `12dbc62e0d5d91ed6bf508f105412a1d702054e2`

## Context

`docs/audits/pragmatic-review-report-v85.md#CR-01` (💡 low) reports that 15 changed-path readers call `git diff --name-only` with Git's default rename detection, which no caller needs: on a `blob:none` clone the default form fetched 25 of 29 blobs where `--no-renames` fetched none, and for a rename it prints only the new path, so two guards (`report_preflight`'s receiptless-card check and `context_budget_rerecord.dirty_measurement_inputs`) miss the old one. Its prototype fix (+101/−12 in 13 files) is outside `references/inline-repair.md`'s bound.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-235 | Route for `docs/audits/pragmatic-review-report-v85.md#CR-01` | full route: one guide carding it, delivered and verified in its own cycle, released in the next patch version | `docs/audits/pragmatic-review-report-v85.md#CR-01` only | Mateusz ("all-recommended", D1-A, 2026-11-14) | approved |
| G-236 | Should `references/scratch_workspace.py --overlay-from-diff` refuse a moved path | yes: a moved path is refused as `no source leaf`, as a deleted one already is | that one call of `docs/audits/pragmatic-review-report-v85.md#CR-01` | Mateusz ("all-recommended", D2-A, 2026-11-14) | approved |
| G-237 | Should the consumer keep `GIT_NO_LAZY_FETCH=1` exported | no: the consumer session stops exporting it; 16.12.13 sets it on the one whole-history reader itself | the consumer session's environment only; no toolkit change | Mateusz ("all-recommended", D3-A, 2026-11-14) | approved |

## Handoff
- Source: `Mateusz's answer of 2026-11-14 in this session's chat`
- Scope: none — this register decides no finding; it answers the v85 report's open operator questions
- State: `reviewed`
- Evidence: `12dbc62e0d5d91ed6bf508f105412a1d702054e2`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v85.md low --goal`
