# Specification — run-wave readability: per-wave stage rows and per-agent report files

**Toolkit version:** 16.12.97
**Target:** plumbrule toolkit at `6beaaa4a`: `tools/round_close.py` (stage table), `tools/wave_driver.py` (`prepare`, writer brief, `close-round`), `tools/inner_redispatch.py` (`admit`), `tools/workflow_codex.py` (executor wrapper, `run-wave`)
**Input:** operator, guardian session, 2026-12-19 ~22:45 CET, verbatim: "Run-status (intake 20261219-2145): dostarcz wersję fallback, czyli wiersze w tabeli etapów przy starcie i końcu fali plus raport końcowy agenta w <wave>/reports/<agent>.md, bez osobnego pliku statusu. Wydanie minor." Earlier relayed words (context only): "…a jak uproscic aby bylo czytelne i nie bylo kruche?". Operator answers to this draft, guardian session question dialog, 2026-12-19, verbatim: P1–P4 "Accept all four (Recommended)"; Q1 "B: skip with a warning (Recommended)". References: intake `.plumbrule/tmp.noindex/evidence/20261219-2145-run-status-readability/intake.md` (only its fallback); `docs/audits/pragmatic-review-report-v174.md` `## Priced and kept` (binding design input).
**Release class:** minor, decided by the operator ("Wydanie minor.")
**Status:** agreed — not a lifecycle artifact; promoted to `docs/audits/operator-findings-20261219-2310-rw-run-wave-readability.md`

## Asked for

1. **Stage-table rows at wave start and wave end, written by the toolkit.** Acceptance:
   - After `wave_driver.py prepare` reserves wave *k* of a guide whose cycle has a `-stages-` table, the guide's latest row shows the wave in flight. It names wave *k* of *n* (*n* = the number of waves in the guide's execution plan), the ledger's dispatch label and the run directory.
   - After `wave_driver.py close-round` exits 0 for wave *k*, the latest row names the same wave, dispatch and run directory, and shows the wave as collected.
   - The stage table alone shows which guide, which wave of how many, which run directory and dispatch, and whether the wave is in flight or collected. No ledger, run-directory or transcript lookup and no hand `stage-row` call are needed.
   - Not fragile: a missing table, or a row the table's rules refuse, changes no outcome of `prepare`, the reservation, `close-round`, `collect`, a gate or a verdict. The command's JSON names the skipped row and the reason.
2. **Each agent's final report at `<run_dir>/reports/<agent-slug>.md`.** Acceptance:
   - Every writer agent of a wave, whether a Claude Workflow writer or a delegated Codex executor, gets the file once it finishes. It does not wait for the wave's other agents and lands before `close-round`. `<agent-slug>` is the agent's slug (`agent{n}-workstream-{ws}`), the same one `briefs/` and `records/` use.
   - The file holds that agent's final workstream report; for Codex, its published `.out`.
   - Not authoritative: `collect`, `close-round`, readiness and verification never read `reports/`. A missing, partial or differing file changes no record, gate or verdict; `records/` and `terminal-records.json` remain the authority.
   - No separate status file is created.
3. **Wave detail as a fixed-format suffix on `**in flight**` in the `impl` cell** (accepted P1). Example: ``**in flight** — wave 1 of 2 launched · dispatch `b17-r2-wave1` · run `.plumbrule/tmp.noindex/waves/b17-r2` ``, later `… collected …`. `STAGE_STATUS_SHAPE` admits exactly this format, so `stage-row` and `observe` still check every cell. No new column is added and no new status word is introduced.
4. **Moves between two in-flight cells are allowed** (accepted P2). `stage_row` admits a move from one `**in flight**` cell to another; owed → in flight → done stays one-way, so R3 is unchanged.
5. **Which commit carries each row** (accepted P3).
   - Start row: inside the reservation commit `prepare` makes through `inner_redispatch.admit`, with the ledger and the stage table as its declared paths. It is never a second commit. A retried `prepare` that reuses an unspent reservation writes nothing, and hunt and `--reserve` write no row.
   - End row: one docs-only commit through the dispatcher's `--commit-index` route, as the last step of a `close-round` that exited 0. A row identical to the latest one writes nothing. If anything fails, the table goes back to its committed bytes, so no unstaged row is left behind.
6. **Who writes `reports/`** (accepted P4). `prepare` creates `<run_dir>/reports/` beside `briefs/` and `records/`.
   - Claude Workflow writer: the brief's `## Return this workstream report` gains one line: write the same text verbatim to the absolute `reports/<slug>.md` path before returning, and if the write is refused, skip it and return anyway. The delegated Codex executor's brief leaves this line out.
   - Delegated Codex executor: the detached wrapper (`workflow_codex.run`) copies `.out` verbatim right after it publishes `.done`. `run-wave`'s branch for a wrapper that has gone and `rebind` also publish `.out`, so they copy at the same point. The slug is the stem of the spec's `record` path (`records/<slug>.jsonl`), so no field is added to the spec. Copy errors are ignored.
7. **A later delivery round of the same guide** (Q1, operator answer B). Once `impl` reads `done — <report>`, the wave-start row is skipped and a warning names it in the command's JSON. R3 is unchanged.

## Proposed (not asked for)

None open. The operator accepted P1–P4, and they now sit under `## Asked for` as items 3–6.

## Open questions

None. Q1 was answered as (B) and is recorded as item 7.

## Out of scope

- A separate run-status file or JSON projection (intake P1): declined ("bez osobnego pliku statusu").
- A new status vocabulary or phase CLI (intake P2: specifying, specified, …): declined; `**in flight**` is reused.
- Dispatch-identity changes: `execution_budget.dispatch` and `--run-id` stay two separate names, and the row names both (v174).
- Any reader of the stage row or of `reports/` parsing Workflow transcripts (`agent-*.jsonl`).
- `collect`, close, readiness or verification reading `reports/`.
- Stage rows for a standalone guide (no Parent cycle, so no stage table), rows for waves that have already run, and edits to existing tables.
- Moving run directories out of a cycle's worktree (the third gap in the intake's G2), and the operator's status-line reader outside this repository.
- A separate route for agy writers: they get the same brief line as Claude writers, and no separate acceptance is claimed for them.
