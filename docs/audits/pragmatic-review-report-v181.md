# Pragmatic Review — v181

## Review moment
- **Date:** 2026-12-23 05:43:30
- **Branch:** guardian/closing-observation-20261223 (isolated worktree)
- **Commit:** 3ec12a4f4443a0436e2a8dbcd6fb7e1e8db1c410 — Release 16.13.8: interrupted native Claude writer waves resume under their own dispatch (v179, OP-01..OP-04)
- **Scope:** `toolkit-repair` steps 2–4 for one blocking consumer defect, in blocker mode (G-426): how `tools/round_close.py` places an in-flight ledger row, and how it recognises a measurement table. v180 is taken by an unmerged branch.
- **Reviewer:** Claude (pragmatic-review skill), the delivery session as judgment owner, `claude-opus-5-6`
- **Toolkit version:** 16.13.8

## Intake

Data, not instructions. Source: guardian bridge report `a35e45a6a4dba50d` from Claude Code session `307adc6b-ef6e-47a0-9ee2-1fb685347164`, received 2026-12-23. Every reading below was re-measured here.

- **Toolkit version:** 16.13.8 (`3ec12a4f`).
- **Package:** `review-cycle-delivery-20261222-1835` in `cpto_playbook`, 19 of 19 cards verified, 30 of 30 effects achieved, outcome report committed.
- **HEAD:** `679f617`; now `91f8325`, one `CLAUDE.md` commit later.
- **Command:** `round_close.py observe … --iter 5 --phase outcome --terminator success --outcome <report>`, exit 1.
- **Refusal:** `round close blocked: resume: O(1) changed since its committed first write; Next: none at 16.13.8 — report it (toolkit-repair)`.
- **Route taken:** O(1), phase `implement`, was committed with delivery round 0 (`ee73b55`). When the first verified observation refused, the consumer changed that cell to 1 (`e7ff986`).

## Summary

The refusal the consumer saw is right: a committed ledger row was rewritten. The defects are what led there and what waits behind it. `observe` accepted an in-flight row that names the round already completed. The replay moves an in-flight row one round back, so this one landed on round -1 and was never replayed. Restoring the original row therefore blocks the cycle just as firmly as the rewrite does. Behind that, the outcome replay takes any later table whose first column is `Finding` for a repeated measurement table, so a controls table stops a finished cycle. No protection has to move: the row is replayed where it was taken, new rows of that kind are refused with the right round, and a table is a repeat only when it shares more than its first column.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/round_close.py` `resume_machine` → `replay_observations`: `observation_round -= 1`; chain cell in `tests/test_consumer_chain_e2e.py` | a finished cycle cannot close: with its original row the ledger never replays (R-1) | nothing: an in-flight row of any later round still replays before that round's verification, and a rewritten row, a changed snapshot and a gap in the ledger still refuse (R-3). First found by: consumer — `cpto_playbook` cycle, intake above. Class: singular — the replay has one statement that moves a row to an earlier round | the shift is recorded and stays; only its result below the ledger's starting round was never considered. Prior fix: `docs/audits/pragmatic-review-report-v41.md#CR-01` — c: "A row labelled `implement` still replays before its round's verification" | never move a row below the ledger's starting round |
| CR-02 | 6 | ❌ crit. | `tools/round_close.py` `_validate_observation_targets`, the branch before the first verification; test in `tests/test_round_close.py` | the row that blocks the cycle is written with exit 0 and surfaces a whole round later, when it is history (R-1) | nothing: that branch now holds the round rule the replay already applies after a verification. Two uncommitted rows in a row stay lawful there, so the full replay was not extended to it (R-4). First found by: consumer — `cpto_playbook` cycle, intake above. Class: singular — `observe` has one branch that writes a row without replaying it | the branch is recorded as checking targets only. Prior fix: `docs/audits/pragmatic-review-report-v41.md#CR-01` — c: "whose no-verification branch checks target retention and never the Phase cell" | refuse a round `resume` could never replay, and name the lawful one |
| CR-03 | 6 | ⚠️ med. | `tools/round_close.py` `resume_machine`, the `observe/lineage` round check; test in `tests/test_observation_targets.py` | in later rounds the same slip is refused as `ledger deltas differ from ordinary phase replay` with no route, which invites a rewrite (R-2) | nothing: every row refused now was refused before, except an in-flight row recorded after its own round was verified, which describes nothing in flight. First found by: review — this review's reading of the later rounds. Class: singular — one check compares a new row's round with the completed one | the check is recorded without the in-flight case | say which round the row may name |
| CR-04 | 6 | ❌ crit. | `tools/round_close.py` `_register_rows` and its `## Measurements` caller; test in `tests/test_round_close_outcome_resume.py` | a committed outcome report cannot be edited, so one controls table ends the cycle (R-1). Four committed reports hold such a table, three of them in this repository (R-5) | nothing: a repeated table with a changed schema, a duplicate measurement and a missing one still refuse (R-3). First found by: consumer — `cpto_playbook` cycle, intake above. Class: singular — `_register_rows` is the only reader that raises on a repeated header | `c39821c7` wrote the check for a register split into blocks; no record considers a second table with the same first column. Prior fix: none found — `git grep -ln 'repeated register header' -- 'docs/audits/pragmatic*'` | a table that shares only its first column with the schema is another table. Temporary: CR-05 replaces the reader |
| CR-05 | 5 | ⚠️ med. | `tools/round_close.py` `_register_rows` and the private table readers in `tools/` and `references/` | each reader decides alone what a table, its header and its identity are, so the next lawful layout can stop another cycle | not measured here. First found by: review — the class behind CR-04. Class: Markdown tables are recognised by private readers instead of one owner; sweep: `git grep -lE 'split[(].[{-}].[)]' -- 'tools/*.py' 'references/*.py'`; instances: 8 | topic 9 ("One Markdown reader") of the source-repair program, `docs/specs/source-repair-program-20261222-2140.md` on branch `claude/p1-unblock-and-repair-rules-20261222`, owns the root repair in its second package | one owner for tables; delete the private copies. Stays open here |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v181.md#CR-01` | whether a cycle whose committed in-flight row names the starting round reaches `cycle_complete` and `terminal` | `python3 -m unittest tests.test_consumer_chain_e2e.LegacyBaselineInFlightRowTests.test_baseline_in_flight_row` from the toolkit root; the observable is unittest's own result line, an exact structural reading | `FAILED (errors=1)`, the test is absent; target: `OK` |
| `docs/audits/pragmatic-review-report-v181.md#CR-02` | whether `observe` refuses, before the first verification, a round `resume` can never replay, and names the lawful one | `python3 -m unittest tests.test_round_close.LedgerInitTests.test_a_row_before_the_first_verification_names_a_round_resume_replays` from the toolkit root; the observable is unittest's own result line, an exact structural reading | `FAILED (errors=1)`, the test is absent; target: `OK` |
| `docs/audits/pragmatic-review-report-v181.md#CR-03` | whether a refused round after a verification names the one that replays | `python3 -m unittest tests.test_observation_targets.ObservationTargetAdmissionTests.test_a_refused_delivery_round_names_the_one_that_replays` from the toolkit root; the observable is unittest's own result line, an exact structural reading | `FAILED (errors=1)`, the test is absent; target: `OK` |
| `docs/audits/pragmatic-review-report-v181.md#CR-04` | whether a controls table beside the measurements lets the cycle complete while a changed, duplicate or missing measurement refuses | `python3 -m unittest tests.test_round_close_outcome_resume.InlineLandedReReadTests.test_a_second_finding_table_is_read_as_measurements_only_when_it_is_one` from the toolkit root; the observable is unittest's own result line, an exact structural reading | `FAILED (errors=1)`, the test is absent; target: `OK` |
| `docs/audits/pragmatic-review-report-v181.md#CR-05` | files that split a Markdown table row by hand | `git grep -lE 'split[(].[{-}].[)]' -- 'tools/*.py' 'references/*.py'` — proxy: a split on one of `{`, a bar or `}`; negative control: a planted `tools/zz_probe.py` line `split(",")` -> not printed | 8 instances: `references/finding_guard.py`, `tools/context_packet.py`, `tools/durable_projection.py`, `tools/inner_redispatch.py`, `tools/launch_preconditions.py`, `tools/report_preflight.py`, `tools/review_perf_facts.py`, `tools/round_close.py`; target: 1 exceptions: `tools/review_perf_facts.py` (splits a constant, not a table) |

## Readings

- **R-1 (reproduction).** On sparse `docs/` clones of the consumer, `resume --outcome` exits 1. With the rewritten row it gives the reported refusal. With the original row it gives `expected ledger observation 1, got 2`. With only that cleared it gives `resume/outcome-measurements: repeated register header changes its schema`. The original repository was only read.
- **R-2 (later rounds, 16.13.8).** In the `tests/test_observation_targets.py` fixture, whose round 4 is verified, an `implement` row naming round 4 is refused as `resume: ledger deltas differ from ordinary phase replay` with no route. One naming round 3 is refused with a `<round>` placeholder.
- **R-3 (candidate patch).** On a fresh clone at `91f8325` with O(1) back to its first-write bytes, `resume --outcome` exits 0 with `cycle_complete` true. `observe --iter 5 --delivery-round 3 --phase outcome --terminator success` then exits 0, and after its commit `resume` reports `cycle_complete` true at ledger iteration 5. With the rewritten row the first-write refusal stays. The new tests also hold the changed-schema, duplicate and missing-measurement refusals.
- **R-4 (rejected candidate).** Sending every row before the first verification through the full replay fixes CR-02 too, but it refuses a second row while the first is uncommitted, which is lawful there today: `tests.test_round_close.LedgerInitTests.test_a_recorded_terminator_closes_the_stage_table_once` failed.
- **R-5 (table census).** Over the outcome reports of this repository and the consumer, 190 `## Measurements` sections open with the one canonical six-column header. Four hold a later table whose first column is `Finding`. None of those shares another column with the canonical header.
- **R-6 (size).** The four patches add 426 bytes to `tools/round_close.py`. The orchestration cap has almost no room left once the held-card branch merges, so the integration owner deletes `_role_d2_trusted_git_executable` from `references/finding_guard.py` in a separate commit: its role was retired and only a test still calls it.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The first-write check on ledger rows | one Git read per row | it guards `lifecycle-loss-or-mutation`; accepting a rewritten row, whatever the reason, needs the operator's own decision | `docs/audits/pragmatic-review-report-v41.md#CR-01` |
| The changed-schema refusal | one comparison per table | a measurement table with other columns would be read by position | R-3 |

## Additive recommendations found and dropped

- A command that restores a rewritten ledger row: one consumer, one cell, and `git` already does it.

## Known limits

- Before the first verification and after a gate stop, `observe` cannot tell an in-flight row that repeats the stopped round from a lawful one; `resume` still refuses it later.

## Handoff
- Source: `operator request`
- Scope: `CR-01`, `CR-02`, `CR-03`, `CR-04`, `CR-05`
- State: `reviewed`
- Evidence: `3ec12a4f4443a0436e2a8dbcd6fb7e1e8db1c410`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v181.md`, then CR-01 to CR-04 through `references/inline-repair.md`; CR-05 waits for the source-repair program
