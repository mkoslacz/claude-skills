# Operator decisions — 16.6.0: repair attempt 2's wave 2 close and its wave 3

**Generated:** 2026-10-23 11:35:57
**Source:** operator instructions in session, 2026-10-23 (Mateusz): "a te wady toolkitu tez naprawisz po sprawdzeniu przez pragmatic review?" and "To nie zapomnij tego zrobić w tej sesji na koniec"; the 2026-10-22 rule of G-48; standing instruction "nie pytaj tylko działaj"
**Target:** `/Users/botmateusz/workspaces/claude/claude-skills-overhead-cuts`, branch `claude/delivery-overhead-cuts-20261013`, head `ac5458f0cb01ba9e9d20b3187d15cab3fb901159`

## Context

Repair attempt 2's wave 2 (`c16-r2-w2`) integrated sixteen commits. Its close needed the G-58/G-60 collect adoption of Agent 2's out-of-ownership paths and two integration repairs before its lane could run; `docs/audits/pragmatic-review-report-v8.md` judged both and the round's other measured costs.

## Decisions

| Decision | Question | Answer | Approved scope | Operator | Status |
|---|---|---|---|---|---|
| G-61 | How do `docs/audits/pragmatic-review-report-v8.md`'s rows enter this cycle? | as a wave 3 of repair attempt 2, before its final close | `IMPL-22`'s owner, Agent 5 (wave 3), carries `IMPL-22` as the measure-only card G-56 made it (no product byte; the G-55 reader) with v8 `CR-01`..`CR-03` as approved criteria (`wave_driver.py prepare --decisions`), each its own commit; paths outside Agent 5's ownership are adopted at collect. Each row closes `landed`, as G-58. Wave 3 closes with `--final`, so one independent verification covers v6, v7 and v8. This replaces G-56's orchestrator measurement of `IMPL-22`. | Mateusz (quoted above) | approved |
| G-62 | `close:honouring` refused `no runtime for agent1-workstream-B.launcher.attempt-2.jsonl`: `retain` keeps each relaunched launcher as `<stem>.launcher.attempt-N.jsonl`, and `tier_honouring.collect_record_paths` read those as launches. Fix now? | yes, as an integration repair | `9843113a` (`tools/tier_honouring.py`, 3 lines, and one test in `tests/test_tier_honouring.py`): the kept-record filter also drops a kept stage record's `.attempt-N` history. No card owns the file and the wave could not close without it. v8 judged it the right minimal fix with no new row; it closes as `landed` with v8's other rows. | Mateusz (G-48; standing instruction) | approved |
| G-63 | v6 `CR-02` (`6d55d1a0`, attribution from the commit subject) turned 16 tests red in modules no card owns. Repair them? | yes, as an integration repair | `2a46f245`: fixture commits in `tests/test_workflow_codex.py` and `tests/test_delegated_pipeline_integrity.py` name their cards in the subject; every refusal they assert is kept, and the one changed expectation is the Commit-cell check CR-02 deletes. v8 accepts the cause (its v6 row's unread breakage cell) with no new rule. | Mateusz (standing instruction; recommended option) | approved |

## Handoff
- Source: `operator instructions in session, 2026-10-23`
- Scope: none — this register decides no finding; it admits v8 to repair attempt 2 and records two integration repairs
- State: `reviewed`
- Evidence: `ac5458f0cb01ba9e9d20b3187d15cab3fb901159`; `docs/audits/pragmatic-review-report-v8.md`
- Next: `wave_driver.py prepare` wave 3 `--cards IMPL-22`
