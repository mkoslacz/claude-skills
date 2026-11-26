# Operator decisions — canonical source layout: Mateusz's answers and the promotion's defaults

**Generated:** 2026-11-27 00:05:57
**Source:** Mateusz's answers in this coordinator session on 2026-11-26 to two /guide-me walkthroughs of the draft specification `docs/specs/canonical-layout-20261126-2126.md` (off-tree), quoted verbatim per row; the source report `docs/audits/operator-findings-20261126-2225-canonical-layout.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `a8418e673d9186d9b1d673f2c3e4556d396ff240`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-312 | How does the check behave without web access? | "Review zawsze ma dostęp do sieci": the check assumes web access; P2 (an offline branch) is dropped; an unreadable official page fails that check by name | `docs/audits/operator-findings-20261126-2225-canonical-layout.md` | Mateusz | approved |
| G-313 | Is the relay from cr-v4-cycle his request (a technology-agnostic canonical-layout check in planning, verification and the code-review family)? | "D1-A": yes | `docs/audits/operator-findings-20261126-2225-canonical-layout.md` | Mateusz | approved |
| G-314 | When is a departure a finding? | "D2-C": every unrecorded departure; medium when one of the four navigability questions (views, data layer, shared vs per-feature, per-flavour/brand) has no single answer, low otherwise | `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-01` | Mateusz | approved |
| G-315 | What carries implementation? | "D3-A": one clause in `impl-guide` Step 2 item 5 (+64 B); no worker-protocol clause | `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-02` | Mateusz | approved |
| G-316 | Where does a file added to a departing tree go? | "D4-A": where the host already keeps that role when it keeps it in one place; otherwise where the rule puts it | `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-01`, `#OP-02` | Mateusz | approved |
| G-317 | Do partial code reviews carry the check? | "D5-A": they inherit it through convention fit (0 B); no review-areas bullet | `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-01` | Mateusz | approved |
| G-318 | Which extras? | "D6-A": P4 (learn-project records the layout source and census), P5 (kickstart builds the first structure from the stack's documentation) and P6 (the NOP tree as the closing acceptance); P7 deferred | `docs/audits/operator-findings-20261126-2225-canonical-layout.md#OP-03`, `#OP-04`, the goal-level acceptance | Mateusz | approved |
| G-321 | The promotion's five open questions | keep D3-A with the two-pass context re-record it owes (the +64 B moves the recorded mandated-delivery figures); P1's exclusion of `docs/plumbrule/repo-conventions.md` and P3 (pricing both repairs) are not promoted; the closing reading that opens the fresh review report's Findings table counts as names-only; G-312 recorded as above (recommended defaults) | `docs/audits/operator-findings-20261126-2225-canonical-layout.md` | coordinator in continuous mode ("ide spac wiec pracuj w trybie ciaglym"); for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261126-2225-canonical-layout.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `a8418e673d9186d9b1d673f2c3e4556d396ff240`
- Next: `none`
