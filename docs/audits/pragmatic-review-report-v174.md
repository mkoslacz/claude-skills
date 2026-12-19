# Pragmatic Review — v174

## Review moment
- **Date:** 2026-12-19 22:18:19
- **Branch:** main
- **Commit:** 9228e6f641ce3bb85378cad8b1c08c64cb270c18 — Release 16.12.97: Packages B-17, RS run-state readability, and B-18 subtractive simplification
- **Scope:** run-state readability during a wave — `tools/round_close.py` stage table (`STAGE_COLUMNS`, `STAGE_STATUS_SHAPE`, `stage_row`), `tools/wave_driver.py` `prepare`/launch/`collect`, the writer brief's `## Return this workstream report` step, `tools/workflow_codex.py` executor markers, and the `.plumbrule/tmp.noindex/waves/<run>/` layout
- **Reviewer:** Claude (pragmatic-review skill), run by the guardian session
- **Toolkit version:** 16.12.97

Intake: `.plumbrule/tmp.noindex/evidence/20261219-2145-run-status-readability/intake.md`, guardian
request `3c0b56d7a4cfce60`, received 2026-12-19 ~21:45 CET from session
`c9aedeab-6127-4143-a7b4-9cf45e7b0e08`. Operator direction typed in the guardian session
2026-12-19 ~22:45 CET, verbatim: "Run-status (intake 20261219-2145): dostarcz wersję fallback,
czyli wiersze w tabeli etapów przy starcie i końcu fali plus raport końcowy agenta w
<wave>/reports/<agent>.md, bez osobnego pliku statusu. Wydanie minor."

## Summary

The directed change is additive, so this lens asks only which existing machinery the addition must
reuse rather than duplicate. Three mechanisms already carry part of the job: the stage table's
`**in flight**` status (in the vocabulary since `d105e428`, written by hand in one 2026-10-09 table
and never by a tool), the ledger's `## Internal dispatch cost` reservation row committed at every
wave start, and `tools/workflow_codex.py`'s per-executor `.out`/`.done` markers, which already make
a delegated Codex agent's completion observable on disk the moment it ends. The smallest
non-fragile shape writes the wave-start stage row inside the existing reservation commit, reuses
`**in flight**`, and has the delegated runner — not the sandboxed executor — copy `.out` into
`reports/`. No existing machinery earns removal under the admission gate, so this report emits no
finding.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| `docs/cycle-state/worker-reports/` | 34 files, `ls docs/cycle-state/worker-reports \| wc -l`; no writer, `grep -rn worker-reports tools references` prints nothing; last written `04bc42b2` (2026-09-07) | committed reports cite these paths, so deleting them breaks immutable refs (refused) | `grep -rln worker-reports docs` lists 10 committed reports, e.g. `docs/audits/pragmatic-review-report-v2.md` |
| `tools/workflow_codex.py` `.out`/`.done` per-executor markers | published by the detached wrapper at executor end (`_publish(Path(prefix + ".done"), …)`) | already the on-disk completion signal for delegated Codex executors; a `reports/<agent>.md` written by a `workspace-write` executor outside its worktree would be a second mechanism for one job, so the runner that observes `.done` is the survivor and copies `.out` | `tools/workflow_codex.py` `.done` publication and reattach rule; CLAUDE.md "a delegated runtime never commits" |
| Ledger `## Internal dispatch cost` reservation row | one committed row per wave at `prepare` (e.g. `6822b8b3`, 6 lines) | it is the committed wave-start record and owns budget identity; the wave-start stage row belongs inside the same reservation commit, never a second commit | `references/execution-cost-controls.md` "Never reuse a dispatch ID or relaunch a batch whose execution started" |
| Two hand-supplied names for one wave: `execution_budget.dispatch` and `--run-id` | the reported `b17-r2-wave1` ledger label vs the `b17-r2` directory (`docs/cycle-state/review-cycle-delivery-20261219-0820-ledger-20261219-0832.md`) | dispatch IDs carry the budget's no-reuse rule (`ee103dad`); collapsing them changes budget identity, which is beyond the directed scope. Naming the run directory in the wave stage row removes the reader's inference without touching identity | `references/execution-cost-controls.md` lines on dispatch IDs; `git log -S` on `REQUEST_FIELDS` → `ee103dad` |
| `STAGE_STATUS_SHAPE` (`**owed**`, `**in flight**`, `done — …`) | one regex, 1 line | reuse `**in flight**` for the wave rows instead of a new status vocabulary; the operator declined the new vocabulary | `references/continuous-mode.md` `stage-row` paragraph; operator direction above |
| `.plumbrule/tmp.noindex/waves/<run>/records/` and `terminal-records.json` | written at `collect` only | they are the authoritative collection evidence; `reports/<agent>.md` stays a non-authoritative early copy that `collect` never reads, so a missing or partial file can never block or change a verdict | `tools/wave_driver.py` `collect_and_write`, `retain_workflow_records` |

## Additive recommendations found and dropped

- Stage-table rows at wave launch and collect, and `<wave>/reports/<agent>.md` per agent — the
  operator-directed delivery; routed to an operator-findings source report, not carried here.
- A per-cycle run-status JSON projection and a closed status vocabulary (intake P1/P2) — declined by
  the operator ("bez osobnego pliku statusu").

## Handoff
- Source: `operator request`
- Scope: none
- State: `reviewed`
- Evidence: `9228e6f641ce3bb85378cad8b1c08c64cb270c18`
- Next: none
