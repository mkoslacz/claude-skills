# Operator decisions — 16.12.30 ships the development line now; the unattended-start reader IV-01 follows

**Generated:** 2026-11-27 15:03:51
**Source:** Mateusz's answer in this session's chat on 2026-11-27 to a /guide-me walkthrough, quoted verbatim: "D1-B"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `ca6c3485e17b8eef97be92e6d4074cf322acf42c`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-348 | `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261127-1357.md#IV-01` (IMPL-2's `OP-02g` reader compares the exact spawn argv that `c45838277997b590c52d3743db36e3d3fab46a6c` changed; product unchanged) leaves IMPL-2 `partial`. Repair it before the release, release now, or hold? | "D1-B": release 16.12.30 now from this branch with what is verified; the adjudicated reader (`docs/readings/gu_op02g.py`, the IV's Recommendation) and IMPL-2's re-measurement follow after the release; this supersedes the single-release ordering of G-332 for this branch | the 16.12.30 release and the order of the remaining work | Mateusz ("D1-B", 2026-11-27) | approved |

## Handoff
- Source: `docs/impl-guides/operator-findings-20261126-1719-guardian-unattended-impl-guide-20261126-1835-verify-report-20261127-1357.md`
- Scope: none
- State: `reviewed`
- Evidence: `ca6c3485e17b8eef97be92e6d4074cf322acf42c`
- Next: `none`
