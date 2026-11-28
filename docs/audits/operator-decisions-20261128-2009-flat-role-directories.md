# Operator decisions — flat role directories: Mateusz's answers and the promotion's defaults

**Generated:** 2026-11-28 20:09:35
**Source:** Mateusz's answers in this coordinator session on 2026-11-28 to /guide-me walkthroughs D4, D5 and D6, quoted verbatim per row; the source report `docs/audits/operator-findings-20261128-2007-flat-role-directories.md`
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `af650d0f9f31af4e8339d925b4c3fd83a853901f`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-371 | Should the layout rule detect a flat bag of files inside one role directory (D4); flag a role directory with N or more direct files and no subdirectory regardless of names (D5); drop role words before keying file names (D6)? | "D4-A"; "D5-A z warunkiem 20" (threshold 20 direct files); "D6-A" | `docs/audits/operator-findings-20261128-2007-flat-role-directories.md#OP-01`, `docs/audits/operator-findings-20261128-2007-flat-role-directories.md#OP-02` | Mateusz | approved |
| G-372 | The promotion's open questions (one tool `tools/layout_census.py`; stem split and key rule; a feature is a key on three or more direct files; two or more features covering at least half the directory; the derived six-file floor; the twelve role words; "no subdirectory" over tracked paths; one departure kind under G-314; the grouping proposal in `## Recording`; the writer records and does not refuse; only `canonical-layout.md` grows; severities medium and low); P1 not promoted | the recommended defaults as written in the source report | `docs/audits/operator-findings-20261128-2007-flat-role-directories.md` | coordinator in continuous mode; for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261128-2007-flat-role-directories.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `af650d0f9f31af4e8339d925b4c3fd83a853901f`
- Next: `none`
