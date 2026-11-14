# Operator decisions — v84 open questions 3 and 4

**Generated:** 2026-11-14 17:18:00
**Source:** Mateusz's answer in this session's chat on 2026-11-14, quoted verbatim: "tak, zwolnic 20gb, zglosic jako znalezisko pozostale ograniczone"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `d949855a6b64a39f2804419e5d5108c2023cb891`

## Context

`docs/audits/pragmatic-review-report-v84.md` `## Open operator questions` left two questions after 16.12.13 shipped its `CR-01` repair. Question 3: the consumer `spacz_web_corp` still holds about 10 GiB of lazily fetched blobs plus about 8.6 GiB of orphaned `tmp_pack_*` from the failed `observe`. Question 4: whether the bounded git calls the review observed under its brief question 3 (a) to (c) — inexact rename detection in one-commit or two-commit diffs, and toolkit git calls that run without `GIT_NO_LAZY_FETCH` — become a separate finding.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-233 | v84 question 3: reclaim the consumer's lazily fetched pack | yes: the consumer session reclaims the space (about 20 GB) in its own repository after its observations on 16.12.13 are written; the toolkit session only relays the decision and touches nothing in the consumer | the consumer repository's `.git/objects` only | Mateusz ("zwolnic 20gb", 2026-11-14) | approved |
| G-234 | v84 question 4: the bounded git calls of brief question 3 (a) to (c) | raise them as a separate finding through a new pragmatic review, admitted to the next version | brief question 3 (a) to (c) of `docs/audits/pragmatic-review-report-v84.md` only | Mateusz ("zglosic jako znalezisko pozostale ograniczone", 2026-11-14) | approved |

## Handoff
- Source: `Mateusz's answer of 2026-11-14 in this session's chat`
- Scope: none — this register decides no finding; it answers the v84 report's open operator questions
- State: `reviewed`
- Evidence: `d949855a6b64a39f2804419e5d5108c2023cb891`
- Next: `/pragmatic-review tools/ references/`
