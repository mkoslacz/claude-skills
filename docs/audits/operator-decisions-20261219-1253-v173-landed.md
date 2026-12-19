# Operator decisions — v173 CR-01 and CR-02 admitted into 16.12.96, repaired by direct commit and closed landed

**Generated:** 2026-12-19 12:53:47
**Source:** Mateusz's answers in the plumbrule guardian session on 2026-12-19. For CR-02's launch mode, typed before the route question: "Wytyczna operatora (Mateusz) dla D2 (guardian_host.py / tryb uprawnień guardiana): nie zwężaj spawnu guardiana do default (manual). Domyślnie dla użytkowników repozytorium guardian ma uruchamiać się w trybie auto (i bridge ma akceptować auto), a lokalnie na naszej maszynie (np. przez ~/.config/plumbrule/config.json — ustaw od razu dla tej maszyny) ma być możliwość uruchomienia guardiana w bypassPermissions. Zastosuj tę wytyczną zanim zrobisz release." For the route, the selected option "P1 + landed (Recommended)": "Same as v172/G-458: --commit-index --targeted-gate, a landed row for CR-01 and CR-02 (G-459), then the full release gate, patch release 16.12.96 under G-287, ./install.sh, and a hand-back telling the consumer to re-run its exact close-round --final with no evidence change."
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills/.plumbrule/tmp.noindex/worktrees/subagent-handback-20261219`, branch `guardian/subagent-handback-20261219`, head `ba1d976759292dfe2a864258f2a4c109f9f5f29b`

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-459 | Route and closure for `docs/audits/pragmatic-review-report-v173.md#CR-01` and `#CR-02` | admitted into the 16.12.96 hotfix; repaired by the P1 route of `references/inline-repair.md` (`--commit-index --targeted-gate`, outside the inline bound: three source files and the guardian contract); both closed `landed`; CR-01 carries the `handback-writer` `CHAIN_MATRIX` cell in both layouts | the delivery commit below and its two `landed` rows | Mateusz, in the guardian session | approved |
| G-460 | Which permission mode a fresh Claude guardian launches in | never narrowed to `default` and never copied from the caller: optional `guardian.permission_mode` in `${XDG_CONFIG_HOME:-~/.config}/plumbrule/config.json`, `auto` or `bypassPermissions`, `auto` when omitted; the bridge admits `auto` callers; this host's configuration sets `bypassPermissions` | `tools/guardian_host.py`, `references/guardian-mode.md` §5, D8-A and the Safety boundary in the delivery commit below, and this host's `~/.config/plumbrule/config.json` | Mateusz, in the guardian session | approved |

## Finding decisions

| Finding | Decision | Confirmed by | Reason | Revisit when | Delivery commit | Read how | Value at decision |
|---|---|---|---|---|---|---|---|
| `docs/audits/pragmatic-review-report-v173.md#CR-01` | landed | Mateusz (G-459) | landed (G-459): a Workflow writer ending its turn with `SubagentHandback` is a completed transcript whose report is the final text; the duplicate `_claude_returned` predicate is deleted, so the writer terminal receipt reads the one owner; a cut-off, error, foreign-tool or non-ending handback still reads incomplete | the harness gives a Workflow agent another way to end its turn, or a final-reply predicate is restated outside `wave_driver` | `ba1d976759292dfe2a864258f2a4c109f9f5f29b` | the `## Expected effects` `Read how` of `docs/audits/pragmatic-review-report-v173.md#CR-01`, unchanged: its `python3 -c "import ast,pathlib as P;…"` sweep of functions comparing `.get('stop_reason')` with `'tool_use'`, from the toolkit root | At `ba1d976759292dfe2a864258f2a4c109f9f5f29b^`: `tools/claude_models.py:353`, `tools/protected_runtime_record.py:1355`, `tools/terminal_owner.py:1724`, `tools/wave_driver.py:3271` (4 instances). At `ba1d976759292dfe2a864258f2a4c109f9f5f29b`: `tools/claude_models.py:353`, `tools/terminal_owner.py:1724`, `tools/wave_driver.py:3320` (3 instances; target 3, the review's named exceptions, the owner moved by its new helper). |
| `docs/audits/pragmatic-review-report-v173.md#CR-02` | landed | Mateusz (G-459, G-460) | landed (G-459, G-460): the guardian bridge admits a Claude caller in `auto` mode, and a fresh Claude guardian launches in its configured `guardian.permission_mode`, `auto` by default, never the caller's mode; an unrecorded mode and an invalid setting still refuse | Claude Code adds another permission mode, or the guardian launch mode changes again | `ba1d976759292dfe2a864258f2a4c109f9f5f29b` | the `## Expected effects` `Read how` of `docs/audits/pragmatic-review-report-v173.md#CR-02`, unchanged: its `python3 -c "import ast,pathlib as P;…"` sweep of literal mode lists holding `dontAsk` but not `auto`, from the toolkit root | At `ba1d976759292dfe2a864258f2a4c109f9f5f29b^`: `tools/guardian_host.py:178`, `tools/terminal_owner.py:1477` (2 instances). At `ba1d976759292dfe2a864258f2a4c109f9f5f29b`: `tools/terminal_owner.py:1477` (1 instance; target 1, the review's named exception). |

## Handoff
- Source: `docs/audits/pragmatic-review-report-v173.md`
- Scope: `docs/audits/pragmatic-review-report-v173.md#CR-01`, `docs/audits/pragmatic-review-report-v173.md#CR-02`
- State: `reviewed`
- Evidence: `ba1d976759292dfe2a864258f2a4c109f9f5f29b`
- Next: `none`
