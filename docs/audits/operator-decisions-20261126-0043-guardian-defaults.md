# Operator decisions — guardian mode: the promotion's open questions, defaulted in continuous mode

**Generated:** 2026-11-26 00:43:15
**Source:** the promotion of `docs/audits/operator-findings-20261126-0005-guardian-mode.md` left four operator questions; Mateusz asked for continuous mode on 2026-11-25 ("pracuj w trybie ciaglym, ide spac"), so the coordinator takes each recommended default; for Mateusz's review
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `bb1ca7d8ca3d05c356881aba214149d2e5cb93ae`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-295 | One guardian per toolkit folder per runtime (`plumbrule-guardian` and `plumbrule-guardian-codex`), since the two runtimes' channels cannot reach each other? | yes (recommended default); G-290 itself stays as recorded | that rule | coordinator in continuous mode; for Mateusz's review | approved |
| G-296 | May the Codex guardian restart the shared app-server daemon to enable Remote Control? | no: it reports `remote control: unavailable — shared daemon` (recommended default) | that rule | coordinator in continuous mode; for Mateusz's review | approved |
| G-297 | What does a non-owner's pull request carry? | the fix, its tests and the toolkit lifecycle artifacts that close it, never consumer content (recommended default) | that rule | coordinator in continuous mode; for Mateusz's review | approved |

## Handoff
- Source: `docs/audits/operator-findings-20261126-0005-guardian-mode.md`
- Scope: `none`
- State: `reviewed`
- Evidence: `bb1ca7d8ca3d05c356881aba214149d2e5cb93ae`
- Next: `none`
