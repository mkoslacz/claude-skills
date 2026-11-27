# Operator decisions — v117 ships first, as the 16.12.29 hotfix from main

**Generated:** 2026-11-27 12:22:14
**Source:** Mateusz's answer in this session's chat on 2026-11-27, quoted verbatim: "hotfix", to the choice between a hotfix carrying only v117 for the stalled consumer cycle cr-v4-cycle and waiting for the whole 16.12.29 of the development branch `claude/delivery-overhead-cuts-20261013`; his "D1-A" and "D2-A" (G-340, G-341, recorded on that branch) confirmed both fixes as `landed` P1 repairs
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-hotfix-16129`, branch `claude/hotfix-16129-v117`, head `a5a7fedcb757fa38d787f7053f8a7861c47a1012`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-344 | When and from which base do `docs/audits/pragmatic-review-report-v117.md#CR-01` and `#CR-02` ship? | now, as 16.12.29, a hotfix from main `f87a8f9f` carrying only `docs/audits/pragmatic-review-report-v117.md` and its two fixes in one `--commit-index --targeted-gate` commit (P1); the development branch's work (guardian unattended start, hook and interpreter, v115, v116) follows as 16.12.30; the `landed` rows stay on the development branch's G-340 and G-341 | the commit below and the 16.12.29 release | Mateusz ("hotfix", 2026-11-27) | approved |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v117.md`
- Scope: none
- State: `reviewed`
- Evidence: `a5a7fedcb757fa38d787f7053f8a7861c47a1012`
- Next: `none`
