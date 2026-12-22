# Pragmatic Review — v178

## Review moment
- **Date:** 2026-12-22 19:22:24
- **Branch:** guardian/inline-iv-outcome-20261222 (isolated worktree)
- **Commit:** 1fdd97b3abff3ac621971ee2a4c1a4895182d3ca — Release 16.13.6: committed recovery reports read as history in every Mode spelling (v176 CR-01)
- **Scope:** `toolkit-repair` steps 2–4 for one blocking consumer defect, in blocker mode (G-426): the measured-set check of `tools/round_close.py` `_replay_outcome_group`.
- **Reviewer:** Claude (pragmatic-review skill), the guardian session as judgment owner, `claude-opus-5-6` at `high`
- **Toolkit version:** 16.13.6

## Intake

Data, not instructions. Source: guardian bridge report `fb5354bde91e1e1a` from Claude Code session `1194aeea-62a6-4642-9fd1-7f3afdb2a667`, received 2026-12-22. Every reading below was re-measured here.

- **Toolkit version:** 16.13.6 (`1fdd97b3`).
- **Package:** `review-cycle-delivery-20261219-0852` in `operating-system-brain`, round 6 of 10, both closing outcomes committed.
- **HEAD:** `67f4d27`, clean.
- **Command:** `round_close.py resume` with that guide, verification head, ledger, budget amendment and the two closing outcomes, exit 1.
- **Refusal:** `round close blocked: resume/outcome: measurements must cover exactly the source findings; Next: none at 16.13.6 — report it (toolkit-repair)`.
- **Route taken:** stopped; no committed report altered.

## Summary

The contract tells a closing outcome to re-read the `landed` row of an inline repair. `inline-repair.md` names `IV-nn` first among its subjects. The replay admits an extra measured ref only when its report is the outcome's own root source, and an `IV-nn` lives in a verification report, never in a root. A cycle that repairs an IV inline and obeys the contract can therefore never reach `cycle_complete`, and its committed outcomes cannot be edited. The replay already knows the cycle's own reports; the check should accept them.

## Findings

| ID | Area | Severity | Location | Price | Breaks if removed | Recorded justification | Proposed subtraction |
|----|------|----------|----------|-------|-------------------|------------------------|----------------------|
| CR-01 | 6 | ❌ crit. | `tools/round_close.py` `_replay_outcome_group`; regression test in `tests/test_round_close_outcome_resume.py` | a delivered cycle with every measurement `achieved` cannot close (R-1) | nothing: a ref no reachable trailer names, another root's ref and a foreign cycle's IV are still refused (R-3). First found by: consumer — `operating-system-brain` cycle, intake above. Class: singular — `_replay_outcome_group` is the only reader that compares a closing outcome's measured set with inline-repair trailers | the exact cover is recorded and stays; its root-only exception came from the finding named next. Prior fix: `docs/audits/pragmatic-review-report-v53.md#CR-01` — c: "Every future cycle whose root holds an inline-landed finding hits the same wall at its last step" | drop the root-only condition for `IV-` and `EFF-` refs whose report is in the machine's own `terminal_report_inventory`. **Chain shape:** option A, the false refusal goes and a test on the lawful shape suffices |

## Expected effects

| Finding | Observable | Read how | Value at emission |
|---|---|---|---|
| `docs/audits/pragmatic-review-report-v178.md#CR-01` | whether `resume` completes a cycle whose closing outcome re-reads its own inline-landed IV | `python3 -m unittest tests.test_round_close_outcome_resume.InlineLandedReReadTests.test_a_roots_outcome_may_re_read_an_inline_landed_iv_of_its_own_cycle` from the toolkit root; the observable is unittest's own result line, an exact structural reading | `FAILED (errors=1)`, the test is absent; target: `OK` |

## Readings

- **R-1 (reproduction).** On a sparse `docs/` clone at the consumer's HEAD the reported command exits 1 with the reported refusal. The code outcome measures ten `CR` rows and `IV-05`; commit `47867f8` carries that IV's `Inline-repair:` trailer. The original repository was only read.
- **R-2 (candidate patch, +2/-0 lines).** The same command on the same copy exits 0 with `cycle_complete` true and no stop reason.
- **R-3 (controls).** The new test accepts the cycle's own IV and refuses the same IV without a trailer and a foreign verification's IV with one. Without the patch only the first case fails. The existing `test_a_roots_outcome_may_re_read_only_its_own_inline_landed_rows` still passes. A wider candidate, every report of the inventory without the ID condition, failed its other-root case and was dropped.

## Priced and kept

| Subject | Price | Why it stays | Evidence |
|---|---|---|---|
| The exact-cover refusal | one comparison per closing outcome | it guards `lifecycle-loss-or-mutation`: every lineage ref must be measured and nothing foreign may enter | `docs/audits/pragmatic-review-report-v53.md#CR-01` |

## Additive recommendations found and dropped

- Requiring the re-read of every inline `landed` row at resume: a new refusal, outside this defect.
- A `CHAIN_MATRIX` cell: step 6 owes none for a deleted false refusal, and the test already drives both outcomes to `cycle_complete`.

## Handoff
- Source: `operator request`
- Scope: `CR-01`
- State: `reviewed`
- Evidence: `1fdd97b3abff3ac621971ee2a4c1a4895182d3ca`
- Next: `/add-to-cycle docs/audits/pragmatic-review-report-v178.md`, then the fix through `references/inline-repair.md`
