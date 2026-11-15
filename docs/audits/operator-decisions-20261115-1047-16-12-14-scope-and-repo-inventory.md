# Operator decisions — 16.12.14 scope, a one-time repository inventory, and v87 routes

**Generated:** 2026-11-15 10:47:00
**Source:** Mateusz's answers in this session's chat on 2026-11-15 to two /guide-me walkthroughs, quoted verbatim: "D1-A / D2-A / D3-C" and then "all-recommended" (recommended options: D4-A, D5-A, D6-A)
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `f245436b6d7fd2f4c29d8408fba488c9e21aebdf`

## Context

`docs/audits/pragmatic-review-report-v86.md` and `docs/audits/pragmatic-review-report-v87.md` trace reviewer comments on the SPA and Litoralul merge requests ("logic reinvented, outside the repository's conventions, not using its libraries") to the toolkit: an optional reuse line on the card, duplication findings that emit no `IV-nn`, a verifier that reads only `CLAUDE.md`, and a planner step that learns conventions from the changed module rather than the repository. The operator asked whether a cycle in a repository with no toolkit history should run `learn-project` first, weighing a one-time cost against days of rework after a rejected merge request. Both reviews found `learn-project` as it stands inventories none of the missing facts (which capability each declared library already provides, framework components in use, role suffixes, where shared helpers and enums live) and writes the team-owned `CLAUDE.md`.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-244 | Scope of the next patch version 16.12.14 | wait: one release carrying the v85 package and the v86 package (including the v87 carry-overs below) | 16.12.14 | Mateusz ("D2-A", 2026-11-15) | approved |
| G-245 | A one-time repository inventory when a cycle starts in a repository with no toolkit history | yes: the first cycle in such a repository runs a corrected `learn-project` discovery that records the declared dependencies with the capability each already provides, the framework components in use, the role-suffix census and the locations of shared helpers and enums, into a toolkit-owned `docs/plumbrule/repo-conventions.md` (never the team's `CLAUDE.md`); every guide cites it, and a card that creates a new module states why the repository's existing library or component does not suffice; delivered as a card of the v86 package | `learn-project/SKILL.md`, the cycle entry and `impl-guide/SKILL.md` citation; v86 package | Mateusz ("all-recommended", D4-A, 2026-11-15) | approved |
| G-246 | Route for `docs/audits/pragmatic-review-report-v87.md#CR-01` | inline repair, closed `landed` | `docs/audits/pragmatic-review-report-v87.md#CR-01` only | Mateusz ("all-recommended", D5-A, 2026-11-15) | approved |
| G-247 | Widen the template line that reads only the changed module | yes: `references/claude-md-template.md`'s "Read existing code in the module you're modifying" also names the host code outside it, in the same card as G-241 | that line, v86 package | Mateusz ("all-recommended", D6-A, 2026-11-15) | approved |
| G-248 | Free more disk by deleting tool caches outside the repository | no: nothing outside the toolkit's own work root is deleted | host caches | Mateusz ("D3-C", 2026-11-15) | approved |

## Handoff
- Source: `Mateusz's answers of 2026-11-15 in this session's chat`
- Scope: none — this register decides no finding; it scopes 16.12.14 and routes the v87 review
- State: `reviewed`
- Evidence: `f245436b6d7fd2f4c29d8408fba488c9e21aebdf`
- Next: `/impl-guide docs/audits/pragmatic-review-report-v86.md low --goal`
